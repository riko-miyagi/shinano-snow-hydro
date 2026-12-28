# Shinano snow to hydropower

Does winter snow in Japan's Shinano River basin (Nagano and Niigata) predict how much water its rivers carry in spring, and how much hydropower the region generates?

**Short answer:** yes for spring river flow at the three Niigata gauges, no at Tategahana in Nagano, and only tentatively for hydropower.

I snowboard in Japan, and the snow there piqued my curiosity. I found a way to link it to my energy work, which became this project.

![Snow stripes: one stripe for each winter from 1989 to 2025 at 10 weather stations in the Shinano River basin. Red means less snow than a typical winter, grey typical, blue more. Before 2015 most winters are grey or blue; since 2015, 8 of 11 are red and none is blue.](figures/snow_stripes.png)

Each stripe is one winter. How to read it is in [the plain-language guide](docs/explained-simply.md#the-snow-stripes), and the numbers behind it are in [figures/snow_stripes.csv](figures/snow_stripes.csv).

![Animation of a typical year in Niigata, October to September, in three charts. Snow on the ground at 6 weather stations builds from early December to 166 cm on 21 February and is gone by late April. The Uono River at Horinouchi peaks at 352 m³/s on 22 April as the snow melts, 4.9 times its lowest, in October. Niigata's hydropower is highest in April (826 GWh) and May (790 GWh), against 423 GWh in February.](figures/snow_to_power.svg)

A typical year, October to September: first the snow, then the river, then the power. How to read it is in [the plain-language guide](docs/explained-simply.md#the-snow-to-power-animation), and the numbers behind it are in [figures/snow_to_power_daily.csv](figures/snow_to_power_daily.csv) and [figures/snow_to_power_monthly.csv](figures/snow_to_power_monthly.csv).

**Status:** all three stages have results, December 2026. Stage 3 rests on only 10 springs of generation data, so it's a first look.

**New to all of this?** [docs/explained-simply.md](docs/explained-simply.md) explains the whole project from scratch: the place, the snow, the electricity, the data, the tools and the results, with no background needed.

## The three stages

1. **Snow.** Trends at 14 Japan Meteorological Agency (JMA) stations in the basin, from 23 m to 1,253 m above sea level, plus Hakuba just outside it. Done: see below.
2. **River flow.** Does winter snow predict spring flow, and is the melt arriving earlier? Daily flow at four gauges of Japan's Ministry of Land, Infrastructure, Transport and Tourism (MLIT), from 1960 at the longest-running. Done: see below.
3. **Hydropower.** Spring hydro generation in Nagano and Niigata against that winter's snow and that spring's river flow, using monthly generation by prefecture from the Agency for Natural Resources and Energy, from April 2016. Done: see below.

The choices behind the results, and whether changing them changes the answer, are listed in [docs/choices.md](docs/choices.md).

## Stage 1: snow, winters 1989–2025

![Change per decade at each station](figures/trends_by_station.png)

<!-- Write in your own words: what you take from this. -->

At the basin's 14 stations, from December to March:

- Snowfall fell at a median rate of 9.3% per decade, across the 10 stations with a snowfall trend. It fell at nine of them, six at p < 0.05. The one rise, 1.8% per decade at Nagaoka, the lowest station, could be chance (p = 0.70).
- That holds whether a winter may miss 0, 3 or 10 days and whether the comparison starts in 1983 or 1989. The median fall stays between 9% and 11% per decade, with 6 to 9 stations falling at p < 0.05.
- Lower stations are not losing snowfall faster. The weak link with elevation goes the other way (r = −0.32).
- Mean temperature rose by a median 0.21 °C per decade, while precipitation hardly changed (median −0.1% per decade).
- Four stations have no snowfall trend, because the station changed during the period: Nagano, Matsumoto, Karuizawa and Nozawa Onsen. Nozawa Onsen also has no trend for the other measures. [docs/data-sources.md](docs/data-sources.md) explains why.

The details, every winter at every station and the tables behind the charts are in [notebooks/02_snow_trends.ipynb](notebooks/02_snow_trends.ipynb). [notebooks/01_explore_data.ipynb](notebooks/01_explore_data.ipynb) is the first exploration, with three stations.

## Stage 2: river flow, 1960–2024

![Deepest snow and the spring flow after it, at four gauges](figures/snow_and_spring_flow.png)

<!-- Write in your own words: what you take from this. -->

At four gauges, from Tategahana on the Nagano side to Ojiya on the main river in Niigata:

- In Niigata, a winter's deepest snow predicts the next spring's river flow (March to May). At Horinouchi on the Uono River, r = 0.90 over 34 springs. It's 0.79 at Muikamachi, upstream, and 0.68 at Ojiya. The deepest snow predicts better than total snowfall, precipitation or temperature.
- At Tategahana it doesn't (r = 0.10). This is likely because its weather stations sit far below the mountains that feed it, and large dams upstream store the melt, though neither is tested here.
- The melt may be coming a little earlier. At the three Niigata gauges, the day by which half of the January to June flow has passed (mid-April in a median year) moves 0.6 to 1.8 days earlier per decade, whichever months or missing-day limit are used, but it's rarely clear at p < 0.05.
- The weather stations agree. Since 1989, the last day with snow on the ground has moved earlier at 11 of the 13 basin stations, by a median of 2.2 days per decade, though only Nagano's change is clear on its own. The exceptions are Koide and Sumon in the Uono valley.
- Spring flow has no steady trend. Horinouchi's fell 2.7% per decade over 1960–2024 (p = 0.046), but not from 1981 on. Since 1989, total snowfall in the Uono valley has fallen but the deepest snow hasn't, and spring flow follows the deepest snow.
- The choices behind these results hardly matter. With spring as April to June or March to June, or with 0 or 10 missing days allowed, the snow-to-flow correlation stays between 0.66 and 0.90 at the Niigata gauges.

- As a test of prediction, each spring was left out in turn and predicted from a line fitted to the others. Against guessing the average spring, this cuts the squared error by 80% at Horinouchi, 58% at Muikamachi and 41% at Ojiya. At Tategahana it does slightly worse than the average.

![The melt's midpoint each year at four gauges](figures/melt_timing.png)

![Change in the last day with snow on the ground at each station](figures/snow_cover_end.png)

## Stage 3: hydropower, springs 2017–2026

![Spring hydro generation against snow and river flow](figures/spring_hydro.png)

<!-- Write in your own words: what you take from this. -->

- Niigata's spring hydro generation rises with the deepest snow of the winter before: r = 0.72 over 10 springs (p = 0.02).
- Nagano's follows its river instead: r = 0.80 with Tategahana's spring flow over 8 springs (p = 0.02), but −0.13 with its snow.
- Month by month, hydro generation rises and falls with the river, even compared with the same month in other years: r = 0.61 in Niigata (against Horinouchi) and 0.52 in Nagano (against Tategahana).
- These hold with other months (April to June), other weather stations, or Ojiya instead of Horinouchi, except Niigata's link with its river, which ranges from 0.53 to 0.79 on 6 to 8 springs.
- Leaving out one spring at a time, Niigata's r with snow stays between 0.66 and 0.82, but its r with the river ranges from 0.33 to 0.88. Predicting each left-out spring cuts the squared error by 38% for Niigata from its snow, and by only 17% to 23% from either prefecture's river. Nagano's snow does no better than the average.
- Changes in generating capacity over these years haven't been checked.
- Generation by prefecture starts in April 2016, so there are only 10 springs, and hydro includes pumped storage. Treat this stage as a first look.

The details and the tables behind the charts are in [notebooks/03_rivers_and_hydropower.ipynb](notebooks/03_rivers_and_hydropower.ipynb).

## How it works

```
python build.py                # check the raw files, then rebuild the database
python draw_stripes.py         # redraw the snow stripes at the top of this page
python draw_snow_to_power.py   # redraw the animation of a typical year below them
python check_prediction.py     # leave-one-year-out checks for stages 2 and 3
python -m unittest             # run the tests
```

After every push, GitHub also runs all five on a fresh computer and shows on the repository's Actions tab whether they passed. The steps are in [.github/workflows/tests.yml](.github/workflows/tests.yml).

`build.py` reads the raw files in `data/raw/`, which are never edited:

1. It checks each file's size and SHA-256 checksum against `data/manifest.csv`.
2. It checks each JMA file for the right station, every day exactly once, known quality codes and plausible values.
3. It checks each MLIT river file for the right gauge, every day of each year exactly once, known status codes and plausible flows.
4. It checks each energy agency workbook: all 47 prefectures every month, sources that add up to each total, and prefectures that add up to the national total, allowing for rounding.
5. If anything fails, it stops and says why. Otherwise it writes `data/processed/snow_hydro.duckdb`.

The database's tables are described in [docs/data-dictionary.md](docs/data-dictionary.md), and its schema is in [pipeline/schema.sql](pipeline/schema.sql). The notebooks only read the database. Notebook 03 also uses the pipeline's own, tested functions for its statistics.

| Folder | What's in it |
|---|---|
| `data/raw/` | Downloaded files, unchanged, each listed in `data/manifest.csv` |
| `config/` | The weather stations and river gauges used, the stations in each gauge's catchment, and station changes that JMA's data doesn't flag |
| `pipeline/` | Reading the files, data checks, winter and river metrics, trend tests and the snow-to-flow comparison |
| `tests/` | Unit tests for the pipeline, the snow stripes and the animation |
| `notebooks/` | Exploration (01), snow results (02), and river and hydropower results (03) |
| `figures/` | Charts saved by notebooks 02 and 03, the snow stripes saved by `draw_stripes.py` and the animation saved by `draw_snow_to_power.py`, with the numbers behind those two in CSV files |
| `docs/` | Data sources, download settings, the data dictionary, the analysis choices, and a plain-language guide to the whole project |

## Data

Sources, years, download settings and access rules are in [docs/data-sources.md](docs/data-sources.md). JMA, the energy agency and e-Stat publish under the Japanese government's standard terms, which allow reuse with credit to the source. MLIT's river database uses the Public Data License 1.0, which also allows reuse, with credit, the date the data was accessed and who processed it.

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
