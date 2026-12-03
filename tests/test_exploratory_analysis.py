from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pandas as pd

from src.data_cleaning import clean_restaurant_data
from src.exploratory_analysis import analyze_restaurants
from src.visualization import generate_visualizations


class AnalyzeRestaurantsTests(unittest.TestCase):
    def test_applies_rating_and_group_thresholds_and_reports_sample_counts(self):
        raw_data = pd.DataFrame(
            [
                {
                    "name": "Example {0}".format(index),
                    "rate": "{0:.1f}/5".format(3 + index / 10),
                    "votes": 100 + index,
                    "approx_cost(for two people)": 300 + 50 * index,
                    "location": "Central",
                    "cuisines": "Indian, Cafe",
                    "online_order": "Yes" if index < 6 else "No",
                }
                for index in range(12)
            ]
        )

        cleaned, report = clean_restaurant_data(raw_data)
        analysis = analyze_restaurants(cleaned, report)

        self.assertEqual(len(analysis["top_rated"]), 10)
        self.assertTrue(analysis["top_rated"]["votes"].ge(100).all())
        self.assertEqual(analysis["locations"].iloc[0]["rated_records"], 12)
        self.assertEqual(set(analysis["rated_cuisines"]["cuisine"]), {"indian", "cafe"})
        self.assertEqual(
            set(analysis["comparisons"]["online_order"]["availability"]),
            {"Yes", "No"},
        )
        self.assertEqual(analysis["engagement"]["paired_records"], 12)
        self.assertIsNotNone(analysis["engagement"]["correlation"])
        with TemporaryDirectory() as temporary_directory:
            chart_paths = generate_visualizations(analysis, Path(temporary_directory))
            self.assertTrue(chart_paths)
            self.assertTrue(all(path.is_file() and path.stat().st_size > 0 for path in chart_paths))
            self.assertFalse(any("book_table" in path.name for path in chart_paths))


if __name__ == "__main__":
    unittest.main()
