import hashlib
import io
import math
import re
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree

import numpy as np
import openpyxl
import pandas as pd

import draw_snow_to_power as snow_to_power
import draw_stripes
from pipeline import checks, compare, enecho, jma, mlit, rivers, seasons, trends


def read_text_as_jma_file(text: str):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "test.csv"
        path.write_bytes(text.encode("cp932"))
        return jma.read_daily(path)


class ReadJmaTests(unittest.TestCase):
    def test_columns_are_found_by_name(self):
        # Like the Iiyama file: snow depth comes before snowfall.
        name, daily = read_text_as_jma_file(
            "ダウンロードした時刻：2026/12/12 10:53:51\r\n\r\n"
            ",飯山,飯山,飯山,飯山,飯山,飯山\r\n"
            "年月日,最深積雪(cm),最深積雪(cm),最深積雪(cm),降雪量合計(cm),降雪量合計(cm),降雪量合計(cm)\r\n"
            ",,,,,,\r\n"
            ",,品質情報,均質番号,,品質情報,均質番号\r\n"
            "1990/1/1,35,8,1,5,8,1\r\n"
            "1990/1/2,,1,1,0,8,1\r\n"
        )
        self.assertEqual(name, "飯山")
        value = daily.set_index(["element", "date"])["value"]
        self.assertEqual(value["snow_depth_cm", pd.Timestamp("1990-01-01")], 35)
        self.assertEqual(value["snowfall_cm", pd.Timestamp("1990-01-01")], 5)
        self.assertTrue(math.isnan(value["snow_depth_cm", pd.Timestamp("1990-01-02")]))
        self.assertEqual(daily["quality"].tolist(), [8, 1, 8, 8])

    def test_staffed_station_extra_column(self):
        # Staffed stations add 現象なし情報 (no rain or snow that day) before the quality code.
        _, daily = read_text_as_jma_file(
            "ダウンロードした時刻：2026/12/12 10:55:05\r\n\r\n"
            ",長野,長野,長野,長野,長野,長野,長野\r\n"
            "年月日,平均気温(℃),平均気温(℃),平均気温(℃),降水量の合計(mm),降水量の合計(mm),降水量の合計(mm),降水量の合計(mm)\r\n"
            ",,,,,,,\r\n"
            ",,品質情報,均質番号,,現象なし情報,品質情報,均質番号\r\n"
            "1980/7/1,21.3,8,1,0,1,8,1\r\n"
            "1980/7/2,19.2,8,1,2.0,0,5,1\r\n"
        )
        precip = daily[daily["element"] == "precip_mm"]
        self.assertEqual(precip["value"].tolist(), [0.0, 2.0])
        self.assertEqual(precip["quality"].tolist(), [8, 5])

    def test_japanese_dates(self):
        self.assertEqual(jma.parse_japanese_date("昭55.12.1"), pd.Timestamp("1980-12-01"))
        self.assertEqual(jma.parse_japanese_date("平元.11.1"), pd.Timestamp("1989-11-01"))
        self.assertEqual(jma.parse_japanese_date("平9.3.3"), pd.Timestamp("1997-03-03"))


class ReadEnechoTests(unittest.TestCase):
    """A two-prefecture workbook laid out like the fiscal 2026 one."""

    ROWS = [
        ["２－（２）．都道府県別発電実績　（２０２６年４月）"] + [None] * 9 + ["２０２６年１１月３０日公表時点", None, "（単位：1,000kWh）"],
        ["都道府県", "水力発電所", "火力発電所", "原子力発電所", "新エネルギー等発電所"] + [None] * 6 + ["その他", "合計"],
        [None] * 4 + ["風力", "太陽光", "地熱", "〔バイオマス〕", "〔廃棄物〕", "蓄電池", "計", None, None],
        [None] + ["電力量"] * 12,
        ["長野県", 700, 0, 0, 1, 2, 0, 0, 0, 0, 3, 0, 703],
        ["新潟県", 800, 2000, 0, 0, 5, 0, 10, 0, 1, 6, 0, 2806],
        ["合　計", 1500, 2000, 0, 1, 7, 0, 10, 0, 1, 9, 0, 3509],
    ]

    def read(self, rows, sheet_name="2026.4"):
        wb = openpyxl.Workbook()
        wb.active.title, wb.active.sheet_state = "Sheet1", "hidden"
        sheet = wb.create_sheet(sheet_name)
        for row in rows:
            sheet.append(row)
        wb.create_sheet("2026年度")  # the yearly totals, which aren't read
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "2-2-2026.xlsx"
            wb.save(path)
            return enecho.read_generation(path)

    def test_reads_columns_by_name(self):
        prefectures, totals = self.read(self.ROWS)
        hydro = prefectures[prefectures["source"] == "hydro"].set_index("prefecture")["mwh"]
        self.assertEqual(hydro.to_dict(), {"長野県": 700, "新潟県": 800})
        self.assertEqual(prefectures["published_on"].iloc[0], pd.Timestamp("2026-11-30"))
        self.assertEqual(len(totals), 12)
        # Only two prefectures, so the 47-prefecture check is the one problem.
        problems = checks.check_generation("test", prefectures, totals)
        self.assertEqual(len(problems), 1)
        self.assertIn("47 prefectures", problems[0])

    def test_totals_that_dont_add_up_are_reported(self):
        rows = [list(r) for r in self.ROWS]
        rows[5][-1] = 2900  # Niigata's total no longer matches its sources
        problems = checks.check_generation("test", *self.read(rows))
        self.assertTrue(any("don't add up to the total" in p for p in problems))

    def test_rounding_in_the_national_total_is_allowed(self):
        rows = [list(r) for r in self.ROWS]
        rows[6][1] = 1503  # national hydro 3 MWh more than the prefectures: rounding
        self.assertFalse(any("national total" in p for p in checks.check_generation("test", *self.read(rows))))
        rows[6][1] = 1600  # 100 MWh more: too much
        self.assertTrue(any("national total" in p for p in checks.check_generation("test", *self.read(rows))))

    def test_heisei_sheets_and_columns_without_brackets(self):
        # Like fiscal 2016: the sheet and title count years in the Heisei era, there's no
        # publication date or battery column, and biomass and waste have no brackets.
        rows = [
            ["２－（２）．都道府県別発電実績　（平成２８年４月）"] + [None] * 10 + ["（単位：1,000kWh）"],
            ["都道府県", "水力発電所", "火力発電所", "原子力発電所", "新エネルギー等発電所"] + [None] * 5 + ["その他", "合計"],
            [None] * 4 + ["風力", "太陽光", "地熱", "バイオマス", "廃棄物", "計", None, None],
            [None] + ["電力量"] * 11,
            ["長野県", 700, 0, 0, 1, 2, 0, 0, 0, 3, 0, 703],
            ["合　計", 700, 0, 0, 1, 2, 0, 0, 0, 3, 0, 703],
        ]
        prefectures, _ = self.read(rows, sheet_name="H28.4")
        self.assertEqual(prefectures["month"].unique().tolist(), [pd.Timestamp("2016-04-01")])
        self.assertIn("biomass_in_thermal", set(prefectures["source"]))
        self.assertNotIn("battery", set(prefectures["source"]))
        self.assertTrue(prefectures["published_on"].isna().all())


def write_mlit_zip(folder: str, years: dict[int, str]) -> Path:
    """A bulk download laid out like MLIT's: a zip of yearly zips, each holding one CSV."""
    path = Path(folder) / "qd.zip"
    with zipfile.ZipFile(path, "w") as outer:
        for year, rows in years.items():
            inner = io.BytesIO()
            with zipfile.ZipFile(inner, "w") as z:
                z.writestr(f"{year}.csv", ("日時,データ,属性\r\n" + rows).encode("cp932"))
            outer.writestr(f"304031284403110/qd/{year}.zip", inner.getvalue())
        outer.writestr("凡例.txt", "日流量年表\r\n".encode("cp932"))
    return path


class ReadMlitTests(unittest.TestCase):
    def test_reads_flows_and_drops_impossible_dates(self):
        with tempfile.TemporaryDirectory() as folder:
            station, daily = mlit.read_daily_flow(write_mlit_zip(folder, {
                1996: "1996/02/28,88.67,0\r\n1996/02/29,82.02,0\r\n1996/02/30,104.17,0\r\n1996/03/01,,1\r\n",
                1997: "1997/01/01,-9999,1\r\n1997/01/02,95.5,2\r\n",
            }))
        self.assertEqual(station, "304031284403110")
        self.assertEqual(daily["date"].dt.strftime("%m-%d").tolist(), ["02-28", "02-29", "03-01", "01-01", "01-02"])
        self.assertEqual(daily["flow_m3s"].fillna(-1).tolist(), [88.67, 82.02, -1, -1, 95.5])
        self.assertEqual(daily["status"].tolist(), [0, 0, 1, 1, 2])

    def test_other_unreadable_dates_are_errors(self):
        with tempfile.TemporaryDirectory() as folder:
            path = write_mlit_zip(folder, {1996: "1996/13/01,5.0,0\r\n"})
            with self.assertRaises(ValueError):
                mlit.read_daily_flow(path)

    def test_check_flow(self):
        gauge = SimpleNamespace(gauge_id="304031284403110", raw_file="raw/mlit/test.zip")
        daily = pd.DataFrame({"date": pd.date_range("2001-01-01", "2002-12-31"), "flow_m3s": 10.0, "status": 0})
        self.assertEqual(checks.check_flow(gauge, "304031284403110", daily), [])
        self.assertEqual(checks.check_flow(gauge, "304031284403110", daily[daily["date"].dt.year == 2002]), [])
        daily.loc[5, "status"] = 1  # marked missing, but has a value
        problems = checks.check_flow(gauge, "304031284403110", daily.drop(index=40))
        self.assertEqual(len(problems), 2)
        self.assertIn("2001 doesn't have every day", problems[0])
        self.assertIn("not marked missing", problems[1])


class ManifestTests(unittest.TestCase):
    def test_changed_and_unlisted_files_are_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            (data / "raw").mkdir()
            (data / "raw" / "a.csv").write_bytes(b"1,2,3\r\n")
            digest = hashlib.sha256(b"1,2,3\r\n").hexdigest()
            (data / "manifest.csv").write_text(f"path,bytes,sha256\nraw/a.csv,7,{digest}\n")
            self.assertEqual(checks.check_manifest(data), [])

            (data / "raw" / "a.csv").write_bytes(b"1,2,4\r\n")  # same size, different content
            (data / "raw" / "b.csv").write_bytes(b"")
            problems = checks.check_manifest(data)
        self.assertEqual(len(problems), 2)
        self.assertIn("raw/b.csv: not listed", problems[0])
        self.assertIn("raw/a.csv: size or checksum differs", problems[1])


class SeasonTests(unittest.TestCase):
    def winter(self, missing_days: int) -> pd.DataFrame:
        """One station, July 1990 to June 1991: 1 cm of snowfall every day, with some days missing."""
        dates = pd.date_range("1990-07-01", "1991-06-30")
        daily = pd.DataFrame({"station_no": 1, "date": dates, "element": "snowfall_cm",
                              "value": 1.0, "quality": 8, "homogeneity": 1})
        core = daily.index[daily["date"].dt.month.isin([12, 1, 2, 3])]
        daily.loc[core[:missing_days], ["value", "quality"]] = [np.nan, 1]
        return daily

    def snowfall(self, missing_days: int) -> pd.Series:
        metrics = seasons.season_metrics(self.winter(missing_days))
        return metrics[metrics["metric"] == "snowfall_cm"].iloc[0]

    def test_three_missing_days_is_complete(self):
        row = self.snowfall(3)
        self.assertEqual(row["season"], 1990)   # January to March 1991 belong to the 1990 season
        self.assertEqual(row["value"], 121 - 3)  # December to March 1990-91 has 121 days
        self.assertTrue(row["complete"])

    def test_four_missing_days_is_not_complete(self):
        self.assertFalse(self.snowfall(4)["complete"])

    def test_questionable_values_count_as_missing(self):
        daily = self.winter(0)
        daily.loc[daily["date"] == "1991-01-15", "quality"] = 2
        metrics = seasons.season_metrics(daily)
        self.assertEqual(metrics.loc[metrics["metric"] == "snowfall_cm", "days_missing"].iloc[0], 1)


class SnowCoverEndTests(unittest.TestCase):
    def spring(self) -> pd.DataFrame:
        """One station, January to June 1991: 30 cm on the ground until March 20, then bare ground,
        and from April 10 JMA stops measuring snow for the season (code 0)."""
        dates = pd.date_range("1991-01-01", "1991-06-30")
        daily = pd.DataFrame({"station_no": 1, "date": dates, "element": "snow_depth_cm",
                              "value": np.where(dates <= "1991-03-20", 30.0, 0.0), "quality": 8, "homogeneity": 1})
        daily.loc[daily["date"] >= "1991-04-10", ["value", "quality"]] = [np.nan, 0]
        return daily

    def end(self, daily: pd.DataFrame) -> pd.Series:
        return seasons.snow_cover_end(daily).iloc[0]

    def test_last_day_with_snow(self):
        row = self.end(self.spring())
        # March 20 is day 79; the spring of 1991 belongs to the 1990 season.
        self.assertEqual((row["season"], row["value"], row["days_missing"], row["complete"]), (1990, 79, 0, True))
        self.assertIn("snow_cover_end_day", set(seasons.season_metrics(self.spring())["metric"]))

    def test_a_late_snowfall_counts(self):
        daily = self.spring()
        daily.loc[daily["date"] == "1991-04-05", "value"] = 2.0
        self.assertEqual(self.end(daily)["value"], 95)  # April 5

    def test_missing_days_before_the_bare_ground(self):
        daily = self.spring()
        daily.loc[daily["date"].between("1991-03-21", "1991-03-23"), ["value", "quality"]] = [np.nan, 1]
        row = self.end(daily)
        self.assertEqual((row["value"], row["days_missing"], row["complete"]), (79, 3, True))
        daily.loc[daily["date"] == "1991-03-24", ["value", "quality"]] = [np.nan, 1]  # a fourth day
        self.assertFalse(self.end(daily)["complete"])

    def test_measuring_stopped_while_snow_lay(self):
        daily = self.spring()
        daily.loc[daily["date"] > "1991-03-20", ["value", "quality"]] = [np.nan, 0]
        self.assertFalse(self.end(daily)["complete"])


class TrendTests(unittest.TestCase):
    def test_small_example_by_hand(self):
        # Pairs: 1<3, 1<2, 1<4, 3>2, 3<4, 2<4, so S = 5 - 1 = 4 and Var(S) = 4*3*13/18.
        y = [1, 3, 2, 4]
        s, var_s, p = trends.mann_kendall(y)
        self.assertEqual(s, 4)
        self.assertAlmostEqual(var_s, 26 / 3)
        self.assertAlmostEqual(p, math.erfc(3 / math.sqrt(26 / 3) / math.sqrt(2)))
        # Pairwise slopes: 2, 0.5, 1, -1, 0.5, 2. Their median is 0.75.
        self.assertAlmostEqual(trends.sens_slope([0, 1, 2, 3], y, var_s)[0], 0.75)

    def test_ties_reduce_the_variance(self):
        # Two pairs of ties: Var(S) = (5*4*15 - 2*(2*1*9)) / 18.
        s, var_s, _ = trends.mann_kendall([1, 1, 2, 2, 3])
        self.assertEqual(s, 8)
        self.assertAlmostEqual(var_s, 264 / 18)

    def test_straight_line(self):
        x = np.arange(1990, 2020)
        s, var_s, p = trends.mann_kendall(3 * x + 1)
        self.assertEqual(s, 30 * 29 // 2)
        self.assertLess(p, 1e-6)
        self.assertEqual(trends.sens_slope(x, 3 * x + 1, var_s), (3.0, 3.0, 3.0))

    def test_years_in_any_order(self):
        years = np.arange(2000, 2015)
        values = np.random.default_rng(3).normal(size=15) + 0.2 * np.arange(15)
        shuffled = np.random.default_rng(4).permutation(15)
        self.assertEqual(trends.trend(years, values), trends.trend(years[shuffled], values[shuffled]))

    def test_flat_series_has_no_trend(self):
        s, var_s, p = trends.mann_kendall([5.0] * 12)
        self.assertEqual((s, p), (0, 1.0))

    def metrics(self) -> pd.DataFrame:
        return pd.DataFrame({"station_no": 1, "season": range(1990, 2010), "metric": "snowfall_cm",
                             "value": np.arange(20.0), "complete": True, "homogeneity": 1})

    def test_no_trend_across_a_homogeneity_change(self):
        none = pd.DataFrame({"station_no": [], "first_day": pd.to_datetime([])})
        metrics = self.metrics()
        self.assertEqual(len(trends.trend_table(metrics, 1990, 2009, none)), 1)
        metrics.loc[metrics["season"] >= 2005, "homogeneity"] = 2
        self.assertEqual(len(trends.trend_table(metrics, 1990, 2009, none)), 0)
        self.assertEqual(len(trends.trend_table(metrics, 2005, 2009, none)), 0)  # 5 winters: too few

    def test_no_trend_across_a_listed_change(self):
        listed = pd.DataFrame({"station_no": [1], "first_day": pd.to_datetime(["2008-03-26"])})
        self.assertEqual(len(trends.trend_table(self.metrics(), 1990, 2009, listed)), 0)
        self.assertEqual(len(trends.trend_table(self.metrics(), 1990, 2006, listed)), 1)  # ends before it

    def test_river_trends_use_complete_years(self):
        metrics = pd.DataFrame({"gauge_id": "g", "year": range(2000, 2012), "metric": "half_flow_day",
                                "value": 120.0 - 0.5 * np.arange(12), "complete": True})
        row = trends.river_trend_table(metrics).iloc[0]
        self.assertAlmostEqual(row["slope_per_decade"], -5.0)  # half a day earlier each year
        self.assertEqual((row["first_year"], row["last_year"], row["n_years"]), (2000, 2011, 12))
        metrics.loc[:2, "complete"] = False  # 9 complete years left: too few
        self.assertEqual(len(trends.river_trend_table(metrics)), 0)


class RiverMetricTests(unittest.TestCase):
    def year_of_flow(self) -> pd.DataFrame:
        """One gauge, 2001, with the same flow every day."""
        return pd.DataFrame({"gauge_id": "g", "date": pd.date_range("2001-01-01", "2001-12-31"), "flow_m3s": 10.0})

    def metric(self, daily: pd.DataFrame, name: str) -> pd.Series:
        m = rivers.river_metrics(daily)
        return m[m["metric"] == name].iloc[0]

    def test_steady_flow(self):
        # January to June has 181 days, so half the flow has passed after 90.5 days: on day 91, April 1.
        self.assertEqual(self.metric(self.year_of_flow(), "half_flow_day")["value"], 91)
        self.assertEqual(self.metric(self.year_of_flow(), "spring_flow_m3s")["value"], 10.0)

    def test_a_spring_flood_moves_the_half_flow_day(self):
        daily = self.year_of_flow()
        daily.loc[daily["date"].dt.month == 5, "flow_m3s"] = 100.0  # a big May
        self.assertGreater(self.metric(daily, "half_flow_day")["value"], 121)  # after May 1
        self.assertAlmostEqual(self.metric(daily, "spring_flow_m3s")["value"], (31 * 10 + 30 * 10 + 31 * 100) / 92)

    def test_missing_days(self):
        daily = self.year_of_flow()
        daily.loc[daily["date"].between("2001-04-10", "2001-04-12"), "flow_m3s"] = np.nan  # 3 days: still complete
        row = self.metric(daily, "half_flow_day")
        self.assertEqual((row["value"], row["days_missing"], row["complete"]), (91, 3, True))
        daily.loc[daily["date"] == "2001-04-13", "flow_m3s"] = np.nan  # a fourth day
        self.assertFalse(self.metric(daily, "spring_flow_m3s")["complete"])

    def test_other_choices(self):
        daily = self.year_of_flow()
        daily.loc[daily["date"].dt.month == 6, "flow_m3s"] = 40.0  # a big June
        daily.loc[daily["date"] == "2001-04-10", "flow_m3s"] = np.nan
        m = rivers.river_metrics(daily, spring_months=[4, 5, 6], max_missing=0).set_index("metric")
        # April to June has 91 days; one is missing, so the mean is over 90.
        self.assertAlmostEqual(m.loc["spring_flow_m3s", "value"], (29 * 10 + 31 * 10 + 30 * 40) / 90)
        self.assertFalse(m.loc["spring_flow_m3s", "complete"])  # one missing day is too many now
        later = rivers.river_metrics(daily, half_flow_months=[2, 3, 4, 5, 6]).set_index("metric")
        self.assertEqual(later.loc["half_flow_day", "value"], 151)  # half of February to June is passed on May 31


class CompareTests(unittest.TestCase):
    def metrics(self) -> pd.DataFrame:
        """Two stations' snowfall over four winters. Station 2 gets a tenth of station 1's snow."""
        values = [100.0, 120.0, 80.0, 100.0]
        return pd.DataFrame({
            "station_no": [1] * 4 + [2] * 4, "season": list(range(2000, 2004)) * 2, "metric": "snowfall_cm",
            "value": values + [v / 10 for v in values], "complete": True, "homogeneity": 1,
        })

    def test_snow_index_is_a_percentage_of_each_stations_median(self):
        groups = pd.DataFrame({"group": "basin", "station_no": [1, 2]})
        none = pd.DataFrame({"station_no": []})
        index = compare.snow_index(self.metrics(), groups, "snowfall_cm", none).set_index("season")
        self.assertEqual(index["value"].round(6).tolist(), [100.0, 120.0, 80.0, 100.0])
        self.assertEqual(index["stations"].tolist(), [2, 2, 2, 2])

    def test_snow_index_leaves_out_changed_stations_and_thin_winters(self):
        metrics = self.metrics()
        metrics.loc[metrics["station_no"] == 2, "homogeneity"] = [1, 1, 2, 2]  # station 2 changed
        groups = pd.DataFrame({"group": "basin", "station_no": [1, 2]})
        index = compare.snow_index(metrics, groups, "snowfall_cm", pd.DataFrame({"station_no": []}))
        self.assertEqual(index["stations"].tolist(), [1, 1, 1, 1])  # station 1 alone
        metrics = self.metrics()
        metrics.loc[(metrics["station_no"] == 2) & (metrics["season"] == 2001), "complete"] = False
        groups = pd.DataFrame({"group": "basin", "station_no": [1, 2, 3]})  # station 3 has no data at all
        index = compare.snow_index(metrics, groups, "snowfall_cm", pd.DataFrame({"station_no": []}))
        self.assertEqual(index["season"].tolist(), [2000, 2001, 2002, 2003])  # station 3 isn't counted

    def test_correlation(self):
        x = np.arange(20.0)
        r, p = compare.correlation(x, 2 * x + 1, shuffles=2000)
        self.assertAlmostEqual(r, 1.0)
        self.assertLess(p, 0.001)
        noise = np.random.default_rng(5).normal(size=20)
        _, p = compare.correlation(x, noise, shuffles=2000)
        self.assertGreater(p, 0.05)
        # The same pairs in another order give exactly the same answer.
        self.assertEqual(compare.correlation(x, noise), compare.correlation(x[::-1], noise[::-1]))


class StripesTests(unittest.TestCase):
    stations = pd.DataFrame({"station_no": [1, 2], "name": ["A", "B"]})
    no_changes = pd.DataFrame({"station_no": []})

    def metrics(self) -> pd.DataFrame:
        """Two stations' snowfall over four winters. Station B gets a tenth of station A's snow."""
        values = [100.0, 120.0, 80.0, 100.0]
        return pd.DataFrame({
            "station_no": [1] * 4 + [2] * 4, "season": list(range(2000, 2004)) * 2, "metric": "snowfall_cm",
            "value": values + [v / 10 for v in values], "complete": True, "homogeneity": 1,
        })

    def test_each_station_and_all_together(self):
        table = draw_stripes.stripes_table(self.metrics(), self.stations, self.no_changes, 2000, 2004)
        self.assertEqual(table.index.tolist(), [2000, 2001, 2002, 2003, 2004])
        self.assertEqual(table.loc[2001, ["all", "A", "B"]].tolist(), [120.0, 120.0, 120.0])
        self.assertEqual(table["stations"].tolist(), [2, 2, 2, 2, 0])
        self.assertTrue(table.loc[2004, ["all", "A", "B"]].isna().all())  # no data: an empty stripe

    def test_incomplete_winters_are_left_out(self):
        metrics = self.metrics()
        metrics.loc[(metrics["station_no"] == 2) & (metrics["season"] == 2002), "complete"] = False
        table = draw_stripes.stripes_table(metrics, self.stations, self.no_changes, 2000, 2003)
        self.assertTrue(np.isnan(table.loc[2002, "B"]))
        self.assertEqual(table.loc[2002, "stations"], 1)
        self.assertEqual(table.loc[2002, "all"], 80.0)  # station A alone

    def test_colour_classes(self):
        c = draw_stripes.COLOURS
        self.assertEqual([draw_stripes.colour(v) for v in (49.9, 50, 86.9, 87, 114.9, 115, 199.9, 200)],
                         [c[0], c[1], c[2], c[3], c[3], c[4], c[5], c[6]])


class SnowToPowerTests(unittest.TestCase):
    def test_smoothing_wraps_around_the_year(self):
        values = pd.Series(0.0, index=snow_to_power.DAYS)
        values.iloc[0] = 7.0  # October 1
        smooth = snow_to_power.smooth7(values)
        self.assertEqual(smooth.index.tolist(), list(snow_to_power.DAYS))
        # September 27 doesn't reach October 1; September 28 to October 4 do.
        self.assertEqual(smooth.iloc[[-4, -3, -1, 0, 3, 4]].tolist(), [0.0, 1.0, 1.0, 1.0, 1.0, 0.0])

    def test_station_average(self):
        winter = pd.date_range("2000-12-01", "2001-03-31")
        daily = pd.concat([pd.DataFrame({"station_no": s, "date": winter, "value": v, "quality": 8})
                           for s, v in [(1, 10.0), (2, 10.0), (3, 30.0), (4, 10.0)]], ignore_index=True)
        daily.loc[(daily["station_no"] == 4) & (daily["date"] == "2001-01-15"), "quality"] = 1  # missing
        # Station 5 only has the winter before, so in this one it's missing, not bare.
        before = pd.DataFrame({"station_no": 5, "date": pd.date_range("2000-01-01", "2000-01-31"), "value": 50.0, "quality": 8})
        out = snow_to_power.station_average(pd.concat([daily, before]), 1999, 2000).set_index("date")["value"]
        self.assertEqual((out.index[0], out.index[-1]), (pd.Timestamp("1999-10-01"), pd.Timestamp("2001-09-30")))
        self.assertEqual(out["2000-11-15"], 0.0)  # before the first snow, bare ground at all four
        self.assertEqual(out["2001-01-16"], 15.0)
        self.assertTrue(np.isnan(out["2001-01-15"]))  # only 3 stations that day
        self.assertEqual(out["2001-06-01"], 0.0)  # after the snow has gone
        self.assertTrue(np.isnan(out["2000-01-15"]))  # the winter before: station 5 alone

    def test_typical_flow_stops_at_the_last_whole_water_year(self):
        dates = pd.date_range("1999-10-01", "2002-12-31")
        level = {1999: 10.0, 2000: 20.0, 2001: 60.0, 2002: 1000.0}
        flow = pd.DataFrame({"date": dates, "flow_m3s": [level[y] for y in snow_to_power.water_year(pd.Series(dates))]})
        typical, last = snow_to_power.typical_flow(flow, 1999)
        self.assertEqual(last, 2001)  # 2002 only reaches December
        self.assertEqual(typical.index.tolist(), list(snow_to_power.DAYS))  # February 29 is left out
        self.assertEqual(set(typical), {20.0})  # the middle of 10, 20 and 60, every day

    def test_typical_month(self):
        months = pd.date_range("2016-04-01", "2018-03-01", freq="MS")  # each month twice
        mwh = [1000.0 * m.month + (200 if i >= 12 else 0) for i, m in enumerate(months)]
        out = snow_to_power.typical_month(pd.DataFrame({"month": months, "mwh": mwh}))
        self.assertEqual(out.index.tolist(), [10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8, 9])
        self.assertEqual(out["gwh"].round(6).tolist(), [m + 0.1 for m in out.index])
        self.assertEqual(out["months"].tolist(), [2] * 12)

    def test_the_sweep_slows_down_for_winter_and_spring(self):
        t = snow_to_power.play_time
        self.assertEqual(t(0), 0)
        self.assertAlmostEqual(t(31), 0.8)  # October takes 0.8 seconds
        self.assertAlmostEqual(t(61 + 15.5), 2.6)  # half of December takes 1 second
        self.assertAlmostEqual(t(365), snow_to_power.YEAR)

    def test_the_picture_rests_on_its_last_frame(self):
        days = np.arange(365.0)
        snow = pd.Series(150 * np.exp(-((days - 140) / 40) ** 2), index=snow_to_power.DAYS)
        snow[snow < 0.5] = 0.0
        flow = pd.Series(80 + 250 * np.exp(-((days - 200) / 25) ** 2), index=snow_to_power.DAYS)
        hydro = pd.DataFrame({"gwh": [450.0, 440, 550, 490, 420, 650, 820, 790, 600, 630, 570, 530], "months": 10},
                             index=snow_to_power.MONTHS)
        self.assertEqual(snow_to_power.problems_with_the_words(snow, flow, hydro), [])
        january = hydro.assign(gwh=hydro["gwh"].where(hydro.index != 1, 900.0))
        self.assertEqual(snow_to_power.problems_with_the_words(snow, flow, january),
                         ["April and May are no longer the two biggest months for hydropower"])

        about = {"stations": 6, "river": "Uono", "gauge": "Horinouchi", "winters": (1989, 2025), "flow_years": (1989, 2023),
                 "hydro_months": (pd.Timestamp("2016-04-01"), pd.Timestamp("2026-08-01")), "accessed": pd.Timestamp("2026-12-12")}
        svg = snow_to_power.picture(snow, flow, hydro, snow_to_power.words_for(snow, flow, hydro, about))
        root = ElementTree.fromstring(svg)
        style = root.find("{http://www.w3.org/2000/svg}style").text
        # Animations only for readers who haven't asked for less motion; each one has its keyframes.
        self.assertIn("@media (prefers-reduced-motion:no-preference){", style)
        moving = re.findall(r"\.(\w+)\{animation:(\w+) [\d.]+s linear (\d+)\}", style)
        self.assertGreater(len(moving), 30)
        for _, name, plays in moving:
            self.assertIn(f"@keyframes {name}{{0%{{", style)
            self.assertIn("100%{", style.split(f"@keyframes {name}{{")[1].split("}}")[0] + "}")
            self.assertEqual(int(plays), snow_to_power.PLAYS - 1 if name == "fade" else snow_to_power.PLAYS)
        # Without animation: no sweeping line, only the last caption, and every peak label.
        for e in root.iter():
            classes = (e.get("class") or "").split()
            if {"sweep", "tab"} & set(classes) or any(re.fullmatch(r"caption\d", c) for c in classes):
                self.assertEqual(e.get("opacity"), "0")
            if "final" in classes or any(c.startswith("peak_") for c in classes):
                self.assertIsNone(e.get("opacity"))


if __name__ == "__main__":
    unittest.main()
