"""Read JMA files: the daily CSVs from the download page, and the list of snow stations.

Layout of a daily CSV (JMA's help page: https://www.data.jma.go.jp/risk/obsdl/top/help3.html):
    line 1   download time
    line 2   blank
    line 3   station name, repeated over every column
    line 4   item names, each repeated over all of its columns
    line 5   blank sub-header
    line 6   sub-header: blank for the value, then 品質情報 (quality code) and 均質番号 (homogeneity number)
    line 7+  one row per day
Staffed stations add a 現象なし情報 column (1 = no rain or snow that day) to precipitation and
snow items; the value column already says 0 on those days, so that column isn't kept.
The items come in the order they were picked on the download page, so columns are found by name.
"""
from pathlib import Path

import pandas as pd

# Item names in the files -> the names used in this project.
ELEMENTS = {
    "平均気温(℃)": "temp_mean_c",
    "最高気温(℃)": "temp_max_c",
    "最低気温(℃)": "temp_min_c",
    "降水量の合計(mm)": "precip_mm",
    "降雪量合計(cm)": "snowfall_cm",
    "最深積雪(cm)": "snow_depth_cm",
}

# First letter of a Japanese era -> the year before its year 1.
ERAS = {"明": 1867, "大": 1911, "昭": 1925, "平": 1988, "令": 2018}


def read_daily(path: Path) -> tuple[str, pd.DataFrame]:
    """Return the station name written in the file, and one row per day and element:
    date, element, value, quality, homogeneity."""
    header = pd.read_csv(path, encoding="cp932", skiprows=2, nrows=4, header=None, dtype=str)
    names, items, sub = header.iloc[0], header.iloc[1], header.iloc[3]
    body = pd.read_csv(path, encoding="cp932", skiprows=6, header=None)
    dates = pd.to_datetime(body[0], format="%Y/%m/%d")

    columns = pd.DataFrame({"item": items[1:], "kind": sub[1:].fillna("value")})  # indexed by column number
    parts = []
    for item, cols in columns.groupby("item", sort=False):
        col = dict(zip(cols["kind"], cols.index))
        if item not in ELEMENTS or not {"value", "品質情報", "均質番号"} <= col.keys():
            raise ValueError(f"{path.name}: unexpected columns for {item}: {list(col)}")
        parts.append(pd.DataFrame({
            "date": dates,
            "element": ELEMENTS[item],
            "value": body[col["value"]].astype("float64"),
            "quality": body[col["品質情報"]].astype("Int8"),
            "homogeneity": body[col["均質番号"]].astype("Int16"),
        }))
    return names[1], pd.concat(parts, ignore_index=True)


def read_stations(config_path: Path, snow_master_path: Path) -> pd.DataFrame:
    """Join the study stations (config/stations.csv) with JMA's list of snow stations, which gives
    each station's name, prefecture, position, elevation and the date it joined the snow list."""
    config = pd.read_csv(config_path)
    master = pd.read_csv(snow_master_path, encoding="cp932")
    master = pd.DataFrame({
        "station_no": master["観測所番号"],
        "name_ja": master["観測所名"],
        "prefecture": master["都府県振興局"],
        "lat": (master["緯度(度)"] + master["緯度(分)"] / 60).round(4),
        "lon": (master["経度(度)"] + master["経度(分)"] / 60).round(4),
        "elevation_m": master["海面上の高さ(ｍ)"],
        "snow_list_since": master["観測開始年月日"],
    })
    stations = config.merge(master, on="station_no", how="left", validate="one_to_one")
    missing = stations.loc[stations["name_ja"].isna(), "station_no"].tolist()
    if missing:
        raise ValueError(f"not in JMA's snow station list: {missing}")
    stations["snow_list_since"] = stations["snow_list_since"].map(parse_japanese_date)
    return stations


def parse_japanese_date(text: str) -> pd.Timestamp:
    """'昭55.12.1' -> 1980-12-01. The format is era, year.month.day; 元 means year 1."""
    year, month, day = text[1:].split(".")
    return pd.Timestamp(ERAS[text[0]] + (1 if year == "元" else int(year)), int(month), int(day))
