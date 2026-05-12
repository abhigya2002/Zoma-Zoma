import unittest

import pandas as pd

from src.phase3_service.filter_engine import run_filter
from src.phase3_service.models import CandidateRequest
from src.phase3_service.validation import validate_and_normalize


def _sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "restaurant_name": "Aroma Kitchen",
                "location": "bengaluru",
                "cuisine": "italian, continental",
                "rating": 4.4,
                "estimated_cost": 900.0,
            },
            {
                "restaurant_name": "Spice Route",
                "location": "bengaluru",
                "cuisine": "north indian, chinese",
                "rating": 4.2,
                "estimated_cost": 700.0,
            },
            {
                "restaurant_name": "Budget Bites",
                "location": "bengaluru",
                "cuisine": "south indian",
                "rating": 4.1,
                "estimated_cost": 300.0,
            },
        ]
    )


class Phase3Tests(unittest.TestCase):
    def test_invalid_budget_rejected_by_model(self) -> None:
        with self.assertRaises(Exception):
            CandidateRequest(
                location="Bengaluru",
                budget="ultra-low",
                cuisine="Italian",
                min_rating=4.0,
            )

    def test_ambiguous_cuisine_match(self) -> None:
        req = CandidateRequest(
            location="Bengaluru",
            budget="medium",
            cuisine="italian, chinese",
            min_rating=4.0,
            top_k=5,
        )
        normalized = validate_and_normalize(req)
        result = run_filter(_sample_frame(), normalized)
        self.assertFalse(result.frame.empty)
        self.assertGreaterEqual(len(result.frame), 2)

    def test_no_match_returns_empty(self) -> None:
        req = CandidateRequest(
            location="Delhi",
            budget="high",
            cuisine="Japanese",
            min_rating=4.8,
            top_k=5,
        )
        normalized = validate_and_normalize(req)
        result = run_filter(_sample_frame(), normalized)
        self.assertTrue(result.frame.empty)
        self.assertTrue(result.used_relaxation)
        self.assertEqual(result.relaxation_step, "no_match")


if __name__ == "__main__":
    unittest.main()
