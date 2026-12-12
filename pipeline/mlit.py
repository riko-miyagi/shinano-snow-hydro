"""Read daily river flow from MLIT's Water Information System (水文水質データベース).

A gauge page's bulk download (データを一括でダウンロードする) of 日流量年表 (daily flow by
year) is a zip with one zip per year, <station ID>/qd/<year>.zip, each holding <year>.csv:
- Shift_JIS (cp932), with the header 日時,データ,属性, then one row per day: the date
  (YYYY/MM/DD), the day's mean flow in m³/s and a status code (属性).
- Status codes, from the 凡例.txt in the download: 0 valid, 1 missing, 2 estimated,
  3 station closed, 8 water level affected by construction work.
- A missing day has an empty value. The legend says -9999, so that counts as missing too.
- In 1993-1997 every month has 31 rows, so there are rows for impossible dates such as 02/30.
  They're empty in 1993-1995, but hold values in 1996-1997 that don't fit the days around them.
  Those rows are dropped. Any other date that can't be read is an error.
"""
import io
import re
import zipfile
from pathlib import Path

import pandas as pd


def read_daily_flow(path: Path) -> tuple[str, pd.DataFrame]:
    """Return the station ID and a table with date, flow_m3s and status, one row per day."""
    with zipfile.ZipFile(path) as outer:
        years = {}  # inner zip -> (station ID, year)
        for name in outer.namelist():
            if match := re.fullmatch(r"(\d+)/qd/(\d{4})\.zip", name):
                years[name] = (match[1], int(match[2]))
        stations = {station for station, _ in years.values()}
        if len(stations) != 1:
            raise ValueError(f"{path.name}: expected yearly files for one station, found {sorted(stations)}")
        tables = []
        for name, (_, year) in sorted(years.items(), key=lambda item: item[1][1]):
            with zipfile.ZipFile(io.BytesIO(outer.read(name))) as inner:
                if inner.namelist() != [f"{year}.csv"]:
                    raise ValueError(f"{path.name}: {name} should hold only {year}.csv, not {inner.namelist()}")
                tables.append(read_year(year, inner.read(f"{year}.csv")))
    return stations.pop(), pd.concat(tables, ignore_index=True)


def read_year(year: int, content: bytes) -> pd.DataFrame:
    table = pd.read_csv(io.BytesIO(content), encoding="cp932", dtype=str, keep_default_na=False)
    if list(table.columns) != ["日時", "データ", "属性"]:
        raise ValueError(f"{year}.csv: unexpected columns {list(table.columns)}")
    date = pd.to_datetime(table["日時"], format="%Y/%m/%d", errors="coerce")
    impossible = date.isna()
    if not table.loc[impossible, "日時"].str.fullmatch(rf"{year}/\d\d/(29|30|31)").all():
        raise ValueError(f"{year}.csv: dates that can't be read: {table.loc[impossible, '日時'].tolist()}")
    flow = pd.to_numeric(table["データ"].where(table["データ"] != ""))
    daily = pd.DataFrame({"date": date, "flow_m3s": flow.mask(flow == -9999), "status": table["属性"].astype("int8")})
    return daily[~impossible].reset_index(drop=True)
