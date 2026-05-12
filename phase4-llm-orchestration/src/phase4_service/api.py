from fastapi import FastAPI, HTTPException

from .models import RankRequest, RankResponse
from .service import rank_with_llm

app = FastAPI(title="Phase 4 LLM Orchestration Service", version="1.0.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/v1/llm/rank", response_model=RankResponse)
def llm_rank(payload: RankRequest) -> RankResponse:
    try:
        return rank_with_llm(payload)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {exc}") from exc
