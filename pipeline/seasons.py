"""Turn daily values into one value per station, winter and metric.

These rules come from notebook 01:
- A season runs from July to June and is named by the year it starts, so season 1990 is
  July 1990 to June 1991.
- The metrics cover the core winter, December to March.
- A season counts as complete for a metric when at most 3 of those days lack a usable value.

A value is usable when its quality code is 8 (normal) or 5 (quasi-normal). JMA uses both in its
own statistics. Codes 4 (too few observations), 2 (questionable), 1 (missing) and 0 (not
observed) count as missing days.
"""
import pandas as pd

CORE_MONTHS = [12, 1, 2, 3]
MAX_MISSING_DAYS = 3
USABLE_QUALITY = [8, 5]
DEEP_SNOW_CM = 50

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
    return out[["station_no", "season", "metric", "value", "days_missing", "complete", "homogeneity"]]
