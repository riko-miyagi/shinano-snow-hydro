import hashlib
import math
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline import checks, jma, seasons, trends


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


if __name__ == "__main__":
    unittest.main()
