from typing import Dict, List

from .fallback import fallback_rank
from .groq_gateway import GroqGateway, GroqGatewayError
from .models import CandidateInput, RankRequest, RankResponse, RankedRecommendation
from .parser import ParseError, parse_ranked_ids
from .prompt_builder import build_messages


def _candidate_lookup(candidates: List[CandidateInput]) -> Dict[str, CandidateInput]:
    return {candidate.candidate_id: candidate for candidate in candidates}


def _build_response_from_ranked_pairs(
    ranked_pairs: List[tuple[str, str]],
    lookup: Dict[str, CandidateInput],
    model: str,
    used_fallback: bool,
    fallback_reason: str | None,
) -> RankResponse:
    recommendations: List[RankedRecommendation] = []
    for idx, (candidate_id, explanation) in enumerate(ranked_pairs, start=1):
        c = lookup[candidate_id]
        recommendations.append(
            RankedRecommendation(
                rank=idx,
                candidate_id=c.candidate_id,
                restaurant_name=c.restaurant_name,
                rating=c.rating,
                estimated_cost=c.estimated_cost,
                explanation=explanation,
            )
        )

    return RankResponse(
        model=model,
        used_fallback=used_fallback,
        fallback_reason=fallback_reason,
        recommendations=recommendations,
    )


def rank_with_llm(request: RankRequest) -> RankResponse:
    # Defensive cap even if API validation already enforces it.
    top_k = min(request.top_k, len(request.candidates))
    candidates = request.candidates[:30]
    lookup = _candidate_lookup(candidates)

    try:
        gateway = GroqGateway()
        messages = build_messages(request.preferences, candidates, top_k=top_k)
        raw_output = gateway.complete(messages)
        ranked_pairs = parse_ranked_ids(
            raw_output=raw_output,
            allowed_ids=[candidate.candidate_id for candidate in candidates],
            top_k=top_k,
        )
        return _build_response_from_ranked_pairs(
            ranked_pairs=ranked_pairs,
            lookup=lookup,
            model=gateway.model,
            used_fallback=False,
            fallback_reason=None,
        )
    except (GroqGatewayError, ParseError) as exc:
        fallback_candidates = fallback_rank(candidates=candidates, top_k=top_k)
        fallback_pairs = [
            (
                c.candidate_id,
                "Recommended using deterministic fallback due to temporary LLM unavailability.",
            )
            for c in fallback_candidates
        ]
        return _build_response_from_ranked_pairs(
            ranked_pairs=fallback_pairs,
            lookup=lookup,
            model="deterministic-fallback",
            used_fallback=True,
            fallback_reason=str(exc),
        )
