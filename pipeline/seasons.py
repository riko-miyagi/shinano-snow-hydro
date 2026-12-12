"""Turn daily values into one value per station, winter and metric.

These rules come from notebook 01:
- A season runs from July to June and is named by the year it starts, so season 1990 is
  July 1990 to June 1991.
- The metrics cover the core winter, December to March.
- A season counts as complete for a metric when at most 3 of those days lack a usable value.

A value is usable when its quality code is 8 (normal) or 5 (quasi-normal). JMA uses both in its
own statistics. Codes 4 (too few observations), 2 (questionable), 1 (missing) and 0 (not
observed) count as missing days.

One metric looks at the spring instead: snow_cover_end_day, the last day from January to June
with at least 1 cm of snow on the ground (close to JMA's 積雪の終日), as the day of the year (1 is
January 1). It's complete when JMA measured bare ground soon after, with at most 3 days from
January 1 to that bare day lacking a usable value. After the snow has gone, automatic stations
stop measuring snow until the next winter (code 0), which doesn't count against the spring.
"""
import numpy as np
import pandas as pd

CORE_MONTHS = [12, 1, 2, 3]
COVER_END_MONTHS = [1, 2, 3, 4, 5, 6]  # where snow_cover_end_day looks for the last snow
MAX_MISSING_DAYS = 3
USABLE_QUALITY = [8, 5]
DEEP_SNOW_CM = 50
SNOW_COVER_CM = 1  # a day has snow on the ground when its deepest snow is at least this

# metric -> (element it comes from, how the winter's days are combined)
METRICS = {
    "snowfall_cm": ("snowfall_cm", "sum"),           # total snowfall
    "precip_mm": ("precip_mm", "sum"),               # total precipitation, rain and snow
    "temp_mean_c": ("temp_mean_c", "mean"),          # average daily mean temperature
    "snow_depth_max_cm": ("snow_depth_cm", "max"),   # deepest snow on the ground
    "deep_snow_days": ("snow_depth_cm", "deep"),     # days with at least DEEP_SNOW_CM on the ground
}


def season_metrics(daily: pd.DataFrame) -> pd.DataFrame:
    """daily has station_no, date, element, value, quality, homogeneity. Returns one row per
    station, season and metric: station_no, season, metric, value, days_missing, complete, and
    the element's homogeneity number that winter (the higher one if it changed during the winter)."""
    winter = daily[daily["date"].dt.month.isin(CORE_MONTHS)].copy()
    winter["season"] = winter["date"].dt.year - (winter["date"].dt.month < 7).astype(int)
    winter["value"] = winter["value"].where(winter["quality"].isin(USABLE_QUALITY))
    winter["deep"] = winter["value"] >= DEEP_SNOW_CM

    groups = winter.groupby(["station_no", "element", "season"])
    stats = pd.DataFrame({
        "sum": groups["value"].sum(min_count=1),
        "mean": groups["value"].mean(),
        "max": groups["value"].max(),
        "deep": groups["deep"].sum(),
        "days_used": groups["value"].count(),
        "days_missing": groups["value"].size() - groups["value"].count(),
        "homogeneity": groups["homogeneity"].max(),
    })

    parts = []
    for metric, (element, how) in METRICS.items():
        if element not in stats.index.get_level_values("element"):
            continue
        s = stats.xs(element, level="element")
        parts.append(pd.DataFrame({
            "metric": metric,
            "value": s[how].where(s["days_used"] > 0).astype("float64"),
            "days_missing": s["days_missing"],
            "homogeneity": s["homogeneity"],
        }))
    out = pd.concat(parts).reset_index()
    out["complete"] = out["days_missing"] <= MAX_MISSING_DAYS
    columns = ["station_no", "season", "metric", "value", "days_missing", "complete", "homogeneity"]
    cover = snow_cover_end(daily)
    return pd.concat([out[columns], cover[columns]], ignore_index=True) if len(cover) else out[columns]


def snow_cover_end(daily: pd.DataFrame) -> pd.DataFrame:
    """The snow_cover_end_day metric for each station and season, with the same columns as
    season_metrics. A spring without any snow on the ground from January has no value."""
    depth = daily[(daily["element"] == "snow_depth_cm") & daily["date"].dt.month.isin(COVER_END_MONTHS)]
    depth = depth.assign(year=depth["date"].dt.year).sort_values(["station_no", "date"])
    rows = []
    for (station_no, year), days in depth.groupby(["station_no", "year"]):
        usable = days["quality"].isin(USABLE_QUALITY).to_numpy()
        snow = usable & (days["value"].to_numpy() >= SNOW_COVER_CM)
        value, bare = np.nan, np.array([], dtype=int)
        if snow.any():
            last = np.flatnonzero(snow)[-1]
            value = float(days["date"].iloc[last].day_of_year)
            bare = last + 1 + np.flatnonzero(usable[last + 1:])  # usable days after it: no snow
        # Missing days count up to the first bare day after the snow, or to June 30 without one.
        until = bare[0] + 1 if len(bare) else len(days)
        missing = int((~usable[:until]).sum())
        rows.append({"station_no": station_no, "season": year - 1, "metric": "snow_cover_end_day",
                     "value": value, "days_missing": missing,
                     "complete": bool(len(bare)) and missing <= MAX_MISSING_DAYS,
                     "homogeneity": days["homogeneity"].max()})
    columns = ["station_no", "season", "metric", "value", "days_missing", "complete", "homogeneity"]
    return pd.DataFrame(rows, columns=columns).astype(
        {"value": "float64", "days_missing": "int64", "complete": "bool"})
