"""Compare winters with what comes after them: a snow index for a group of weather stations,
and a correlation test.

- The snow index takes each station's winter as a percentage of that station's median winter,
  so snowy and less snowy stations count the same, and averages it over the group's stations.
  For temperature it uses °C above the station's median instead.
  - A winter needs a complete value at half or more of the group's stations.
  - Stations whose measurement changed during the record are left out, because their winters
    before and after the change aren't comparable.
- The correlation test asks how often shuffling the years at random gives a correlation at
  least as strong as the real one. It assumes nothing about how the values are distributed.
"""
import numpy as np
import pandas as pd

SHUFFLES = 10_000


def snow_index(metrics: pd.DataFrame, groups: pd.DataFrame, metric: str, station_changes: pd.DataFrame) -> pd.DataFrame:
    """metrics: the season_metrics table. groups: one row per group and station_no.
    Returns group, season, value (the index) and stations (how many it averages)."""
    m = metrics[metrics["metric"] == metric]
    same = m.groupby("station_no")["homogeneity"].nunique() == 1
    comparable = same[same & ~same.index.isin(station_changes["station_no"])].index
    m = m[m["complete"] & m["station_no"].isin(comparable)]
    median = m.groupby("station_no")["value"].transform("median")
    m = m.assign(relative=m["value"] - median if metric == "temp_mean_c" else 100 * m["value"] / median)

    out = (groups.merge(m, on="station_no")
           .groupby(["group", "season"])["relative"].agg(value="mean", stations="count").reset_index())
    needed = groups[groups["station_no"].isin(comparable)].groupby("group").size() / 2
    return out[out["stations"] >= out["group"].map(needed)].reset_index(drop=True)


def correlation(x, y, shuffles: int = SHUFFLES, seed: int = 1) -> tuple[float, float]:
    """Pearson's r between x and y, and a two-sided p-value from shuffling y. The pairs are
    sorted first, so the same pairs give the same p-value whatever order they come in."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    order = np.lexsort((y, x))
    x, y = x[order], y[order]
    r = float(np.corrcoef(x, y)[0, 1])
    shuffled = np.random.default_rng(seed).permuted(np.tile(y, (shuffles, 1)), axis=1)
    xc, yc = x - x.mean(), shuffled - shuffled.mean(axis=1, keepdims=True)
    rs = yc @ xc / np.sqrt((yc ** 2).sum(axis=1) * (xc ** 2).sum())
    return r, float((np.sum(np.abs(rs) >= abs(r) - 1e-12) + 1) / (shuffles + 1))


def leave_one_out(x, y) -> float:
    """Predict each y from a straight line fitted to the other pairs. Returns the predictions'
    skill: 1 - (their squared error / that of guessing the other pairs' average). 1 is perfect,
    and 0 or less is no better than the average."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    line_error = mean_error = 0.0
    for i in range(len(x)):
        keep = np.arange(len(x)) != i
        slope, intercept = np.polyfit(x[keep], y[keep], 1)
        line_error += (y[i] - (intercept + slope * x[i])) ** 2
        mean_error += (y[i] - y[keep].mean()) ** 2
    return float(1 - line_error / mean_error)


def drop_one_r(x, y) -> tuple[float, float]:
    """The lowest and highest Pearson's r found by leaving out one pair at a time."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    rs = [np.corrcoef(np.delete(x, i), np.delete(y, i))[0, 1] for i in range(len(x))]
    return float(min(rs)), float(max(rs))
