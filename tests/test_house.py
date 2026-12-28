import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ml"))
sys.path.insert(0, str(ROOT / "backend"))

from preprocessing import load_clean_data, parse_bhk, parse_sqft  # noqa: E402
from routes.api import validate  # noqa: E402


class HouseTests(unittest.TestCase):
    def test_parse_sqft_range_and_units(self):
        self.assertEqual(parse_sqft("2100 - 2850"), 2475)
        self.assertAlmostEqual(parse_sqft("100Sq. Meter"), 1076.39, places=1)

    def test_parse_bhk(self):
        self.assertEqual(parse_bhk("3 BHK"), 3)
        self.assertEqual(parse_bhk("4 Bedroom"), 4)

    def test_dataset_cleans(self):
        df = load_clean_data()
        self.assertGreater(len(df), 8000)
        self.assertFalse(df["price"].isna().any())

    def test_validation(self):
        good = {"location": "Whitefield", "area_type": "Built-up  Area",
                "total_sqft": 1200, "bhk": 2, "bath": 2, "balcony": 1}
        self.assertIsNone(validate(dict(good)))
        bad = dict(good, total_sqft=50)
        self.assertIsNotNone(validate(bad))


if __name__ == "__main__":
    unittest.main()
