# Phase 3: User Preference and Filtering Service

Standalone implementation of Phase 3 from `phasewiseplan`:

- API-first input interface
- Input validation
- Deterministic filtering
- Candidate builder for top-N results
- Unit tests for key edge cases

## Project Structure

- `requirements.txt`
- `run_api.py`
- `src/phase3_service/`
  - `models.py` - request/response models
  - `validation.py` - strict input checks
  - `repository.py` - loads cleaned restaurant data
  - `filter_engine.py` - deterministic filtering and relaxation
  - `candidate_builder.py` - deterministic top-N ranking
  - `service.py` - orchestration logic
  - `api.py` - FastAPI endpoint
- `tests/`
  - `test_phase3.py`

## Quick Start

1. Install dependencies:
   - `pip install -r requirements.txt`

2. Start API:
   - `python run_api.py`

3. Endpoint:
   - `POST /api/v1/candidates`

## Default Data Source

By default, service reads:

`D:\NewProject\phase2-data-foundation\artifacts\processed\restaurants_cleaned.csv`

You can override with env var:

- `PHASE3_DATA_PATH`
