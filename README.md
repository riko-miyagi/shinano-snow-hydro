# Shinano snow to hydropower

Does winter snow in Japan's Shinano River basin (Nagano and Niigata) predict how much water its rivers carry in spring, and how much hydropower the region generates?

**Status:** setting up (December 2026). The first version of the snow analysis, a notebook covering three stations, will be added from an earlier project.

<!-- Write in your own words: why this question, and the decisions you make along the way. -->

## Plan

1. **Snow.** Trends at about 14 Japan Meteorological Agency (JMA) stations in the basin, from 23 m to 1,253 m above sea level, winters 1980–81 onward.
2. **River flow.** Does winter snow predict spring flow, and is the melt arriving earlier? Daily flow from Japan's Ministry of Land, Infrastructure, Transport and Tourism (MLIT), 1960–2024 at the longest-running gauges.
3. **Hydropower.** Spring hydro generation in Nagano and Niigata against that winter's snow, using monthly generation by prefecture from the Agency for Natural Resources and Energy.

## Data

Every raw file is downloaded by hand and kept unchanged in `data/raw/`. `data/manifest.csv` records where each one came from, when, and its SHA-256 checksum, so a changed or damaged file shows up. Everything else is built from these files by the project's code. Sources, years and access rules are in [docs/data-sources.md](docs/data-sources.md).

## Setup

Tested with Python 3.14.11.

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS
pip install -r requirements.txt
```

Open the folder in VS Code, which offers to install the Python and Jupyter extensions listed in `.vscode/extensions.json`.
