import json
from typing import Dict, List

from .models import CandidateInput, PreferenceInput


def _candidate_to_dict(candidate: CandidateInput) -> Dict:
    return {
        "candidate_id": candidate.candidate_id,
        "restaurant_name": candidate.restaurant_name,
        "location": candidate.location,
        "cuisine": candidate.cuisine,
        "rating": candidate.rating,
        "estimated_cost": candidate.estimated_cost,
        "deterministic_score": candidate.deterministic_score,
    }


def build_messages(preferences: PreferenceInput, candidates: List[CandidateInput], top_k: int) -> List[Dict[str, str]]:
    system_prompt = (
        "You are a restaurant recommendation ranker. "
        "Only rank from provided candidates. "
        "Never invent restaurants. "
        "Return strictly valid JSON with this schema: "
        '{"ranked_recommendations":[{"candidate_id":"...","explanation":"..."}]}. '
        "Keep explanations concise and data-grounded."
    )

    user_payload = {
        "task": "Rank candidate restaurants for user preferences",
        "top_k": top_k,
        "preferences": {
            "location": preferences.location,
            "budget": preferences.budget,
            "cuisine": preferences.cuisine,
            "min_rating": preferences.min_rating,
            "additional_preferences": preferences.additional_preferences,
        },
        "candidates": [_candidate_to_dict(c) for c in candidates],
        "ranking_rules": [
            "Prefer better preference match on location, cuisine, budget, and minimum rating.",
            "Prefer higher rating when matches are similar.",
            "Do not include candidates not present in input.",
            "Return at most top_k candidates.",
        ],
    }

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": json.dumps(user_payload, ensure_ascii=True)},
    ]
