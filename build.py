"""Rebuild the database from the raw files:  python build.py

Reads data/raw (and never changes it), checks it, and writes data/processed/snow_hydro.duckdb.
If a check fails, it stops and says why, and the old database is left as it was.
"""
import sys
from pathlib import Path

import duckdb
import pandas as pd

from pipeline import checks, enecho, jma, mlit, rivers, seasons, trends

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATABASE = DATA / "processed" / "snow_hydro.duckdb"
SNOW_MASTER = DATA / "raw" / "jma" / "snow_master_20260324.csv"

FIRST_DAY, LAST_DAY = "1980-07-01", "2026-06-30"  # every JMA daily file covers exactly this
ALL_SEASONS = (1980, 2025)
COMMON_SEASONS = (1989, 2025)  # Tsunan, the newest station, starts in the 1989 season


def main() -> int:
    problems = checks.check_manifest(DATA)
    stations, daily, jma_problems = read_weather()
    gauges, gauge_stations, flow, flow_problems = read_flow()
    generation, generation_problems = read_generation()
    problems += jma_problems + flow_problems + generation_problems
    if problems:
        print("Stopped. The raw data failed these checks:", *problems, sep="\n  ")
        return 1

    station_changes = pd.read_csv(ROOT / "config" / "station_changes.csv", parse_dates=["first_day"])
    metrics = seasons.season_metrics(daily)
    trend = pd.concat([
        trends.trend_table(metrics, *ALL_SEASONS, station_changes).assign(period="all"),
        trends.trend_table(metrics, *COMMON_SEASONS, station_changes).assign(period="common"),
    ])
    river = rivers.river_metrics(flow)
    tables = {"stations": stations, "station_changes": station_changes, "jma_daily": daily,
              "season_metrics": metrics, "trends": trend, "gauges": gauges, "gauge_stations": gauge_stations,
              "river_daily": flow, "river_metrics": river, "river_trends": trends.river_trend_table(river),
              "generation_monthly": generation}
    write_database(tables)

    print(f"All checks passed. Wrote {DATABASE.relative_to(ROOT)}:")
    for name, table in tables.items():
        print(f"  {name:<20}{len(table):>10,} rows")
    return 0


def read_weather() -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    """The study stations and their daily JMA values, with any problems found."""
    stations = jma.read_stations(ROOT / "config" / "stations.csv", SNOW_MASTER)
    days, problems = [], []
    for station in stations.itertuples():
        name, daily = jma.read_daily(DATA / station.raw_file)
        problems += checks.check_daily(station, name, daily, FIRST_DAY, LAST_DAY)
        days.append(daily.assign(station_no=station.station_no))
    return stations, pd.concat(days, ignore_index=True), problems


def read_flow() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, list[str]]:
    """The river gauges, the weather stations in each gauge's catchment, and the gauges'
    daily MLIT flows, with any problems found."""
    gauges = pd.read_csv(ROOT / "config" / "gauges.csv", dtype={"gauge_id": str})
    gauge_stations = pd.read_csv(ROOT / "config" / "gauge_stations.csv", dtype={"gauge_id": str})
    days, problems = [], []
    for gauge in gauges.itertuples():
        gauge_id, daily = mlit.read_daily_flow(DATA / gauge.raw_file)
        problems += checks.check_flow(gauge, gauge_id, daily)
        days.append(daily.assign(gauge_id=gauge.gauge_id))
    # The station column only makes the config file easier to read; the stations table has the names.
    return gauges, gauge_stations[["gauge_id", "station_no"]], pd.concat(days, ignore_index=True), problems


def read_generation() -> tuple[pd.DataFrame, list[str]]:
    """Monthly generation by prefecture from every energy agency 2-(2) workbook, with any problems found."""
    months, problems = [], []
    for path in sorted((DATA / "raw" / "enecho").glob("2-2-*.xlsx")):
        where = path.relative_to(DATA).as_posix()
        prefectures, totals = enecho.read_generation(path)
        problems += checks.check_generation(where, prefectures, totals)
        months.append(prefectures.assign(raw_file=where))
    generation = pd.concat(months, ignore_index=True)
    if generation.duplicated(["month", "prefecture", "source"]).any():
        problems.append("data/raw/enecho: the same month is in more than one workbook")
    return generation, problems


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
