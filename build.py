"""Rebuild the database from the raw files:  python build.py

Reads data/raw (and never changes it), checks it, and writes data/processed/snow_hydro.duckdb.
If a check fails, it stops and says why, and the old database is left as it was.
"""
import sys
from pathlib import Path

import duckdb
import pandas as pd

from pipeline import checks, jma, seasons, trends

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATABASE = DATA / "processed" / "snow_hydro.duckdb"
SNOW_MASTER = DATA / "raw" / "jma" / "snow_master_20260324.csv"

FIRST_DAY, LAST_DAY = "1980-07-01", "2026-06-30"  # every JMA daily file covers exactly this
ALL_SEASONS = (1980, 2025)
COMMON_SEASONS = (1989, 2025)  # Tsunan, the newest station, starts in the 1989 season


def main() -> int:
    problems = checks.check_manifest(DATA)
    stations = jma.read_stations(ROOT / "config" / "stations.csv", SNOW_MASTER)
    station_changes = pd.read_csv(ROOT / "config" / "station_changes.csv", parse_dates=["first_day"])
    days = []
    for station in stations.itertuples():
        name, daily = jma.read_daily(DATA / station.raw_file)
        problems += checks.check_daily(station, name, daily, FIRST_DAY, LAST_DAY)
        days.append(daily.assign(station_no=station.station_no))
    if problems:
        print("Stopped. The raw data failed these checks:", *problems, sep="\n  ")
        return 1

    daily = pd.concat(days, ignore_index=True)
    metrics = seasons.season_metrics(daily)
    trend = pd.concat([
        trends.trend_table(metrics, *ALL_SEASONS, station_changes).assign(period="all"),
        trends.trend_table(metrics, *COMMON_SEASONS, station_changes).assign(period="common"),
    ])
    tables = {"stations": stations, "station_changes": station_changes, "jma_daily": daily,
              "season_metrics": metrics, "trends": trend}
    write_database(tables)

    print(f"Checked {len(stations)} stations' files and data/manifest.csv. Wrote {DATABASE.relative_to(ROOT)}:")
    for name, table in tables.items():
        print(f"  {name:<15}{len(table):>10,} rows")
    return 0


def write_database(tables: dict[str, pd.DataFrame]) -> None:
    """Write to a new file, then swap it in, so a failed build never leaves half a database."""
    new = DATABASE.with_suffix(".new")
    new.unlink(missing_ok=True)
    with duckdb.connect(str(new)) as con:
        con.execute((ROOT / "pipeline" / "schema.sql").read_text(encoding="utf-8"))
        for name, table in tables.items():
            con.register("incoming", table)
            con.execute(f"INSERT INTO {name} BY NAME SELECT * FROM incoming")
            con.unregister("incoming")
    new.replace(DATABASE)


if __name__ == "__main__":
    sys.exit(main())
