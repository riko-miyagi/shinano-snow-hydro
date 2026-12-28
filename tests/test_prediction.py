import unittest

from pipeline import compare


class PredictionTests(unittest.TestCase):
    def test_exact_line_has_full_skill(self):
        self.assertAlmostEqual(compare.leave_one_out([1, 2, 3, 4], [3, 5, 7, 9]), 1.0)

    def test_no_link_has_no_skill(self):
        self.assertLess(compare.leave_one_out([1, 2, 3, 4, 5], [2, 9, 1, 8, 3]), 0)

    def test_drop_one_finds_the_influential_pair(self):
        low, high = compare.drop_one_r([1, 2, 3, 10], [2, 1, 2, 10])
        self.assertLess(low, 0.1)
        self.assertGreater(high, 0.9)


if __name__ == "__main__":
    unittest.main()
