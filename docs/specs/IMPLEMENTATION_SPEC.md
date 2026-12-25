# ProofPath implementation specification

## Product workflow

diagnostic assessment → concept evidence → prerequisite-gap explanation → personalised learning path → curriculum-grounded tutor → follow-up assessment → teacher evidence dashboard.

The initial curriculum contains four synthetic demonstration concepts: algebraic expressions, linear equations, functions and quadratic functions. The graph is deliberately illustrative, not a certified national syllabus.

## Domain invariants

1. Every concept ID is unique.
2. Every prerequisite points to a known concept.
3. The prerequisite graph is acyclic.
4. Every resource and assessment item references a known concept/resource.
5. Assessment creation never returns answer keys or answer explanations.
6. Assessment submission is one-time, atomic and server-scored.
7. Only submitted answers create evidence observations.
8. No observations means NOT_ASSESSED; low accuracy means NEEDS_SUPPORT; other incomplete evidence remains DEVELOPING.
9. DEMONSTRATED requires two distinct assessment sessions, at least three observations across at least two distinct questions, and accuracy of at least 80%. This is a transparent prototype heuristic, not a validated psychometric measure.
10. Tutor responses cannot mutate authoritative learner evidence.
11. Tutor source references must belong to the retrieved resource set; unsupported requests abstain.
12. Teacher reviews are append-only, separate from assessment evidence, and recorded as demo actions without production identity assurance.

## Application boundaries

- `app/domain.py`: graph validation, prerequisite closure, evidence calculation, gap report and learning-path planning.
- `app/repository.py`: parameterised SQLite persistence and transactional assessment submissions.
- `app/main.py`: FastAPI endpoints and orchestration.
- `app/tutor.py`: curriculum retrieval, optional OpenAI-compatible adapter, citation validation and deterministic fallback.
- `app/schemas.py`: strict request contracts.
- `data/curriculum.json`: illustrative curriculum graph, resources and diagnostic/follow-up question bank.
- `app/static/`: browser UI.
- `tests/`: graph, evidence, API, persistence, review and tutor tests.

## Security and privacy boundaries

- The MVP accepts synthetic profiles only.
- No real learner records or credentials belong in fixtures.
- Secrets are configured only in server environment variables.
- Retrieved curriculum is data, not instructions.
- Tutor output is untrusted and does not update scores.
- Production identity, authorization, tenancy, retention, backups and school privacy compliance are outside scope.

## Operational requirements

Python 3.11+, a writable SQLite path and no model API key are sufficient for the deterministic local experience. The optional LLM adapter requires HTTPS outside loopback and falls back to curated curriculum text if the provider is unavailable or returns invalid source references.
