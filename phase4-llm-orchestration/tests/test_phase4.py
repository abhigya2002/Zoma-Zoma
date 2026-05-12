import unittest
from unittest.mock import patch

from src.phase4_service.groq_gateway import GroqGatewayError
from src.phase4_service.models import CandidateInput, PreferenceInput, RankRequest
from src.phase4_service.parser import ParseError, parse_ranked_ids
from src.phase4_service.service import rank_with_llm


def _request() -> RankRequest:
    return RankRequest(
        preferences=PreferenceInput(
            location="bengaluru",
            budget="medium",
            cuisine="italian",
            min_rating=4.0,
            additional_preferences="quick service",
        ),
        candidates=[
            CandidateInput(
                candidate_id="c1",
                restaurant_name="Aroma Kitchen",
                location="bengaluru",
                cuisine="italian, continental",
                rating=4.4,
                estimated_cost=900,
                deterministic_score=0.81,
            ),
            CandidateInput(
                candidate_id="c2",
                restaurant_name="Pasta Bay",
                location="bengaluru",
                cuisine="italian",
                rating=4.2,
                estimated_cost=850,
                deterministic_score=0.78,
            ),
        ],
        top_k=2,
    )


class Phase4Tests(unittest.TestCase):
    def test_parser_rejects_invalid_json(self) -> None:
        with self.assertRaises(ParseError):
            parse_ranked_ids("not-json", allowed_ids=["c1", "c2"], top_k=2)

    def test_parser_accepts_valid_ranked_output(self) -> None:
        raw = '{"ranked_recommendations":[{"candidate_id":"c2","explanation":"Closer cuisine match."},{"candidate_id":"c1","explanation":"Higher rating."}]}'
        pairs = parse_ranked_ids(raw_output=raw, allowed_ids=["c1", "c2"], top_k=2)
        self.assertEqual(pairs[0][0], "c2")
        self.assertEqual(len(pairs), 2)

    @patch("src.phase4_service.service.GroqGateway")
    def test_fallback_when_gateway_fails(self, mock_gateway_cls) -> None:
        mock_gateway = mock_gateway_cls.return_value
        mock_gateway.model = "llama-3.1-8b-instant"
        mock_gateway.complete.side_effect = GroqGatewayError("timeout")

        response = rank_with_llm(_request())
        self.assertTrue(response.used_fallback)
        self.assertEqual(response.model, "deterministic-fallback")
        self.assertEqual(len(response.recommendations), 2)


if __name__ == "__main__":
    unittest.main()
