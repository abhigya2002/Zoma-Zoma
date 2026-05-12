# Phase 1 Deliverable: MVP Acceptance Criteria
## AI-Powered Restaurant Recommendation System

This document defines concrete acceptance criteria to close Phase 1 ("Requirement Finalization and System Design") from `phasewiseplan`.

## A. Documentation Acceptance

- A signed-off requirements specification exists at `phase1-requirements.md`.
- API contract draft exists at `phase1-api-contract.json`.
- Scope is clearly split into:
  - in-scope MVP features
  - out-of-scope features
- All critical assumptions and constraints are documented.

## B. Functional Acceptance Baseline

The specification must explicitly define:
- Mandatory input fields and validation behavior.
- Candidate filtering behavior (strict and soft filters).
- LLM ranking + explanation behavior.
- Fallback behavior when LLM fails or times out.
- Required response fields in recommendation output.

## C. Non-Functional Acceptance Baseline

The specification must explicitly include:
- Latency targets (p95 deterministic and LLM paths).
- Reliability target (successful response rate for valid requests).
- Cost and token control intent.
- Logging/observability requirements.
- Security/privacy handling for user free-text input.

## D. Success Metrics Baseline

The following metrics must be defined and measurable:
- Relevance quality baseline.
- p95 latency baseline.
- Data coverage baseline for critical attributes.
- Structured response validity rate.

## E. Sign-off Checklist (Phase 1 Exit)

Phase 1 is considered implemented and complete when all are true:

- [ ] Requirements document is reviewed and approved.
- [ ] API contract draft is reviewed and approved.
- [ ] MVP scope boundaries are approved.
- [ ] Success metrics and thresholds are approved.
- [ ] Key risks + mitigations are approved.
- [ ] Phase 2 implementation can begin with no open requirement blockers.

## F. Open Questions Template (To Resolve Before Phase 2)

- What city-wise budget thresholds map to low/medium/high?
- How should no-result scenarios be communicated in UX?
- What is the initial top-K default and maximum allowed value?
- Which LLM model/version is the baseline for MVP?
- What is the exact retry + timeout policy for LLM calls?
