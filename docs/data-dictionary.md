# Data dictionary

`python build.py` writes these tables to `data/processed/snow_hydro.duckdb`. The column types and keys are in [`pipeline/schema.sql`](../pipeline/schema.sql). Everything is rebuilt from `data/raw` on each run, so editing the database by hand is never needed.

## stations

One row per weather station. The study stations are listed in [`config/stations.csv`](../config/stations.csv); name, prefecture, position, elevation and `snow_list_since` come from JMA's list of snow stations (`data/raw/jma/snow_master_20260324.csv`).

| Column | Meaning |
|---|---|
| `station_no` | JMA station number (観測所番号), e.g. 48910 for Iiyama. The key. |
| `obsdl_code` | The station's code on JMA's download page, e.g. `a0395` (AMeDAS) or `s47610` (staffed weather station). |
| `name_en`, `name_ja` | Station name in English and Japanese. |
| `prefecture` | 長野 (Nagano) or 新潟 (Niigata), as JMA writes it. |
| `lat`, `lon` | Position in decimal degrees. |
| `elevation_m` | Height above sea level, in metres. |
| `snow_list_since` | When the station joined JMA's list of snow stations. Staffed stations measured snow by hand before this date. |
| `in_basin` | `false` for Hakuba, which lies just outside the Shinano basin (in the Hime River basin). |
| `raw_file` | The station's daily file, as a path under `data/`. |

## station_changes

One row per station change that JMA's homogeneity numbers don't flag, from [`config/station_changes.csv`](../config/station_changes.csv). No trend is computed across a change.

| Column | Meaning |
|---|---|
| `station_no` | The station. |
| `first_day` | The first day measured after the change. |
| `reason` | The evidence for the change. |

## jma_daily

One row per station, day and element, from 1980-07-01 to 2026-06-30. These are the values in the raw files, unchanged.

| Column | Meaning |
|---|---|
| `station_no`, `date` | Station and day. |
| `element` | `temp_mean_c`, `temp_max_c`, `temp_min_c` (°C), `precip_mm` (precipitation, mm), `snowfall_cm` (new snow that day, cm), `snow_depth_cm` (deepest snow on the ground that day, cm). |
| `value` | Empty when nothing was measured, for example snow in summer. |
| `quality` | JMA's quality code (品質情報): 8 normal, 5 quasi-normal, 4 too few observations, 2 questionable, 1 missing, 0 not observed. |
| `homogeneity` | JMA's homogeneity number (均質番号). It goes up when the station moves or its instruments or methods change, so a trend that crosses a change may be partly an artefact. |

## season_metrics

One row per station, season and metric. A season is named by the year it starts: season 1990 is July 1990 to June 1991. Every metric covers the core winter, **December to March**.

| Column | Meaning |
|---|---|
| `metric` | See the list below. |
| `value` | The metric for that winter. |
| `days_missing` | December–March days without a usable value. Only quality codes 8 and 5 count as usable. |
| `complete` | `true` when `days_missing` is 3 or fewer. Only complete winters go into the trends. |
| `homogeneity` | JMA's homogeneity number for the metric's element that winter (the higher one if it changed during the winter). |

The metrics:

- `snowfall_cm`: total snowfall, in cm.
- `precip_mm`: total precipitation (rain and snow, as water), in mm.
- `temp_mean_c`: average of the daily mean temperatures, in °C.
- `snow_depth_max_cm`: deepest snow on the ground, in cm.
- `deep_snow_days`: days with at least 50 cm of snow on the ground.

## gauges

One row per river gauge, from [`config/gauges.csv`](../config/gauges.csv).

| Column | Meaning |
|---|---|
| `gauge_id` | MLIT's 15-digit station ID, as in the gauge page's address, e.g. 304031284403110 for Horinouchi. The key. |
| `name_ja`, `name_en` | Gauge name in Japanese and English. |
| `river_ja`, `river_en` | The river it measures. |
| `raw_file` | The gauge's bulk download, as a path under `data/`. |

## river_daily

One row per gauge and day, for every year in the gauge's download (Horinouchi: 1960 to 2024). These are the values in the raw files, unchanged, except that rows for impossible dates such as 02/30 (in 1993–1997) are dropped.

| Column | Meaning |
|---|---|
| `gauge_id`, `date` | Gauge and day. |
| `flow_m3s` | The day's mean flow, in m³/s. Empty when missing. |
| `status` | MLIT's status code (属性): 0 valid, 1 missing, 2 estimated, 3 station closed, 8 water level affected by construction work. |

## generation_monthly

One row per month, prefecture and source, from April 2016, from the energy agency's table 2-(2) 都道府県別発電実績 (one workbook per fiscal year in `data/raw/enecho/`).

| Column | Meaning |
|---|---|
| `month` | The first day of the month. |
| `prefecture` | As the table writes it, e.g. 長野県 (Nagano) or 新潟県 (Niigata). |
| `source` | `hydro` (including pumped storage), `thermal`, `nuclear`, `wind`, `solar`, `geothermal`, `battery` (from April 2023), `new_energy_total` (wind + solar + geothermal + battery), `other` and `total`. Also `biomass_in_thermal` and `waste_in_thermal`: the part of thermal that burns biomass or waste, already counted in `thermal`. |
| `mwh` | Electricity generated, in MWh (the table's 1,000 kWh). A single source can be slightly negative in a month: batteries that charge more than they discharge, or plants that use more electricity than they generate. |
| `published_on` | The sheet's publication date (公表時点). A later publication can revise the values. Empty where the sheet doesn't print one (fiscal 2016, and fiscal 2017 from July). |
| `raw_file` | The workbook, as a path under `data/`. |

## trends

One row per station, metric and period, using the complete winters in that period. There is no row when a station has fewer than 10 complete winters, or when its homogeneity number changes within the period, because JMA flags the values before and after a change as not comparable. That rules out snowfall trends at Nagano, Matsumoto and Karuizawa, whose snowfall method changed in 2005, 2007 and 2009.

| Column | Meaning |
|---|---|
| `period` | `all`: every complete winter from 1980 to 2025. `common`: only 1989 to 2025, the winters every station covers, so stations can be compared fairly. |
| `first_season`, `last_season`, `n_seasons` | The first and last winters used, and how many. |
| `median_value` | The median winter in those years. |
| `slope_per_decade` | Sen's slope (the median of the slopes between every pair of winters), in the metric's unit per 10 years. |
| `slope_low`, `slope_high` | The slope's 95% confidence interval. |
| `mk_s` | Mann-Kendall S: the number of pairs of winters where the later one is higher, minus the number where it is lower. |
| `p_value` | Two-sided Mann-Kendall p-value: how likely a trend this clear would be if there were no trend at all. |
