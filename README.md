# Shinano snow to hydropower

Does winter snow in Japan's Shinano River basin (Nagano and Niigata) predict how much water its rivers carry in spring, and how much hydropower the region generates?

**Status:** stage 1 (snow) is built, December 2026. For stages 2 and 3, the first river-flow data and all the generation data are loaded and checked. Their analysis is next.

<!-- Write in your own words: why this question, and the decisions you make along the way. -->

## Plan

1. **Snow.** Trends at 14 Japan Meteorological Agency (JMA) stations in the basin, from 23 m to 1,253 m above sea level, plus Hakuba just outside it. Done: see below.
2. **River flow.** Does winter snow predict spring flow, and is the melt arriving earlier? Daily flow from Japan's Ministry of Land, Infrastructure, Transport and Tourism (MLIT), 1960–2024 at the longest-running gauges.
3. **Hydropower.** Spring hydro generation in Nagano and Niigata against that winter's snow, using monthly generation by prefecture from the Agency for Natural Resources and Energy.

## Stage 1: snow, winters 1989–2025

![Change per decade at each station](figures/trends_by_station.png)

<!-- Write in your own words: what you take from this. -->

At the basin's 14 stations, from December to March:

- Snowfall fell at a median rate of 9.3% per decade, across the 10 stations with a snowfall trend. Six fell at p < 0.05, and none rose.
- That holds whether a winter may miss 0, 3 or 10 days and whether the comparison starts in 1983 or 1989. The median fall stays between 9% and 11% per decade, with 6 to 9 stations falling at p < 0.05.
- Lower stations are not losing snowfall faster. The weak link with elevation goes the other way (r = −0.32).
- Mean temperature rose by a median 0.21 °C per decade, while precipitation hardly changed (median −0.1% per decade).
- Four stations have no snowfall trend, because the station changed during the period: Nagano, Matsumoto, Karuizawa and Nozawa Onsen. Nozawa Onsen also has no trend for the other measures. [docs/data-sources.md](docs/data-sources.md) explains why.

The details, every winter at every station and the tables behind the charts are in [notebooks/02_snow_trends.ipynb](notebooks/02_snow_trends.ipynb). [notebooks/01_explore_data.ipynb](notebooks/01_explore_data.ipynb) is the first exploration, with three stations.

## How it works

```
python build.py        # check the raw files, then rebuild the database
python -m unittest     # run the tests
```

`build.py` reads the raw files in `data/raw/`, which are never edited:

1. It checks each file's size and SHA-256 checksum against `data/manifest.csv`.
2. It checks each JMA file for the right station, every day exactly once, known quality codes and plausible values.
3. It checks each MLIT river file for the right gauge, every day of each year exactly once, known status codes and plausible flows.
4. It checks each energy agency workbook: all 47 prefectures every month, sources that add up to each total, and prefectures that add up to the national total, allowing for rounding.
5. If anything fails, it stops and says why. Otherwise it writes `data/processed/snow_hydro.duckdb`.

The database's tables are described in [docs/data-dictionary.md](docs/data-dictionary.md), and its schema is in [pipeline/schema.sql](pipeline/schema.sql). The notebooks only read the database.

| Folder | What's in it |
|---|---|
| `data/raw/` | Downloaded files, unchanged, each listed in `data/manifest.csv` |
| `config/` | The weather stations and river gauges used, and station changes that JMA's data doesn't flag |
| `pipeline/` | Reading the files, data checks, winter metrics and trend tests |
| `tests/` | Unit tests for the pipeline |
| `notebooks/` | Exploration (01) and results (02) |
| `figures/` | Charts saved by notebook 02 |
| `docs/` | Data sources, download settings and the data dictionary |

## Data

Sources, years, download settings and access rules are in [docs/data-sources.md](docs/data-sources.md). JMA, the energy agency and e-Stat publish under the Japanese government's standard terms, which allow reuse with credit to the source.

## Setup

Tested with Python 3.14.11.

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS
pip install -r requirements.txt
python build.py
```

Open the folder in VS Code, which offers to install the Python and Jupyter extensions listed in `.vscode/extensions.json`.
