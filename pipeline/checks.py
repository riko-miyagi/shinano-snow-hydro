"""Data checks. Each returns a list of problems, empty when all is well.
build.py stops before writing anything if any check finds a problem."""
import hashlib
from pathlib import Path

import pandas as pd

from pipeline.jma import ELEMENTS

QUALITY_CODES = [0, 1, 2, 4, 5, 8]

# Generous limits for daily values at these stations. A value outside them is almost
# certainly an error in the file, or in how it was read.
RANGES = {
    "temp_mean_c": (-30, 35),
    "temp_max_c": (-25, 42),
    "temp_min_c": (-35, 30),
    "precip_mm": (0, 600),
    "snowfall_cm": (0, 250),
    "snow_depth_cm": (0, 800),
}


def check_manifest(data_dir: Path) -> list[str]:
    """Every raw file is listed in data/manifest.csv, with the same size and checksum.
    This shows the raw files haven't changed since they were downloaded."""
    manifest = pd.read_csv(data_dir / "manifest.csv")
    problems = []
    listed = set(manifest["path"])
    for f in sorted((data_dir / "raw").rglob("*")):
        if f.is_file() and f.relative_to(data_dir).as_posix() not in listed:
            problems.append(f"{f.relative_to(data_dir).as_posix()}: not listed in manifest.csv")
    for row in manifest.itertuples():
        f = data_dir / row.path
        if not f.is_file():
            problems.append(f"{row.path}: listed in manifest.csv but not found")
            continue
        content = f.read_bytes()
        if len(content) != row.bytes or hashlib.sha256(content).hexdigest() != row.sha256:
            problems.append(f"{row.path}: size or checksum differs from manifest.csv")
    return problems


def check_daily(station, name_in_file: str, daily: pd.DataFrame, first_day: str, last_day: str) -> list[str]:
    """One station's daily file: the right station, all six items, every day once,
    known quality codes, plausible values, and min <= mean <= max temperature."""
    where = station.raw_file
    problems = []
    if name_in_file != station.name_ja:
        problems.append(f"{where}: the file is for {name_in_file}, expected {station.name_ja}")
    missing = sorted(set(ELEMENTS.values()) - set(daily["element"]))
    if missing:
        problems.append(f"{where}: items missing: {', '.join(missing)}")

    expected = pd.date_range(first_day, last_day)
    for element, dates in daily.groupby("element")["date"]:
        if not (dates.is_unique and len(dates) == len(expected)
                and dates.min() == expected[0] and dates.max() == expected[-1]):
            problems.append(f"{where}: {element} doesn't have every day from {first_day} to {last_day} exactly once")

    bad = (~daily["quality"].isin(QUALITY_CODES)).sum()
    if bad:
        problems.append(f"{where}: {bad} rows with an empty or unknown quality code")
    if daily["homogeneity"].isna().any():
        problems.append(f"{where}: rows without a homogeneity number")

    for element, (low, high) in RANGES.items():
        values = daily.loc[daily["element"] == element, "value"].dropna()
        outside = (~values.between(low, high)).sum()
        if outside:
            problems.append(f"{where}: {outside} {element} values outside {low} to {high}")

    temps = (daily[daily["element"].str.startswith("temp_")]
             .pivot(index="date", columns="element", values="value").dropna())
    wrong = (~temps["temp_min_c"].le(temps["temp_mean_c"]) | ~temps["temp_mean_c"].le(temps["temp_max_c"])).sum()
    if wrong:
        problems.append(f"{where}: {wrong} days where the mean temperature isn't between the minimum and maximum")
    return problems


def check_generation(where: str, prefectures: pd.DataFrame, totals: pd.DataFrame) -> list[str]:
    """One energy agency workbook: 47 prefectures each month, no empty values, no negative hydro
    or totals, sources that add up to each total, and prefectures that add up to the national
    total. Other sources can be negative: a battery that charges more than it discharges in a
    month, for example."""
    problems = []
    counts = prefectures.groupby(["month", "source"])["prefecture"].nunique()
    if (counts != 47).any():
        problems.append(f"{where}: a month doesn't have exactly 47 prefectures")
    if prefectures["mwh"].isna().any():
        problems.append(f"{where}: empty values")
    if (prefectures.loc[prefectures["source"].isin(["hydro", "total"]), "mwh"] < 0).any():
        problems.append(f"{where}: negative hydro or total generation")

    wide = prefectures.pivot_table(index=["month", "prefecture"], columns="source", values="mwh")
    wide = wide.reindex(columns=sorted(set(wide.columns) | {"battery"}), fill_value=0)  # older years may lack batteries
    parts = wide[["hydro", "thermal", "nuclear", "new_energy_total", "other"]].sum(axis=1)
    if ((wide["total"] - parts).abs() > 1).any():
        problems.append(f"{where}: sources don't add up to the total for some prefectures")
    new_energy = wide[["wind", "solar", "geothermal", "battery"]].sum(axis=1)
    if ((wide["new_energy_total"] - new_energy).abs() > 1).any():
        problems.append(f"{where}: new-energy sources don't add up to their subtotal for some prefectures")

    added = prefectures.groupby(["month", "source"])["mwh"].sum()
    gap = (added - totals.set_index(["month", "source"])["mwh"]).abs()  # empty where a row is missing
    if gap.isna().any() or (gap > 1).any():
        problems.append(f"{where}: prefectures don't add up to the national total")
    return problems
