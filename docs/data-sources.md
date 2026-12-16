# Data sources

What each source offers, how far back it goes, and how to download it. Checked on 2026-12-11 and 2026-12-12.

Raw files are stored unchanged in `data/raw/`. `data/manifest.csv` records each file's source, download date, size and checksum, and `python build.py` checks every file against it before using it. For JMA's daily files, the download date is the one on the file's first line, which is in Japan time.

How the files are downloaded:

- **MLIT river database:** by hand, one gauge at a time, with the gauge page's own download button. The site asks users not to download large amounts or automate retrieval.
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
- **Snow depth in spring.** Automatic stations keep measuring snow depth until the ground is bare, then stop until the next winter (code 0). In 1981–2026, measuring stopped while snow was still on the ground in only 2 of 673 station-springs. So the last day with snow on the ground can be measured.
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

- **Site:** [www1.river.go.jp](https://www1.river.go.jp/). Each gauge has a page, `https://www1.river.go.jp/search/obs?id=<station ID>&komoku_code=02`. With 日流量年表 (daily flow by year) chosen, a green dot marks each year that has data.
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
- **Diversions:** large hydropower intakes take water out of the main river, for example TEPCO's 西大滝 dam and JR East's 宮中 intake. So check where each main-river gauge sits before reading its flow as snowmelt. Not checked yet: whether 小千谷 Ojiya is above or below the point where JR East returns the water it takes at 宮中.
- **Reservoirs:** above 立ヶ花 Tategahana, large dams on the upper Sai River, such as 奈川渡 Nagawado on the Azusa and 高瀬 Takase on the Takase River, store snowmelt and release it later. So Tategahana's spring flow is partly managed.

### How the daily flow files were downloaded

By hand, one gauge at a time, on the gauge's page:

1. Set 検索方法 (search type) to 日流量年表.
2. In the box データを一括でダウンロードする (download the data as a file), press ダウンロード.

This gives a zip, `qd.zip`, with every year that has data. A browser names later downloads `qd (1).zip` and so on, and the station ID inside each zip says which gauge it is. Each is stored unchanged in `data/raw/mlit/`, renamed after the gauge, and `config/gauges.csv` lists the gauges in use.

Downloaded on 2026-12-12: 堀之内 Horinouchi (1960–2024), 小千谷 Ojiya (1960–2024), 六日町 Muikamachi (1981–2024) and 立ヶ花 Tategahana (1993–1997 and 2002–2024).

### Weather stations for each gauge

`config/gauge_stations.csv` lists the study stations in each gauge's catchment. The river analysis averages their winters.

- 立ヶ花 Tategahana: the six Nagano stations upstream of it, on the Chikuma and Sai: Nagano, Matsumoto, Shinano-machi, Ōmachi, Karuizawa and Sugadaira.
- 六日町 Muikamachi: Yuzawa, the only one upstream of it.
- 堀之内 Horinouchi: the Uono valley's three, Koide, Sumon and Yuzawa.
- 小千谷 Ojiya: every basin station except Nagaoka, which is downstream. That's 13 stations.

Hakuba is outside the basin, so no gauge uses it. The lists come from the stations' positions on a map, not from catchment boundaries, so they're worth a second look.

### What's in the MLIT files

Checked on 2026-12-12 for all four gauges. `python build.py` checks most of this automatically.

- **Format.**
  - The zip holds one zip per year, `<station ID>/qd/<year>.zip`, each with one CSV, `<year>.csv`, plus a legend, `凡例.txt`.
  - Each CSV is Shift_JIS (cp932) text with the header 日時,データ,属性, then one row per day: the date, the day's mean flow in m³/s and a status code (属性).
- **Status codes**, from the legend: 0 valid, 1 missing, 2 estimated, 3 station closed, 8 water level affected by construction work. Codes 3 and 8 don't occur in these four files.
- **Missing days** have an empty value. The legend says -9999, so that's read as missing too.
  - Horinouchi: 51 days in 65 years, in 2004, 2006, 2010, 2021 and 2023. 2010 has the most, 25.
  - Ojiya: 12 days, in 2004 and 2006.
  - Muikamachi: 313 days. 181 of them are January to June 1991. The rest are scattered over 1981–1984, 1990, 2004, 2006 and 2019–2024, with 30 in 2023.
  - Tategahana: 5 days, in 2010 and 2015. MLIT has no data at all for 1998–2001, so those years aren't in the file.
  - With up to 3 missing days allowed, these years don't count: Horinouchi 2021 and 2023; Muikamachi 1991 and 2021–2023 (and 1983 and 2006 for the melt's timing); Ojiya 2006 for the melt's timing.
- **Estimated values** appear from 2013 or 2014 at the three Niigata gauges and from 2008 at Tategahana: 147 to 365 days per gauge (Horinouchi 261, Ojiya 365, Muikamachi 147, Tategahana 155). Only 7 to 18 per gauge fall in March to May, the melt season. They're kept with their code, and the analysis counts them as values.
- **Impossible dates in 1993–1997** at Horinouchi, Ojiya and Tategahana, but not Muikamachi. These years have 31 rows for every month, including dates such as 02/30 and 04/31.
  - In 1993–1995 those rows are empty and marked missing. In 1996–1997 they hold values, some of which don't fit the days around them, such as 1996/11/31 = 51.85 m³/s at Horinouchi, between 174.49 and 138.89.
  - The reader drops those rows, and treats any other date it can't read as an error.
  - The real dates in those years aren't shifted. In every year with data, 1996 and 1997 included, each gauge's flow rises on the same day as heavy rain at a JMA station in its valley, or the day after: Koide for Horinouchi, Tōkamachi for Ojiya and Nagano for Tategahana.

## 3. Hydropower: Agency for Natural Resources and Energy, 電力調査統計

- **Where:** the [current year](https://www.enecho.meti.go.jp/statistics/electric_power/ep002/results.html) and the [earlier years](https://www.enecho.meti.go.jp/statistics/electric_power/ep002/results_archive.html). The site blocks automated access, so download in a browser.
- **Downloaded:** table 2-(2) for fiscal 2026 (April to August so far) on 2026-12-11, and fiscal 2016 to 2025 from the earlier-years page on 2026-12-12. The survey took this form in April 2016, when Japan's electricity retail market fully opened. Fiscal 2004–2015 are in the older survey (below).
- **Table 2-(2) 都道府県別発電実績** gives generation by prefecture and source.
  - There is one workbook per fiscal year (April to March), with one sheet per month named like `2026.5`. Fiscal 2016 and 2017 count years in the Heisei era (平成) instead: their files are `2-2-H28.xlsx` and `2-2-H29.xlsx`, and the first sheet is `H28.4` (April 2016).
  - Rows 5–51 are the prefectures and row 52 is the national total.
  - Columns: 水力発電所 (hydro), 火力 (thermal), 原子力 (nuclear), 新エネルギー等 (wind, solar, geothermal, biomass, waste, batteries and their subtotal), その他 (other) and 合計 (total). Batteries (蓄電池) appear from fiscal 2023.
  - Values are in 1,000 kWh (MWh).
  - Most sheets print their publication date (公表時点), and the manifest records them. A later publication can revise the values, and the current year's workbook grows each month. Fiscal 2016 prints no dates, and fiscal 2017 only for April to June.
  - The bracketed 〔バイオマス〕 and 〔廃棄物〕 columns repeat part of thermal, so the new-energy subtotal (計) is wind + solar + geothermal + batteries. Fiscal 2016–2018 print them without the brackets, but their notes say the same, and their subtotals add up without them.
- **Checks.** `python build.py` checks every workbook.
  - Each prefecture's sources add up to its total, and the new-energy parts to their subtotal. They do, within 2 MWh.
  - The prefectures add up to the national total, within 0.1% of it or 50 MWh, whichever is larger. From June 2022 they match exactly. Before that they usually differ by under 15 MWh, from rounding each value to 1 MWh. The largest gaps, in December 2018, are 472 MWh for the total and 0.07% for waste, which look like small revisions.
  - A few single values are negative, which is real. Batteries can charge more than they discharge in a month (Shiga, August 2026). Plants can use more electricity than they generate, probably while shut down: hydro in Chiba (−1 MWh, November 2016), geothermal in Fukushima (2017) and Hokkaido (2019), waste in Aichi (2020) and biomass in Saitama (2026). No prefecture's total is negative.
- **Hydro includes pumped storage.** Hyogo has large pumped-storage plants and little river hydro, yet it shows 82–134 GWh of hydro every month from April to August 2026. The government's own summaries also label hydro 水力（揚水含む）. Pumped storage varies less with the seasons than snowmelt. A steady amount of it doesn't change a correlation with snow or river flow, but changes in how it's run from year to year make spring hydro noisier. Table 1-(1) splits hydro capacity into 一般 (ordinary) and 揚水式 (pumped storage).
- **Older series, fiscal 2004–2015:** on [e-Stat](https://www.e-stat.go.jp/stat-search/files?toukei=00551120), statistics code 00551120.
  - It's monthly, by power company rather than by prefecture.
  - Table 2-(5) 発受電実績（一般電気事業者） splits hydro into 自流式 (run-of-river), 貯水池式 (reservoir) and 揚水式 (pumped storage).
  - It also gives 自流式 可能, the run-of-river output the river flow would have allowed.
  - The survey was designed differently, so it isn't joined to the 2016+ series without checks.
- **Not used for now:** the grid operators' area data (30-minute values from April 2016, by grid area rather than prefecture, with file layouts that change over time).

## Adding or updating a raw file

For example, a newer energy agency workbook for the current fiscal year, or a new gauge:

1. Download it by hand as described above, and put it in `data/raw/<source>/` with a name like the others'. Replacing a file is fine; Git keeps the old one in the history.
2. Add its row to `data/manifest.csv`, or update the old row: the path under `data/`, the publisher, the source page, the download date, the size in bytes, the SHA-256 checksum and a note. To get the size and checksum:
   - Windows PowerShell: `(Get-Item <file>).Length` and `(Get-FileHash <file>).Hash.ToLower()`
   - macOS: `wc -c < <file>` and `shasum -a 256 <file>`
3. For a new MLIT gauge, also add it to `config/gauges.csv`, and its weather stations to `config/gauge_stations.csv`.
4. Run `python build.py`. If a file doesn't match the manifest or fails a check, it stops and says why.

## Terms of use

JMA, the energy agency and e-Stat publish under the Japanese government's standard terms of use, which allow reuse with credit to the source.

MLIT's database uses the Public Data License 1.0 (公共データ利用規約（第1.0版）, [the terms](https://www1.river.go.jp/pdf/WDBrules_20251210.pdf), read on 2026-12-16), which is compatible with CC BY 4.0:

- Anyone may copy, share and adapt the data, commercially too, without asking.
- A public use credits the source with the date the data was accessed, because MLIT updates its data after checking it. The terms' example: 出典：国土交通省 水文水質データベース（https://www1.river.go.jp/）（○年○月○日に参照）.
- A processed version also says that it was processed and by whom, for example …を加工して作成, and mustn't look like MLIT's own, unprocessed data.
- Plain numbers and simple charts aren't protected by copyright at all, so for them the credit is a courtesy.
- The site's usage notes (利用上の注意) add that provisional values (暫定値) may contain errors, and ask users not to collect data regularly with tools.

The animation at the top of the README credits MLIT this way, in English, with the download date of the Horinouchi file (2026-12-12). Before making this repository public, check that every chart credits its sources.
