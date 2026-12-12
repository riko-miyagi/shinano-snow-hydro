# Data sources

What each source offers, how far back it goes, and how to download it. Checked on 2026-12-11.

All raw files are downloaded by hand and stored unchanged in `data/raw/`, and `data/manifest.csv` records each file's source, download date and checksum. Nothing is scraped:

- The MLIT river database asks users not to download large amounts or automate retrieval.
- The energy agency's site blocks automated access.
- JMA limits how much data one download can contain.

## 1. Snow and weather: Japan Meteorological Agency (JMA)

- **Download page:** [過去の気象データ・ダウンロード](https://www.data.jma.go.jp/risk/obsdl/index.php). It offers daily (日別値) and monthly (月別値) values, among others. Several stations and items can go in one request, up to a size limit.
- **Station lists:** [ame_master.zip and snow_master.zip](https://www.jma.go.jp/jma/kishou/know/amedas/kaisetsu.html), dated 2026-03-24. `snow_master` lists the 336 stations in Japan that measure snow depth.
- **Snow measurements:** AMeDAS measures snow depth (積雪) and snowfall from the change in depth (降雪). It doesn't measure how much water the snow holds, so the river and power analyses also use winter precipitation and temperature.

Snow-depth stations in or at the edge of the Shinano basin, by elevation:

| Station | Prefecture | Elevation (m) | JMA no. | In the snow list since |
|---|---|---|---|---|
| 長岡 Nagaoka | Niigata | 23 | 54920 | 1980 |
| 小出 Koide | Niigata | 98 | 54935 | 1980 |
| 十日町 Tōkamachi | Niigata | 170 | 54945 | 1980 |
| 守門 Sumon | Niigata | 222 | 54930 | 1980 |
| 飯山 Iiyama | Nagano | 313 | 48910 | 1983 |
| 湯沢 Yuzawa | Niigata | 340 | 54960 | 1982 |
| 長野 Nagano | Nagano | 418 | 48925 | 1997 * |
| 津南 Tsunan | Niigata | 452 | 54965 | 1989 |
| 野沢温泉 Nozawa Onsen | Nagano | 576 | 48900 | 1980 |
| 松本 Matsumoto | Nagano | 610 | 48936 | 2007 * |
| 信濃町 Shinano-machi | Nagano | 685 | 48905 | 1981 |
| 大町 Ōmachi | Nagano | 784 | 48930 | 1981 |
| 軽井沢 Karuizawa | Nagano | 999 | 48938 | 2009 * |
| 菅平 Sugadaira | Nagano | 1,253 | 48935 | 1981 |

\* Staffed weather stations. Older manual snow records may exist; check on the download page.

白馬 Hakuba (703 m, no. 48920) and 小谷 Otari (550 m, no. 48915) are just outside the basin, in the Hime River basin. MLIT also measures snow depth at four points in the Shinano system: 湯沢, 戸狩, 志賀 and 飯綱.

### What's in the JMA files

These notes come from the first three files (Iiyama, Hakuba and Sugadaira, daily, July 1980 to June 2026), checked on 2026-12-11.

- **Format.** Shift_JIS (cp932) text with 6 header lines: download time, a blank line, station, item, and two sub-header lines. Each item has three columns: the value, a quality code (品質情報) and a homogeneity number (均質番号).
- **Column order varies between files.** Iiyama lists 最深積雪 (max snow depth) before 降雪量合計 (snowfall); the others list them the other way round. So read columns by the names in the header, never by position.
- **Quality codes.**
  - 8 normal, 5 quasi-normal, 4 insufficient data, 2 questionable, 1 missing, 0 not observed.
  - Snow items are 0 (not observed) outside the snow season, about 5,600–6,200 days per file. An empty snow value in summer means "not measured", not "missing".
- **Snow records start in different winters:** Hakuba December 1980, Sugadaira November 1981, Iiyama November 1983.
- **Homogeneity numbers.** They change when a station or its method changes, which can create a jump in a trend.
  - In these files they change only for max and min temperature: 2003-01-01 at all three stations, then 2008-10-09 at Iiyama and 2008-03-26 at Hakuba and Sugadaira.
  - Snow, precipitation and mean temperature keep one number throughout, so their trends aren't affected.
- **Missing days are few.** The most is 103 days without temperature at Iiyama.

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
