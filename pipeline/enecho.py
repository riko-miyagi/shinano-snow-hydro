"""Read the energy agency's table 2-(2) 都道府県別発電実績 (電力調査統計): electricity generated
in each prefecture each month, by source.

Layout, checked on the fiscal 2026 workbook:
- One workbook per fiscal year (April to March), one sheet per month, named like 2026.4.
  Other sheets, such as a hidden empty Sheet1, are skipped.
- Row 1: a title with the month, the publication date (公表時点) and the unit, 1,000 kWh (MWh).
- Rows 2-4: headers. Row 3 splits 新エネルギー等 (new energy) into its parts.
- Then one row per prefecture, the national total (合計) and notes (備考).
Columns are found by their header names, so a column that only some years have doesn't break it.

The bracketed 〔バイオマス〕 and 〔廃棄物〕 columns repeat the part of thermal (火力) that burns
biomass or waste, so the totals don't add them again.
"""
import re
import unicodedata
from pathlib import Path

import pandas as pd

# Header names -> the names used in this project
SOURCES = {
    "水力発電所": "hydro",  # includes pumped storage
    "火力発電所": "thermal",
    "原子力発電所": "nuclear",
    "風力": "wind",
    "太陽光": "solar",
    "地熱": "geothermal",
    "〔バイオマス〕": "biomass_in_thermal",
    "〔廃棄物〕": "waste_in_thermal",
    "蓄電池": "battery",
    "計": "new_energy_total",
    "その他": "other",
    "合計": "total",
}


def read_generation(path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return two tables with month, prefecture, source, mwh and published_on: one row per
    prefecture, and the national totals printed in the workbook (for checking)."""
    sheets = pd.read_excel(path, sheet_name=None, header=None)
    months = [read_month(name, sheet) for name, sheet in sheets.items() if re.fullmatch(r"\d{4}\.\d{1,2}", name)]
    if not months:
        raise ValueError(f"{path.name}: no monthly sheets")
    prefectures, totals = zip(*months)
    return pd.concat(prefectures, ignore_index=True), pd.concat(totals, ignore_index=True)


def read_month(name: str, sheet: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    year, month = (int(part) for part in name.split("."))
    title = normal(" ".join(str(v) for v in sheet.iloc[0].dropna()))
    if f"{year}年{month}月" not in title or "単位:1,000kWh" not in title:
        raise ValueError(f"sheet {name}: the title doesn't name this month or a unit of 1,000 kWh: {title}")
    stamp = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日公表時点", title)
    published = pd.Timestamp(*(int(g) for g in stamp.groups())) if stamp else pd.NaT

    labels = sheet.iloc[2].fillna(sheet.iloc[1])  # the row 3 label, or row 2's where row 3 is empty
    columns = {}
    for col, label in labels.iloc[1:].dropna().items():
        if normal(label) not in SOURCES:
            raise ValueError(f"sheet {name}: unexpected column {label!r}")
        columns[col] = SOURCES[normal(label)]

    names = sheet[0].map(lambda v: normal(v) if isinstance(v, str) else "")
    total_row = names.index[names == "合計"][0]
    rows = sheet.loc[4:total_row, [0, *columns]].rename(columns={0: "prefecture", **columns})
    rows["prefecture"] = names.loc[4:total_row]
    long = rows.melt(id_vars="prefecture", var_name="source", value_name="mwh")
    long["mwh"] = long["mwh"].astype("float64")
    long.insert(0, "month", pd.Timestamp(year, month, 1))
    long["published_on"] = published
    is_total = long["prefecture"] == "合計"
    return long[~is_total].reset_index(drop=True), long[is_total].reset_index(drop=True)


def normal(text: str) -> str:
    """Full-width letters and digits to ordinary ones, without spaces: '合　計' -> '合計'."""
    return unicodedata.normalize("NFKC", str(text)).replace(" ", "")
