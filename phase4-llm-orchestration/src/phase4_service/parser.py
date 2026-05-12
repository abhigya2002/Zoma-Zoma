import json
from typing import Dict, List, Tuple


class ParseError(Exception):
    """Raised when model output cannot be parsed or validated."""


def parse_ranked_ids(raw_output: str, allowed_ids: List[str], top_k: int) -> List[Tuple[str, str]]:
    try:
        payload = json.loads(raw_output)
    except json.JSONDecodeError as exc:
        raise ParseError(f"Model output is not valid JSON: {exc}") from exc

    if "ranked_recommendations" not in payload or not isinstance(payload["ranked_recommendations"], list):
        raise ParseError("Missing 'ranked_recommendations' list in model output.")

    allowed_set = set(allowed_ids)
    unique: Dict[str, str] = {}

    for item in payload["ranked_recommendations"]:
        if not isinstance(item, dict):
            continue
        candidate_id = str(item.get("candidate_id", "")).strip()
        explanation = str(item.get("explanation", "")).strip()
        if not candidate_id or candidate_id not in allowed_set:
            continue
        if not explanation:
            explanation = "Recommended based on your preferences and candidate match quality."
        if candidate_id not in unique:
            unique[candidate_id] = explanation[:300]
        if len(unique) >= top_k:
            break

    if not unique:
        raise ParseError("No valid ranked candidates found in model output.")

    return list(unique.items())
