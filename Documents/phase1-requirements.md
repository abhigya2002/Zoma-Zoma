# Phase 1 Deliverable: Requirements Specification
## AI-Powered Restaurant Recommendation System (Zomato Use Case)

## 1. Purpose

Define the functional and non-functional requirements for an MVP that recommends restaurants using deterministic filtering plus LLM-based ranking and explanations.

## 2. Scope

### In Scope (MVP)
- Accept user preferences:
  - location
  - budget (`low`, `medium`, `high`)
  - preferred cuisine
  - minimum rating
  - optional free-text preferences
- Load and preprocess restaurant data from the referenced Zomato dataset.
- Deterministically filter candidate restaurants.
- Use LLM to rank candidates and generate explanations.
- Return recommendations in a clear, structured format.

### Out of Scope (MVP)
- User login and long-term personalization based on history.
- Real-time restaurant availability, live table booking, or dynamic menus.
- Multi-lingual generation guarantees (can be added in later phase).

## 3. Stakeholders
- End user: receives restaurant recommendations.
- Product owner: defines quality expectations and scope.
- Engineering team: builds and operates data pipeline + API + LLM orchestration.
- QA team: validates behavior across normal and edge conditions.

## 4. User Journey
1. User submits preferences.
2. System validates inputs.
3. System filters candidate restaurants from cleaned dataset.
4. System sends candidate context to LLM for ranking and explanations.
5. System returns top recommendations with rationale.
6. System logs request metadata and quality signals.

## 5. Functional Requirements

### FR-1 Input Collection
- System must accept:
  - `location` (required)
  - `budget` (`low|medium|high`, required)
  - `cuisine` (required)
  - `min_rating` (required, numeric)
  - `additional_preferences` (optional)

### FR-2 Input Validation
- Reject missing required fields.
- Reject invalid enum values.
- Enforce rating range (0.0-5.0).
- Trim and normalize textual fields.

### FR-3 Data Ingestion
- Load data from configured source.
- Normalize key fields: location, cuisine, cost, rating.
- Remove duplicates and invalid records.

### FR-4 Deterministic Candidate Filtering
- Apply strict filters: location and minimum rating.
- Apply preference filters: budget and cuisine.
- Support graceful handling if strict filters return no result.

### FR-5 LLM Ranking and Explanation
- Build structured prompt from user preferences + candidate list.
- LLM should return ranked restaurants with reasons.
- Output must be parsed into a structured response.

### FR-6 Response Formatting
- Return each recommendation with:
  - restaurant name
  - cuisine
  - rating
  - estimated cost
  - AI explanation

### FR-7 Failure and Fallback
- On LLM timeout/malformed response, return deterministic fallback ranking.
- Expose fallback indicator in internal logs.

### FR-8 Observability
- Log request ID, input summary, candidate count, LLM latency, fallback status, and total response time.

## 6. Non-Functional Requirements

### NFR-1 Performance
- p95 response time target:
  - <= 3s for deterministic path
  - <= 8s for LLM path

### NFR-2 Reliability
- Target successful response rate >= 99% for valid requests.

### NFR-3 Scalability (MVP level)
- Support at least 50 concurrent recommendation requests with graceful degradation.

### NFR-4 Explainability
- Every returned recommendation must include a short, human-readable reason.

### NFR-5 Maintainability
- Configuration-driven thresholds (budget ranges, top-N, timeout, retry count).

### NFR-6 Security and Privacy
- Do not store sensitive free-text inputs in raw form in long-term logs.
- Sanitize user text before prompt creation.

## 7. Assumptions
- Dataset includes sufficient records for major locations and cuisines.
- Cost and rating fields can be normalized to comparable formats.
- LLM provider is available and supports required throughput for MVP.

## 8. Constraints
- Recommendation quality is bounded by dataset quality and freshness.
- Some optional preferences may not be represented in source data.
- LLM output is probabilistic and requires structured validation/parsing.

## 9. Risks and Mitigations
- **Data inconsistency** -> enforce schema checks and data cleaning pipeline.
- **LLM latency/cost spikes** -> token limits, timeouts, and fallback ranking.
- **No-result scenarios** -> progressive filter relaxation with transparent messaging.

## 10. Success Metrics Baseline
- Recommendation relevance score (manual/heuristic): >= 70% acceptable.
- p95 latency:
  - deterministic path <= 3s
  - LLM path <= 8s
- Data coverage:
  - >= 95% records with usable `name`, `location`, `cuisine`, and `rating`.
- Structured response validity: >= 99% successful parse rate.

## 11. Requirement Traceability (MVP)
- FR-1, FR-2 -> input and validation module
- FR-3 -> ingestion pipeline
- FR-4 -> filter engine
- FR-5, FR-7 -> LLM orchestration + fallback
- FR-6 -> response formatter/API
- FR-8 + NFRs -> logging, metrics, and monitoring
