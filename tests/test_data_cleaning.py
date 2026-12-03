import unittest

import pandas as pd

from src.data_cleaning import clean_restaurant_data, normalize_column_name


class CleanRestaurantDataTests(unittest.TestCase):
    def test_normalizes_source_columns_and_preserves_invalid_ratings_as_missing(self):
        raw_data = pd.DataFrame(
            [
                {
                    "name": "  Cafe One ",
                    "rate": "4.2/5",
                    "votes": "12",
                    "approx_cost(for two people)": "₹ 1,200",
                    "location": " Indiranagar ",
                    "cuisines": "North Indian, Chinese",
                },
                {
                    "name": "Cafe Two",
                    "rate": "NEW",
                    "votes": None,
                    "approx_cost(for two people)": "Rs. 400",
                    "location": "Koramangala",
                    "cuisines": "South Indian",
                },
                {
                    "name": "Cafe Three",
                    "rate": "6/5",
                    "votes": "-2",
                    "approx_cost(for two people)": "500 to 700",
                    "location": "Jayanagar",
                    "cuisines": "Cafe",
                },
            ]
        )

        cleaned, report = clean_restaurant_data(raw_data)

        self.assertIn("cost_for_two", cleaned.columns)
        self.assertEqual(cleaned.loc[0, "name"], "Cafe One")
        self.assertEqual(cleaned.loc[0, "rating"], 4.2)
        self.assertTrue(pd.isna(cleaned.loc[1, "rating"]))
        self.assertTrue(pd.isna(cleaned.loc[2, "rating"]))
        self.assertEqual(report["rating_scale"], 5.0)
        self.assertEqual(report["ratings_outside_scale_set_missing"], 1)
        self.assertEqual(cleaned.loc[0, "cost_for_two"], 1200.0)
        self.assertEqual(cleaned.loc[1, "cost_for_two"], 400.0)
        self.assertTrue(pd.isna(cleaned.loc[2, "cost_for_two"]))
        self.assertTrue(pd.isna(cleaned.loc[2, "votes"]))
        self.assertEqual(cleaned.loc[0, "location"], "indiranagar")

    def test_removes_only_exact_duplicate_rows_and_missing_names(self):
        raw_data = pd.DataFrame(
            [
                {"name": "Cafe", "rate": "4.0/5"},
                {"name": "Cafe", "rate": "4.0/5"},
                {"name": None, "rate": "3.5/5"},
            ]
        )

        cleaned, report = clean_restaurant_data(raw_data)

        self.assertEqual(len(cleaned), 1)
        self.assertEqual(report["duplicate_rows_removed"], 1)
        self.assertEqual(report["missing_name_rows_removed"], 1)

    def test_rejects_column_normalization_collisions(self):
        raw_data = pd.DataFrame([[1, 2]], columns=["rate", "rating"])

        with self.assertRaisesRegex(ValueError, "duplicate columns"):
            clean_restaurant_data(raw_data)

    def test_normalizes_expected_source_column_name(self):
        self.assertEqual(normalize_column_name("approx_cost(for two people)"), "cost_for_two")


if __name__ == "__main__":
    unittest.main()
