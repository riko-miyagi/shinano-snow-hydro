"""Turn daily river flows into one value per gauge, year and metric.

- spring_flow_m3s: the mean flow from March to May, over the days with a value. These are the
  months when the snowmelt lifts the Niigata rivers well above their yearly average (notebook 03
  shows each gauge's months).
- half_flow_day: the day of the year by which half of the January-to-June flow has passed
  (1 is January 1). An earlier melt moves it earlier.
- A year counts as complete for a metric when at most 3 days in its months have no value. For
  half_flow_day, those days are filled in with a straight line between the days around them.
  Estimated values (status 2) count as values, since MLIT publishes them as part of its record.
"""
import numpy as np
import pandas as pd

MAX_MISSING_DAYS = 3
SPRING_MONTHS = [3, 4, 5]
HALF_FLOW_MONTHS = [1, 2, 3, 4, 5, 6]


def river_metrics(daily: pd.DataFrame, spring_months=SPRING_MONTHS, half_flow_months=HALF_FLOW_MONTHS,
                  max_missing: int = MAX_MISSING_DAYS) -> pd.DataFrame:
    """daily has gauge_id, date and flow_m3s. Returns one row per gauge, year and metric:
    gauge_id, year, metric, value, days_missing and complete. The other arguments are the
    choices above; notebook 03 changes them to see whether the results depend on them."""
    daily = daily.assign(year=daily["date"].dt.year, month=daily["date"].dt.month)
    rows = []
    for (gauge_id, year), days in daily.groupby(["gauge_id", "year"]):
        spring = days.loc[days["month"].isin(spring_months), "flow_m3s"]
        first_half = days[days["month"].isin(half_flow_months)].set_index("date")["flow_m3s"]
        rows.append((gauge_id, year, "spring_flow_m3s", spring.mean(), spring.isna().sum()))
        rows.append((gauge_id, year, "half_flow_day", half_flow_day(first_half), first_half.isna().sum()))
    out = pd.DataFrame(rows, columns=["gauge_id", "year", "metric", "value", "days_missing"])
    out["complete"] = out["days_missing"] <= max_missing
    return out


def half_flow_day(flow: pd.Series) -> float:
    """The day of the year by which half of the flow in a series indexed by date has passed."""
    filled = flow.interpolate(limit_direction="both")
    if filled.isna().all():
        return np.nan
    passed = filled.cumsum().to_numpy()
    return float(filled.index[np.searchsorted(passed, passed[-1] / 2)].day_of_year)
