from fastapi import FastAPI, HTTPException

from .models import CandidateRequest, CandidateResponse
from .service import generate_candidates

app = FastAPI(title="Phase 3 Filtering Service", version="1.0.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/v1/candidates", response_model=CandidateResponse)
def get_candidates(payload: CandidateRequest) -> CandidateResponse:
    try:
        return generate_candidates(payload)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {exc}") from exc
