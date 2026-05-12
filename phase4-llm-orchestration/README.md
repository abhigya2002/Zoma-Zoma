# Phase 4: LLM Recommendation Orchestration (Groq)

Standalone implementation of Phase 4 from `phasewiseplan`:

- Prompt builder
- Groq LLM gateway
- Structured output parser
- Retry and timeout handling
- Deterministic fallback on LLM failure/malformed output

## Structure

- `requirements.txt`
- `run_api.py`
- `src/phase4_service/`
  - `models.py` - request/response contracts
  - `prompt_builder.py` - prompt template and context building
  - `groq_gateway.py` - Groq API integration
  - `parser.py` - parse/validate model output
  - `fallback.py` - deterministic fallback ranking
  - `service.py` - orchestration and safety controls
  - `api.py` - FastAPI endpoint
- `tests/`
  - `test_phase4.py`

## Setup

1. Install dependencies:
   - `pip install -r requirements.txt`

2. Configure environment:
   - `GROQ_API_KEY=<your_key>`
   - Optional: `GROQ_MODEL=llama-3.1-8b-instant`
   - Optional: `GROQ_TIMEOUT_SECONDS=20`
   - Optional: `GROQ_MAX_RETRIES=2`

3. Run API:
   - `python run_api.py`

## Endpoint

- `POST /api/v1/llm/rank`

Input:
- user preferences
- candidate restaurants (typically from Phase 3)

Output:
- ranked recommendations with explanations
- metadata indicating fallback usage and model
