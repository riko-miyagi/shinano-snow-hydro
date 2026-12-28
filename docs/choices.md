# Analysis choices

The choices behind the results, where each one is set, and whether changing it changes the answer. Notebooks 02 and 03 re-run the results with other choices; the checks below come from them. Any of these can still change.

## Stage 1: snow

| Choice | Now | Set in | Checked with other choices? |
|---|---|---|---|
| Usable JMA values | Quality codes 8 (normal) and 5 (quasi-normal), as in JMA's own statistics | `USABLE_QUALITY` in `pipeline/seasons.py` | No. Notebook 01 counted any value that wasn't empty. |
| The winter | December to March | `CORE_MONTHS` in `pipeline/seasons.py` | No |
| Missing days a winter may have | 3 | `MAX_MISSING_DAYS` in `pipeline/seasons.py` | Yes, in notebook 02. With 0 or 10, the median snowfall change stays between −9% and −11% per decade. |
| The comparison period | Winters 1989 to 2025, because Tsunan starts in 1989 | `COMMON_SEASONS` in `build.py` | Yes, in notebook 02. Starting in 1983 gives the same picture. |
| Station changes | No trend across a change in JMA's homogeneity number, or across a change in `config/station_changes.csv` (Nozawa Onsen, 2008) | `pipeline/trends.py` | Not applicable: a trend across a change would partly measure the change. |
| Fewest winters for a trend | 10 | `MIN_SEASONS` in `pipeline/trends.py` | No |

## Stage 2: river flow

| Choice | Now | Set in | Checked with other choices? |
|---|---|---|---|
| Spring | March to May | `SPRING_MONTHS` in `pipeline/rivers.py` | Yes, in notebook 03. With April to June or March to June, the snow-to-flow r stays between 0.66 and 0.90 at the Niigata gauges. |
| The melt's timing | The day by which half of the January to June flow has passed | `HALF_FLOW_MONTHS` in `pipeline/rivers.py` | Yes, in notebook 03. January to May, February to June or January to July: always earlier at the Niigata gauges, by 0.6 to 1.8 days per decade, but rarely at p < 0.05. |
| Missing days a river year may have | 3 | `MAX_MISSING_DAYS` in `pipeline/rivers.py` | Yes, in notebook 03. With 0 or 10, the same picture. |
| MLIT's estimated values | Counted as values | `pipeline/rivers.py` | No. Only 7 to 18 days per gauge fall in March to May. |
| The weather stations for each gauge | The study stations in its catchment, picked from a map | `config/gauge_stations.csv` | Yes, in notebook 03. All basin stations instead weakens the link at the Uono gauges (0.57 and 0.70 instead of 0.79 and 0.90). |
| The winter measure that's featured | The deepest snow on the ground | Notebook 03 | Notebook 03 shows all four measures; the deepest snow correlates best at the Niigata gauges. |
| A winter for a group of stations | The average of each station's winter as a % of its median winter (°C above median for temperature), with at least half the stations | `pipeline/compare.py` | No |
| Snow on the ground, for the end of the snow cover | At least 1 cm | `SNOW_COVER_CM` in `pipeline/seasons.py` | No |
| The correlation test | Pearson's r, with a p-value from 10,000 random shuffles of the years | `pipeline/compare.py` | Not applicable |

## Stage 3: hydropower

| Choice | Now | Set in | Checked with other choices? |
|---|---|---|---|
| Spring generation | March to May | Notebook 03 | Yes, in notebook 03. April to June gives the same picture. |
| The weather stations for each prefecture | All of the prefecture's study stations | Notebook 03 | Yes, in notebook 03. The basin stations only, or the gauge's catchment stations only, give the same picture. |
| The river for each prefecture | Horinouchi for Niigata, Tategahana for Nagano | `PREFECTURE_GAUGE` in notebook 03 | Yes, in notebook 03. Ojiya gives r = 0.53 for Niigata against Horinouchi's 0.59. Niigata's river link is the result that depends most on the choices. |
| Pumped storage | Included, because table 2-(2) doesn't separate it | The energy agency's table | Can't be checked with this table. |

## Prediction checks

| Choice | Now | Set in | Checked with other choices? |
|---|---|---|---|
| Testing prediction | Leave one year out, fit a straight line to the rest, and compare its squared error with that of guessing their average. The winter index's station medians still use every year. | `leave_one_out` in `pipeline/compare.py`, run by `check_prediction.py` | No |

## The snow stripes

These change only the picture at the top of the README, not any result.

| Choice | Now | Set in | Checked with other choices? |
|---|---|---|---|
| The stations | The 10 basin stations with a snowfall trend for winters 1989 to 2025, the same as in the stage 1 results | `draw_stripes.py` | Not applicable |
| A typical winter | The station's median December to March snowfall, winters 1989 to 2025 | `pipeline/compare.py` (the snow index) | No |
| The band for all the stations | The snow index: the average of the stations with a complete winter, when at least half have one (never fewer than 6 here) | `pipeline/compare.py` | Yes, in `draw_stripes.py`, which prints the check: with the middle station instead of the average, 2 of the 37 winters change colour. |
| The colour classes | Grey from 87% to 115% of a typical winter, then steps at 70% and 143%, and at 50% and 200% | `EDGES` in `draw_stripes.py` | No |

## The snow-to-power animation

These change only the animation near the top of the README, not any result.

| Choice | Now | Set in | Checked with other choices? |
|---|---|---|---|
| The snow stations | Niigata's 6 weather stations, because the hydropower is all of Niigata | `STATIONS_IN` in `draw_snow_to_power.py` | No |
| A station outside its snow season | 0 cm before its first and after its last measurement in a year, since JMA measures from before the first snow until the ground is bare. A day's average needs at least 4 of the 6 stations. | `station_average` in `draw_snow_to_power.py` | No |
| A typical day | The median of that day over winters 1989–90 to 2025–26 (snow) and October 1989 to September 2024 (river) | `draw_snow_to_power.py` | No |
| Smoothing | Each day averaged with the 3 days either side, wrapping from September to October | `smooth7` in `draw_snow_to_power.py` | Yes, in `draw_snow_to_power.py`, which prints the peaks without it: the snow 170 cm on 19 February instead of 166 cm on 21 February, the river 374 m³/s on 19 April instead of 352 m³/s on 22 April. |
| The river | The Uono River at Horinouchi, the gauge whose spring flow follows the snow most closely (r = 0.90) | `HORINOUCHI` in `draw_snow_to_power.py` | No |
| A typical month of hydropower | The median of that calendar month, April 2016 to August 2026, pumped storage included | `typical_month` in `draw_snow_to_power.py` | No |
| The timing | December to May play slower (2 seconds a month, 1.8 for May) than the other months (0.8). The year plays 3 times, then the last frame stays. | `MONTH_SECONDS` and `PLAYS` in `draw_snow_to_power.py` | Not applicable |

## Data checks

These decide whether `python build.py` accepts a raw file. They don't change any values.

| Check | Now | Set in |
|---|---|---|
| A prefecture's sources add up to its total | Within 5 MWh | `ROUNDING_MWH` in `pipeline/checks.py` |
| The prefectures add up to the national total | Within 0.1% of it or 50 MWh, whichever is larger | `NATIONAL_SHARE` and `NATIONAL_MIN_MWH` in `pipeline/checks.py` |
| Negative values | A single source may be negative; a prefecture's total may not | `pipeline/checks.py` |
| River flows | Between 0 and 20,000 m³/s | `FLOW_RANGE` in `pipeline/checks.py` |
