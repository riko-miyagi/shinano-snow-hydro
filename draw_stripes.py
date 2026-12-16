"""Draw the snow stripes at the top of the README:  python draw_stripes.py

Run it after python build.py. It reads the database and writes figures/snow_stripes.png, and
figures/snow_stripes.csv with the numbers behind the picture.

- Each stripe is one winter, coloured by its December to March snowfall as a % of a typical
  winter at that station: the station's median winter over the comparison period.
- The stations are the basin's 10 stations with a snowfall trend, the same as in the README's
  stage 1 results. The other four basin stations changed during the period, and Hakuba is
  outside the basin.
- The numbers come from compare.snow_index, the snow index used in the rest of the project:
  one thin row for each station, and a band on top for all of them together.
"""
import sys

import duckdb
import matplotlib

matplotlib.use("Agg")  # draw straight to a file, without opening a window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

from build import COMMON_SEASONS, DATABASE, ROOT
from pipeline import compare

PNG = ROOT / "figures" / "snow_stripes.png"
CSV = ROOT / "figures" / "snow_stripes.csv"
TITLE = "Less snow is falling in the Shinano River basin"

# A winter's snowfall as a % of a typical winter, in classes from much less snow to much more.
# They're symmetric as ratios: 87% and 115% are both 1.15 times away from 100%, 70% and 143%
# 1.43 times, and 50% and 200% twice.
EDGES = [50, 70, 87, 115, 143, 200]
# Red for less snow, grey for typical, blue for more. The blues are steps 250, 450 and 650 of
# the dataviz skill's reference blue, and each red has the same lightness as the blue opposite
# it, so neither side looks heavier. The skill's colour checker passes each side as a scale of
# one colour, and keeps every pair apart, for colour-blind readers (worst ΔE 13.5) and for
# everyone else (worst 17.4).
COLOURS = ["#892223", "#d04947", "#ee9b94", "#efefef", "#84b9f3", "#257de0", "#0f4a96"]
INK, INK_2, HATCH = "#191919", "#666666", "#b9b9b9"
GAP = 2  # px of white between touching stripes
STYLE = {"font.family": "sans-serif",
         "font.sans-serif": ["Segoe UI", "Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
         "hatch.linewidth": 0.8}


def colour(percent: float) -> str:
    """The colour for a winter with this much snow, as a % of a typical winter."""
    return COLOURS[int(np.searchsorted(EDGES, percent, side="right"))]


def stripes_table(metrics: pd.DataFrame, stations: pd.DataFrame, station_changes: pd.DataFrame,
                  first: int, last: int) -> pd.DataFrame:
    """One row for each winter from first to last, rounded to 0.1. Columns: "all", the snow
    index of all the stations; "stations", how many stations it averages; then one column per
    station: its winter as a % of its median winter. Empty where there's no complete winter.
    stations: station_no and name, in the order the rows are drawn."""
    m = metrics[metrics["season"].between(first, last)]
    groups = pd.concat([pd.DataFrame({"group": "all", "station_no": stations["station_no"]}),
                        pd.DataFrame({"group": stations["name"], "station_no": stations["station_no"]})])
    index = compare.snow_index(m, groups, "snowfall_cm", station_changes)
    winters = pd.RangeIndex(first, last + 1, name="season")
    table = (index.pivot(index="season", columns="group", values="value")
             .reindex(index=winters, columns=["all", *stations["name"]]))
    counted = index[index["group"] == "all"].set_index("season")["stations"].reindex(winters)
    table.insert(1, "stations", counted.fillna(0).astype(int))
    table.columns.name = None
    return table.round(1)


def draw(table: pd.DataFrame, labels: dict[str, str], subtitle: list[str], path) -> None:
    """Draw the stripes from stripes_table. labels: the row label for each station column."""
    with plt.rc_context(STYLE):
        W, H = 900, 592
        # At 100 dpi one unit is one pixel, which makes the layout easy to measure. The file is
        # saved at 200 dpi, so it stays sharp on high-resolution screens.
        fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
        ax = fig.add_axes((0, 0, 1, 1))
        ax.set_xlim(0, W)
        ax.set_ylim(H, 0)
        ax.axis("off")
        renderer = fig.canvas.get_renderer()

        def put(x, y, s, size, color=INK, ha="left", va="baseline", **kw):
            t = ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, **kw)
            # Another computer's font may be wider: shrink the text until it fits the picture.
            while t.get_fontsize() > 6:
                box = t.get_window_extent(renderer)
                if box.x0 >= 4 and box.x1 <= W - 4:
                    break
                t.set_fontsize(t.get_fontsize() - 0.25)
            return t

        def cell(x, y, w, h, value):
            if pd.isna(value):  # no complete record
                ax.add_patch(Rectangle((x + GAP / 2, y), w - GAP, h, facecolor="white", edgecolor=HATCH,
                                       hatch="//////", lw=0))
            else:
                ax.add_patch(Rectangle((x + GAP / 2, y), w - GAP, h, facecolor=colour(value), lw=0))

        stations = list(table.columns[2:])
        margin, right = 32, W - 24
        # The labels' column is as wide as the longest label.
        probes = [ax.text(0, 0, s, fontsize=8.5) for s in [labels[c] for c in stations] + ["a typical winter"]]
        left = margin + max(p.get_window_extent(renderer).width for p in probes) + 10
        for p in probes:
            p.remove()
        years = list(table.index)
        step = (right - left) / len(years)

        def x_of(year):
            return left + (year - years[0]) * step

        put(margin, 38, TITLE, 19, weight="bold")
        for i, line in enumerate(subtitle):
            put(margin, 64 + 19 * i, line, 10.5, color=INK_2)

        # The band for all the stations, with the years and its snowiest and least snowy winters.
        top, height = 116, 130
        bottom = top + height
        put(left, top - 8, f"All {len(stations)} stations (average)", 9.5, weight="bold")
        for year in years:
            cell(x_of(year), top, step, height, table.at[year, "all"])
        ends = (years[0], years[-1])
        for year in [years[0], *[y for y in years if y % 10 == 0 and min(abs(y - e) for e in ends) > 3], years[-1]]:
            put(x_of(year) + step / 2, bottom + 14, str(year), 8.5, color=INK_2, ha="center")
        band = table["all"]
        for year in (int(band.idxmax()), int(band.idxmin())):
            x = x_of(year) + step / 2
            ax.plot([x, x], [bottom + 19, bottom + 25], color=INK_2, lw=0.8)
            put(x, bottom + 37, f"{year}–{str(year + 1)[2:]}: {band[year]:.0f}%", 8.5, ha="center")

        # One thin row per station.
        rows_top, row = bottom + 56, 15
        for r, station in enumerate(stations):
            y = rows_top + r * row
            put(left - 8, y + row / 2, labels[station], 8.5, color=INK_2, ha="right", va="center")
            for year in years:
                cell(x_of(year), y + GAP / 2, step, row - GAP, table.at[year, station])

        # The key: the classes as one scale, the class edges under it, then the hatched cell.
        words = rows_top + len(stations) * row + 30
        k, bar, bar_h = 40, words + 6, 14
        put(left - 8, bar + bar_h / 2, "Compared with\na typical winter", 8.5, ha="right", va="center", linespacing=1.25)
        for i, c in enumerate(COLOURS):
            ax.add_patch(Rectangle((left + i * k + GAP / 2, bar), k - GAP, bar_h, facecolor=c, lw=0))
        for i, edge in enumerate(EDGES, start=1):
            put(left + i * k, bar + bar_h + 13, f"{edge}%", 8, color=INK_2, ha="center")
        typical = EDGES.index(87) + 1  # the 87-115% class
        put(left, words, "← less snow", 8.5, color=INK_2)
        put(left + (typical + 0.5) * k, words, "typical", 8.5, color=INK_2, ha="center")
        put(left + len(COLOURS) * k, words, "more snow →", 8.5, color=INK_2, ha="right")
        hatch_x = left + len(COLOURS) * k + 30
        cell(hatch_x, bar, 24, bar_h, np.nan)
        put(hatch_x + 28, bar + bar_h / 2, "no complete record", 8.5, color=INK_2, va="center")

        notes = [f"Each stripe is one winter’s snowfall, December to March, named by the year it starts "
                 f"({years[0]} = December {years[0]} to March {years[0] + 1}).",
                 f"Typical winter: that station’s median winter, {years[0]}–{years[-1]}. "
                 "Top band: the average of the stations with a complete record that winter.",
                 "Calculated from Japan Meteorological Agency data."]
        for i, line in enumerate(notes):
            put(margin, H - 44 + 14 * i, line, 8, color=INK_2)

        fig.savefig(path, dpi=200, facecolor="white")
        plt.close(fig)


def write_csv(table: pd.DataFrame, path) -> None:
    """The numbers behind the picture, one row per winter, as a % of a typical winter."""
    out = table.rename(columns={"all": "all stations (%)", "stations": "stations counted"})
    out = out.rename(columns={c: f"{c} (%)" for c in out.columns[2:]})
    out.index = pd.Index([f"{y}-{str(y + 1)[2:]}" for y in out.index], name="winter")
    out.to_csv(path, lineterminator="\n", encoding="utf-8")


def main() -> int:
    if not DATABASE.exists():
        print("There's no database yet. Run python build.py first.")
        return 1
    with duckdb.connect(str(DATABASE), read_only=True) as con:
        trend = con.sql("""
            SELECT s.station_no, s.name_en AS name, s.elevation_m,
                   100 * t.slope_per_decade / t.median_value AS change_per_decade
            FROM trends t JOIN stations s USING (station_no)
            WHERE t.metric = 'snowfall_cm' AND t.period = 'common' AND s.in_basin
            ORDER BY s.elevation_m DESC""").df()
        metrics = con.sql("SELECT * FROM season_metrics WHERE metric = 'snowfall_cm'").df()
        station_changes = con.sql("SELECT * FROM station_changes").df()

    n = len(trend)
    falling, change = int((trend["change_per_decade"] < 0).sum()), float(trend["change_per_decade"].median())
    if change >= 0 or falling <= n / 2:
        print(f"The title says \"{TITLE}\", but the snowfall trends no longer show that. Rewrite TITLE first.")
        return 1
    first, last = COMMON_SEASONS
    table = stripes_table(metrics, trend, station_changes, first, last)
    empty = [name for name in trend["name"] if table[name].isna().all()]
    if empty:
        print("Stopped. No complete winter at:", ", ".join(empty))
        return 1

    labels = {name: f"{name}  {elevation:,.0f} m" for name, elevation in zip(trend["name"], trend["elevation_m"])}
    subtitle = [f"Snowfall each winter at {n} weather stations in Niigata and Nagano, compared with a typical winter there.",
                f"Since {first} it has fallen at {falling} of the {n} stations, by a median {-change:.1f}% per decade."]
    draw(table, labels, subtitle, PNG)
    write_csv(table, CSV)

    # A check on one choice: the middle station each winter instead of the average.
    middle = table[list(trend["name"])].median(axis=1).round(1)
    both = table["all"].notna() & middle.notna()
    moved = sum(colour(a) != colour(b) for a, b in zip(table.loc[both, "all"], middle[both]))
    print(f"Wrote {PNG.relative_to(ROOT).as_posix()} and {CSV.relative_to(ROOT).as_posix()}.")
    print("All stations, % of a typical winter:", " ".join(f"{y}:{v:.0f}" for y, v in table["all"].items()))
    print(f"Fewest stations in a winter: {table['stations'].min()}. With the middle station instead of the average, "
          f"{moved} of {int(both.sum())} winters change colour.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
