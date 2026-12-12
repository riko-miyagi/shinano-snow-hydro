"""Trends in each station's winters and each river gauge's years.

- The Mann-Kendall test asks whether a series tends to go up or down over time.
- Sen's slope says how fast: the median of the slopes between every pair of years.

Both use ranks and medians, so a few extreme years can't drive the result. The formulas
follow Gilbert (1987), Statistical Methods for Environmental Pollution Monitoring,
chapters 16 and 17, including the correction for tied values.

No trend is computed across a station change, because the values before and after aren't
comparable. A change is either a change in JMA's homogeneity number, or a change listed in
config/station_changes.csv that JMA didn't flag. MLIT's files don't flag changes at a gauge.
"""
import math

import numpy as np
import pandas as pd

Z_95 = 1.959964   # the normal distribution's two-sided 95% point
MIN_SEASONS = 10  # fewer complete winters than this gives no trend


def mann_kendall(y) -> tuple[int, float, float]:
    """Return S (rising pairs minus falling pairs), its variance, and the two-sided p-value."""
    y = np.asarray(y, dtype=float)
    n = len(y)
    i, j = np.triu_indices(n, 1)
    s = int(np.sign(y[j] - y[i]).sum())
    _, ties = np.unique(y, return_counts=True)
    var_s = (n * (n - 1) * (2 * n + 5) - (ties * (ties - 1) * (2 * ties + 5)).sum()) / 18
    z = 0.0 if s == 0 else (s - np.sign(s)) / math.sqrt(var_s)
    return s, float(var_s), math.erfc(abs(z) / math.sqrt(2))


def sens_slope(x, y, var_s: float) -> tuple[float, float, float]:
    """Return Sen's slope of y against x and its 95% confidence interval (lower, upper)."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    i, j = np.triu_indices(len(x), 1)
    slopes = np.sort((y[j] - y[i]) / (x[j] - x[i]))
    n, c = len(slopes), Z_95 * math.sqrt(var_s)
    lower = int(round((n - c) / 2))      # ranks of the interval's ends, counting from 1
    upper = int(round((n + c) / 2)) + 1
    return float(np.median(slopes)), float(slopes[max(lower, 1) - 1]), float(slopes[min(upper, n) - 1])


def trend(x, y) -> dict:
    """Sen's slope per decade with its 95% confidence interval, and the Mann-Kendall S and p-value.
    The years (x) can come in any order: they're sorted first, since Mann-Kendall needs time order."""
    order = np.argsort(np.asarray(x, dtype=float), kind="stable")
    x, y = np.asarray(x, dtype=float)[order], np.asarray(y, dtype=float)[order]
    s, var_s, p = mann_kendall(y)
    slope, lower, upper = sens_slope(x, y, var_s)
    return {"slope_per_decade": 10 * slope, "slope_low": 10 * lower, "slope_high": 10 * upper,
            "mk_s": s, "p_value": p}


def trend_table(metrics: pd.DataFrame, first: int, last: int, station_changes: pd.DataFrame) -> pd.DataFrame:
    """One row per station and metric, from the complete seasons between first and last:
    Sen's slope per decade with its 95% interval, the Mann-Kendall S and p-value, and the
    median winter. There is no row when there are fewer than MIN_SEASONS complete winters,
    or when the winters span a station change (station_changes has station_no, first_day)."""
    use = metrics[metrics["complete"] & metrics["season"].between(first, last)]
    rows = []
    for (station_no, metric), g in use.groupby(["station_no", "metric"]):
        span = (pd.Timestamp(int(g["season"].min()), 12, 1), pd.Timestamp(int(g["season"].max()) + 1, 3, 31))
        listed = station_changes.loc[station_changes["station_no"] == station_no, "first_day"]
        if (len(g) < MIN_SEASONS or g["homogeneity"].nunique() > 1
                or listed.between(*span, inclusive="right").any()):
            continue
        rows.append({
            "station_no": station_no, "metric": metric,
            "first_season": int(g["season"].min()), "last_season": int(g["season"].max()),
            "n_seasons": len(g), "median_value": float(g["value"].median()),
            **trend(g["season"], g["value"]),
        })
    return pd.DataFrame(rows)


def river_trend_table(metrics: pd.DataFrame) -> pd.DataFrame:
    """One row per gauge and metric, from every complete year in the gauge's record: the same
    statistics as trend_table. There is no row when there are fewer than MIN_SEASONS complete years."""
    rows = []
    for (gauge_id, metric), g in metrics[metrics["complete"]].groupby(["gauge_id", "metric"]):
        if len(g) < MIN_SEASONS:
            continue
        rows.append({
            "gauge_id": gauge_id, "metric": metric,
            "first_year": int(g["year"].min()), "last_year": int(g["year"].max()),
            "n_years": len(g), "median_value": float(g["value"].median()),
            **trend(g["year"], g["value"]),
        })
    return pd.DataFrame(rows)
