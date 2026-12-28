"""Leave-one-year-out prediction for stages 2 and 3, and stage 3's r without each spring in turn.
Run after build.py. The winter index's station medians still use every year."""
import duckdb
import pandas as pd

from pipeline import compare

con = duckdb.connect("data/processed/snow_hydro.duckdb", read_only=True)
sql = lambda q: con.sql(q).df()
metrics, changes = sql("SELECT * FROM season_metrics"), sql("SELECT station_no, first_day FROM station_changes")
catchments = sql('SELECT g.name_en AS "group", gs.station_no FROM gauge_stations gs JOIN gauges g USING (gauge_id)')
prefectures = sql("""SELECT CASE prefecture WHEN '新潟' THEN 'Niigata' ELSE 'Nagano' END AS "group", station_no
                     FROM stations""")
flow = sql("""SELECT g.name_en AS "group", m.year, m.value FROM river_metrics m JOIN gauges g USING (gauge_id)
              WHERE m.metric = 'spring_flow_m3s' AND m.complete""")
hydro = sql("""SELECT CASE prefecture WHEN '新潟県' THEN 'Niigata' ELSE 'Nagano' END AS "group",
                      year(month) AS year, sum(mwh) / 1000 AS value
               FROM generation_monthly
               WHERE source = 'hydro' AND prefecture IN ('新潟県', '長野県') AND month(month) IN (3, 4, 5)
               GROUP BY ALL HAVING count(*) = 3""")


def after_winter(stations, after):
    index = compare.snow_index(metrics, stations, "snow_depth_max_cm", changes)
    index = index.assign(year=index["season"] + 1).rename(columns={"value": "x"})
    return index.merge(after.rename(columns={"value": "y"}), on=["group", "year"])


river = flow.rename(columns={"value": "x"}).replace({"group": {"Horinouchi": "Niigata", "Tategahana": "Nagano"}})
results = {
    "snow -> spring flow": after_winter(catchments, flow),
    "snow -> spring hydro": after_winter(prefectures, hydro),
    "river -> spring hydro": river.merge(hydro.rename(columns={"value": "y"}), on=["group", "year"]),
}
for name, pairs in results.items():
    print(name)
    for group, p in pairs.groupby("group"):
        low, high = compare.drop_one_r(p["x"], p["y"])
        print(f"  {group}: n={len(p)} skill={compare.leave_one_out(p['x'], p['y']):.2f} "
              f"r without one year {low:.2f} to {high:.2f}")
