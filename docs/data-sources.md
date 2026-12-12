# Data sources

What each source offers, how far back it goes, and how to download it. Checked on 2026-12-11.

Raw files are stored unchanged in `data/raw/`. `data/manifest.csv` records each file's source, download date, size and checksum, and `python build.py` checks every file against it before using it. For JMA's daily files, the download date is the one on the file's first line, which is in Japan time.

How the files are downloaded:

- **MLIT river database:** by hand. The site asks users not to download large amounts or automate retrieval.
- **Energy agency:** by hand in a browser. The site blocks automated access.
- **JMA:** the page asks users to avoid excessive automated access, and it limits how much data one download can contain. The three files from notebook 01 were downloaded by hand. The other twelve were downloaded on 2026-12-11 by sending the page's own request, one station at a time and 25 seconds apart (details below).

## 1. Snow and weather: Japan Meteorological Agency (JMA)

- **Download page:** [過去の気象データ・ダウンロード](https://www.data.jma.go.jp/risk/obsdl/index.php). It offers daily (日別値) and monthly (月別値) values, among others. Several stations and items can go in one request, up to a size limit.
- **Station lists:** [ame_master.zip and snow_master.zip](https://www.jma.go.jp/jma/kishou/know/amedas/kaisetsu.html), dated 2026-03-24. `snow_master` lists the 336 stations in Japan that measure snow depth.
- **Snow measurements:** AMeDAS measures snow depth (積雪) and snowfall from the change in depth (降雪). It doesn't measure how much water the snow holds, so the river and power analyses also use winter precipitation and temperature.

Snow-depth stations in or at the edge of the Shinano basin, by elevation. The download code is the station's code on the download page.

| Station | Prefecture | Elevation (m) | JMA no. | Download code | In the snow list since |
|---|---|---|---|---|---|
| 長岡 Nagaoka | Niigata | 23 | 54920 | a0529 | 1980 |
| 小出 Koide | Niigata | 98 | 54935 | a0534 | 1980 |
| 十日町 Tōkamachi | Niigata | 170 | 54945 | a0537 | 1980 |
| 守門 Sumon | Niigata | 222 | 54930 | a0997 | 1980 |
| 飯山 Iiyama | Nagano | 313 | 48910 | a0395 | 1983 |
| 湯沢 Yuzawa | Niigata | 340 | 54960 | a0544 | 1982 |
| 長野 Nagano | Nagano | 418 | 48925 | s47610 | 1997 * |
| 津南 Tsunan | Niigata | 452 | 54965 | a0543 | 1989 |
| 野沢温泉 Nozawa Onsen | Nagano | 576 | 48900 | a0393 | 1980 |
| 松本 Matsumoto | Nagano | 610 | 48936 | s47618 | 2007 * |
| 信濃町 Shinano-machi | Nagano | 685 | 48905 | a0394 | 1981 |
| 大町 Ōmachi | Nagano | 784 | 48930 | a0399 | 1981 |
| 軽井沢 Karuizawa | Nagano | 999 | 48938 | s47622 | 2009 * |
| 菅平 Sugadaira | Nagano | 1,253 | 48935 | a0992 | 1981 |

\* Staffed weather stations, whose codes start with `s`. They measured snow by hand before they joined the snow list.

白馬 Hakuba (703 m, no. 48920, code a0396) and 小谷 Otari (550 m, no. 48915) are just outside the basin, in the Hime River basin. Hakuba is kept as a neighbour because notebook 01 started with it. MLIT also measures snow depth at four points in the Shinano system: 湯沢, 戸狩, 志賀 and 飯綱.

### How the daily files were downloaded

The same settings for every station:

- **Data type:** 日別値 (daily values).
- **Items**, with the codes the page sends: 平均気温 201, 最高気温 202, 最低気温 203, 降水量の合計 101, 降雪量合計 503 and 最深積雪 501.
- **Period:** 1980-07-01 to 2026-06-30, as one continuous period.
- **Display options:** the page's defaults.
  - Values that need care, and values from before a station change, are kept with their quality code and homogeneity number.
  - The CSV holds numbers only, with each date in one column.

The page sends these settings as a form to `https://www.data.jma.go.jp/risk/obsdl/show/table`. On 2026-12-11, Iiyama was downloaded again with these settings. It matched the file used in notebook 01 byte for byte, except for the download time on line 1.

### What's in the JMA files

Checked on 2026-12-11 for all 15 daily files (July 1980 to June 2026). `python build.py` checks most of this automatically.

- **Format.**
  - Shift_JIS (cp932) text with 6 header lines: download time, a blank line, station, item, and two sub-header lines.
  - Each item has a value, a quality code (品質情報) and a homogeneity number (均質番号).
  - The three staffed stations add a fourth column, 現象なし情報 ("no rain or snow that day"), to precipitation, snowfall and snow depth.
- **Column order varies between files.** Iiyama lists 最深積雪 (max snow depth) before 降雪量合計 (snowfall); the others list them the other way round. So columns are read by the names in the header, never by position.
- **Quality codes.**
  - 8 normal, 5 quasi-normal, 4 too few observations, 2 questionable, 1 missing, 0 not observed.
  - JMA uses 8 and 5 in its own statistics, and so does this project. The others count as missing days.
  - At automatic stations, snow items are 0 (not observed) outside the snow season, so an empty snow value in summer means "not measured", not "missing". Staffed stations report 0 with 現象なし情報 instead.
- **Snow records start in different winters.**
  - The automatic stations' first complete snowfall winters run from 1982 to 1986. Tsunan's is 1989, which is why the comparison period starts there.
  - The staffed stations have complete snow records from 1980. They measured snow by hand before joining the snow list.
- **Recent snowfall often has code 4.** Yuzawa has 4 to 24 such days in every winter from 2020 except 2021. Koide, Sumon and Tokamachi have 38 to 45 in 2025–26. So those winters count as incomplete. JMA sometimes revises recent data, so this may change on a later download.
- **Homogeneity numbers** change when a station or its method changes, which can create a jump in a trend.
  - Max and min temperature change at every automatic station on 2003-01-01, then again between 2008-03-26 and 2009-09-29. They aren't used.
  - Snowfall changes at the staffed stations when they moved from measuring snowfall by hand to measuring it automatically: Nagano 2005-10-01, Matsumoto 2007-10-01 and Karuizawa 2009-10-01. So no snowfall trend is computed there.
  - Mean temperature, precipitation and snow depth keep one number throughout every file.
- **A change JMA doesn't flag: Nozawa Onsen, 2008-03-26.**
  - That's the day its max and min temperature numbers change.
  - From then on, its mean temperature runs about 1 °C lower and its winter precipitation about 30% lower than at Iiyama and Shinanomachi. Before, it ran about 1 °C warmer and 1.8 times as wet.
  - The station itself probably moved or changed, so `config/station_changes.csv` lists it and no trend is computed across it.
- **Worth checking later.** The staffed stations moved from measuring snow depth by hand to measuring it automatically when they joined the snow list (1997, 2007 and 2009). JMA keeps their homogeneity number for snow depth, so their snow-depth trends are computed.

## 2. River flow: MLIT Water Information System (水文水質データベース)

- **Site:** [www1.river.go.jp](https://www1.river.go.jp/). Search for a gauge, open it, and choose 日流量年表 (daily flow by year). A green dot marks each year that has data.
- **Gauges:** 77 measure discharge in the Shinano system. These look most useful. Years with daily flow as of 2026-12-11; 2025 and 2026 are not finalized yet.

| Gauge | River | Station ID | Daily flow |
|---|---|---|---|
| 堀之内 Horinouchi | 魚野川 Uono | 304031284403110 | 1960–2024 |
| 小千谷 Ojiya | 信濃川 Shinano (main river) | 304031284403070 | 1960–2024 |
| 六日町 Muikamachi | 魚野川 Uono | 304031284403150 | 1981–2024 |
| 宮野原 Miyanohara | 信濃川 Shinano (main river) | 304031284403100 | 1981–2024 |
| 十日町 Tōkamachi | 信濃川 Shinano (main river) | 304031284403090 | 1986–2024 |
| 生田 Ikuta | 千曲川 Chikuma | 304031284416030 | 1993–97, 2002–24 |
| 杭瀬下 Kuisege | 千曲川 Chikuma | 304031284416080 | 1993–97, 2002–24 |
| 小市 Oichi | 犀川 Sai | 304031284416190 | 1993–97, 2002–24 |
| 立ヶ花 Tategahana | 千曲川 Chikuma | 304031284416100 | 1993–97, 2002–24 |
| 柏尾橋 Kashiobashi | 千曲川 Chikuma | 304031284416135 | 2011–24 |

- **Not usable:** 上高地 Kamikochi (梓川 Azusa, 304031284417020) has no published daily flow.
- **Diversions:** large hydropower intakes take water out of the main river, for example TEPCO's 西大滝 dam and JR East's 宮中 intake. So check where each main-river gauge sits before reading its flow as snowmelt.

## 3. Hydropower: Agency for Natural Resources and Energy, 電力調査統計

- **Where:** the [current year](https://www.enecho.meti.go.jp/statistics/electric_power/ep002/results.html) and the [earlier years](https://www.enecho.meti.go.jp/statistics/electric_power/ep002/results_archive.html). The site blocks automated access, so download in a browser.
- **Table 2-(2) 都道府県別発電実績** gives generation by prefecture and source.
  - There is one workbook per fiscal year (April to March), with one sheet per month named like `2026.5`.
  - Rows 5–51 are the prefectures and row 52 is the national total.
  - Columns: 水力発電所 (hydro), 火力 (thermal), 原子力 (nuclear), 新エネルギー等 (wind, solar, geothermal, biomass, waste, batteries and their subtotal), その他 (other) and 合計 (total).
  - Values are in 1,000 kWh (MWh).
  - The current year's workbook grows each month, so the manifest records its publication date (公表時点).
  - The bracketed 〔バイオマス〕 and 〔廃棄物〕 columns repeat part of thermal, so the new-energy subtotal (計) is wind + solar + geothermal + batteries.
  - In the fiscal 2026 workbook, every prefecture's sources add up exactly to its total, and the prefectures to the national total. `python build.py` checks both for every workbook.
  - A few values are negative, which is real: batteries that charged more than they discharged in a month (Shiga, August 2026), and biomass in Saitama.
  - Other projects' code suggests the table starts in fiscal 2016. That will be confirmed when the earlier workbooks are downloaded.
- **Hydro includes pumped storage.** Hyogo has large pumped-storage plants and little river hydro, yet it shows 82–134 GWh of hydro every month from April to August 2026. The government's own summaries also label hydro 水力（揚水含む）. Pumped storage varies less with the seasons than snowmelt, so spring hydro will be measured as the amount above a baseline. Table 1-(1) splits hydro capacity into 一般 (ordinary) and 揚水式 (pumped storage).
- **Older series, fiscal 2004–2015:** on [e-Stat](https://www.e-stat.go.jp/stat-search/files?toukei=00551120), statistics code 00551120.
  - It's monthly, by power company rather than by prefecture.
  - Table 2-(5) 発受電実績（一般電気事業者） splits hydro into 自流式 (run-of-river), 貯水池式 (reservoir) and 揚水式 (pumped storage).
  - It also gives 自流式 可能, the run-of-river output the river flow would have allowed.
  - The survey was designed differently, so it isn't joined to the 2016+ series without checks.
- **Not used for now:** the grid operators' area data (30-minute values from April 2016, by grid area rather than prefecture, with file layouts that change over time).

## Terms of use

JMA, the energy agency and e-Stat publish under the Japanese government's standard terms of use, which allow reuse with credit to the source. MLIT's database has its own usage notes (利用上の注意). Read each site's terms before making this repository public.
