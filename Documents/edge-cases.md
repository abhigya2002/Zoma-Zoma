# Edge Cases
## AI-Powered Restaurant Recommendation System (Zomato Use Case)

This document lists detailed edge cases derived from:
- `problemstatement.md`
- `phasewiseplan`

The cases are organized phase-wise and include expected handling so they can be used for implementation, testing, and QA.

---

## Phase 1: Requirements and System Design

### 1.1 Ambiguous Requirement Definitions
- **Case:** "Budget = low/medium/high" is defined, but numeric boundaries are not.
- **Risk:** Inconsistent filtering across environments.
- **Expected Handling:** Define explicit cost ranges (city-aware if needed) and store in configuration.

- **Case:** "Minimum rating" accepted, but rating scale varies (0-5 vs 0-10).
- **Risk:** Incorrect restaurant inclusion/exclusion.
- **Expected Handling:** Standardize rating scale to one canonical range before filtering.

- **Case:** "Personalized" recommendation is expected, but no personalization signal beyond single request input exists.
- **Risk:** Misaligned stakeholder expectations.
- **Expected Handling:** Clarify MVP scope: session-based personalization only; historical behavior optional for v2.

### 1.2 Non-Functional Requirement Gaps
- **Case:** Latency target not defined for LLM path.
- **Risk:** Slow responses and poor UX.
- **Expected Handling:** Define p95 SLA (for example <= 3s deterministic-only path, <= 8s LLM path).

- **Case:** Cost limits for LLM tokens are undefined.
- **Risk:** Uncontrolled API spend.
- **Expected Handling:** Add max tokens/request, monthly budget cap, and fallback behavior.

---

## Phase 2: Data Ingestion and Preparation

### 2.1 Source Availability and Schema Drift
- **Case:** Hugging Face dataset URL is temporarily unavailable.
- **Risk:** Pipeline failure during refresh.
- **Expected Handling:** Retry with backoff, fail gracefully, and use last known good snapshot.

- **Case:** Dataset schema changes (column rename, type change, new null-heavy fields).
- **Risk:** ETL breakage or silent data corruption.
- **Expected Handling:** Enforce schema validation and fail fast with explicit alerts.

### 2.2 Missing or Dirty Data
- **Case:** Restaurant name is null or empty.
- **Risk:** Invalid display and ranking confusion.
- **Expected Handling:** Drop records with critical missing identifiers.

- **Case:** Location values vary ("Bangalore", "Bengaluru", "blr", trailing spaces).
- **Risk:** Poor location match rate.
- **Expected Handling:** Normalize with aliases and case-insensitive canonical mapping.

- **Case:** Cuisine field contains mixed delimiters ("Italian|Chinese", "Italian, Chinese", "Italian / Chinese").
- **Risk:** Filter misses valid restaurants.
- **Expected Handling:** Tokenize with multi-delimiter parser and normalize cuisine vocabulary.

- **Case:** Cost stored as text ("Rs. 1200 for two", "$20", "N/A").
- **Risk:** Budget filter failures.
- **Expected Handling:** Parse to numeric canonical currency unit; mark unparsable values as unknown.

- **Case:** Ratings include text ("NEW", "-", "Not rated").
- **Risk:** Incorrect numerical comparison.
- **Expected Handling:** Convert invalid ratings to null and define filter behavior for null ratings.

### 2.3 Duplicates and Inconsistency
- **Case:** Same restaurant appears multiple times with slight naming variations.
- **Risk:** Duplicate recommendations in top results.
- **Expected Handling:** Deduplicate by fuzzy name + location + cuisine signature.

- **Case:** Conflicting ratings/cost across duplicates.
- **Risk:** Non-deterministic ranking.
- **Expected Handling:** Keep freshest/high-confidence row or aggregate with deterministic rule.

### 2.4 Storage and Pipeline Reliability
- **Case:** Ingestion partially succeeds and writes incomplete dataset.
- **Risk:** Production uses incomplete records.
- **Expected Handling:** Use atomic writes (temp table/file then swap).

- **Case:** Scheduled refresh runs while queries are live.
- **Risk:** Read inconsistency.
- **Expected Handling:** Versioned dataset snapshots and read-on-stable-version policy.

---

## Phase 3: User Input and Deterministic Filtering

### 3.1 Input Validation Edge Cases
- **Case:** Location missing, whitespace-only, or invalid characters.
- **Risk:** Broad/unusable query.
- **Expected Handling:** Reject with actionable error and valid examples.

- **Case:** Budget value outside enum ("very high", "cheap", numeric string).
- **Risk:** Unexpected filter branch.
- **Expected Handling:** Strict enum validation with optional synonym mapping.

- **Case:** Minimum rating out of range (<0 or >5).
- **Risk:** Empty or overly broad results.
- **Expected Handling:** Clamp or reject; prefer explicit validation error.

- **Case:** User submits very long optional preference text.
- **Risk:** Prompt bloat and latency/cost increase.
- **Expected Handling:** Enforce input length limits and summarize/trim.

- **Case:** Unsupported language input (for example Hindi cuisine/locality names).
- **Risk:** Failed matching.
- **Expected Handling:** Add transliteration/alias dictionaries and locale normalization.

### 3.2 Filtering Logic Edge Cases
- **Case:** No restaurants match strict filters.
- **Risk:** Empty final response.
- **Expected Handling:** Progressive relaxation strategy (rating -> cuisine -> budget), with transparency.

- **Case:** Too many restaurants match broad filters.
- **Risk:** Large candidate set overwhelms LLM context.
- **Expected Handling:** Deterministic pre-ranking and cap top-N before LLM.

- **Case:** Conflicting preferences (low budget + premium cuisine + very high minimum rating).
- **Risk:** No realistic outcomes.
- **Expected Handling:** Return best-effort candidates plus conflict explanation.

- **Case:** Optional preferences unsupported in data (for example "pet-friendly").
- **Risk:** False confidence in recommendations.
- **Expected Handling:** Clearly mark unsupported preference and ignore in strict ranking.

- **Case:** City-specific price levels differ significantly.
- **Risk:** Same budget bucket yields poor relevance across cities.
- **Expected Handling:** Use city-normalized budget thresholds.

### 3.3 Candidate Builder Edge Cases
- **Case:** Candidate set < required top K.
- **Risk:** Thin recommendation list.
- **Expected Handling:** Return available candidates with explicit note.

- **Case:** Candidate set has near-identical restaurants.
- **Risk:** Low variety in suggestions.
- **Expected Handling:** Diversity constraints by cuisine/area/price band.

---

## Phase 4: LLM Orchestration and Ranking

### 4.1 Prompt Construction Edge Cases
- **Case:** Candidate payload exceeds token budget.
- **Risk:** Truncation or model failure.
- **Expected Handling:** Compact schema, summarize candidates, and apply hard token caps.

- **Case:** Prompt includes noisy or contradictory fields.
- **Risk:** Hallucinated ranking rationale.
- **Expected Handling:** Include only trusted canonical fields in prompt.

- **Case:** User preference text contains prompt injection patterns.
- **Risk:** Model ignores ranking policy.
- **Expected Handling:** Escape user text, add system constraints, and isolate untrusted inputs.

### 4.2 Model Response Edge Cases
- **Case:** Output is unstructured or missing required fields.
- **Risk:** Parser failure.
- **Expected Handling:** Retry with stricter format instruction; fallback to deterministic ranking.

- **Case:** Model returns restaurants not present in candidate set.
- **Risk:** Hallucinated results.
- **Expected Handling:** Post-validate recommendations against candidate IDs and discard invalid entries.

- **Case:** Same restaurant repeated in ranked output.
- **Risk:** Poor user experience.
- **Expected Handling:** Enforce uniqueness during parse/post-processing.

- **Case:** Explanation contradicts data (for example says low cost when cost is high).
- **Risk:** Trust erosion.
- **Expected Handling:** Data-grounded explanation checks and auto-correction template.

- **Case:** Timeouts or intermittent API failures.
- **Risk:** Request failures.
- **Expected Handling:** Retry with exponential backoff, circuit breaker, deterministic fallback.

### 4.3 Safety and Abuse
- **Case:** User enters abusive/off-topic text.
- **Risk:** Toxic or irrelevant output.
- **Expected Handling:** Content moderation and safe-response template.

- **Case:** Repeated rapid requests trigger provider rate limits.
- **Risk:** Increased failure rate.
- **Expected Handling:** Queueing, rate limiting per user/session, and graceful degradation.

---

## Phase 5: API and Output Presentation

### 5.1 API Contract Edge Cases
- **Case:** Missing mandatory fields in request payload.
- **Risk:** Internal exceptions.
- **Expected Handling:** 4xx validation errors with field-level details.

- **Case:** Version mismatch between client and API schema.
- **Risk:** Parse errors and broken UI.
- **Expected Handling:** API versioning and backward-compatible response strategy.

- **Case:** Duplicate request IDs due to retries.
- **Risk:** Duplicate processing/log noise.
- **Expected Handling:** Idempotency keys for recommendation requests.

### 5.2 Response Content Edge Cases
- **Case:** Top results fewer than expected count.
- **Risk:** UI assumptions break.
- **Expected Handling:** UI handles variable-length lists safely.

- **Case:** Null values in output fields (cost/rating unknown).
- **Risk:** Confusing display.
- **Expected Handling:** Use explicit labels like "Cost unavailable" instead of empty values.

- **Case:** Overly verbose explanations.
- **Risk:** Cluttered interface.
- **Expected Handling:** Enforce explanation length limit and concise style.

- **Case:** Special characters/encoding issues in restaurant names.
- **Risk:** Rendering glitches.
- **Expected Handling:** UTF-8 safe pipeline and output escaping.

---

## Phase 6: Monitoring, Evaluation, and Iteration

### 6.1 Evaluation Edge Cases
- **Case:** Offline test set does not represent real user behavior.
- **Risk:** Inflated performance perception.
- **Expected Handling:** Create scenario-based test matrix with diverse city/cuisine/budget combinations.

- **Case:** High relevance score but low user satisfaction.
- **Risk:** Metric mismatch.
- **Expected Handling:** Track explicit user feedback metrics and session outcomes.

- **Case:** Regression after prompt/model update.
- **Risk:** Quality drop in production.
- **Expected Handling:** A/B testing and rollback-safe deployment strategy.

### 6.2 Observability Edge Cases
- **Case:** Logs miss crucial context (request ID, candidate count, fallback flag).
- **Risk:** Hard-to-debug failures.
- **Expected Handling:** Structured logging with mandatory correlation IDs.

- **Case:** Silent fallback overuse hides model quality issues.
- **Risk:** Degraded recommendation quality unnoticed.
- **Expected Handling:** Monitor fallback rate and alert on threshold breach.

- **Case:** Token usage spikes unexpectedly.
- **Risk:** Budget overrun.
- **Expected Handling:** Track per-request token metrics and enforce hard caps.

---

## Cross-Cutting Edge Cases

### Data + LLM Grounding
- **Case:** Model recommends closed/permanently unavailable restaurants (if stale data).
- **Expected Handling:** Add freshness checks and exclude stale records.

### Fairness and Diversity
- **Case:** Rankings repeatedly favor one locality or chain due to dataset skew.
- **Expected Handling:** Add diversity constraints and monitor distribution bias.

### Security and Privacy
- **Case:** User inputs include personal contact details in optional preferences.
- **Expected Handling:** Redact PII from logs and avoid storing raw sensitive text.

### Performance and Scale
- **Case:** Peak-hour traffic causes queue buildup.
- **Expected Handling:** Cache frequent queries and enforce concurrency limits.

---

## Minimum Edge-Case Test Suite for MVP

1. Invalid location + valid other fields.
2. Unsupported budget value.
3. Minimum rating out of range.
4. No-match strict filter path with graceful relaxation.
5. Very large candidate set trimmed to top-N.
6. LLM timeout leading to deterministic fallback.
7. Malformed LLM JSON/format response handling.
8. Hallucinated restaurant name rejected by validator.
9. Null cost/rating display behavior.
10. Duplicate restaurant suppression in final results.
11. Rate-limit simulation and retry behavior.
12. Prompt injection text in optional preferences.

---

## Implementation Note

For each edge case above, add:
- unit test (logic level)
- integration test (API + LLM orchestration behavior)
- monitoring check (to detect recurrence in production)

This ensures edge-case handling is both implemented and operationally visible.
