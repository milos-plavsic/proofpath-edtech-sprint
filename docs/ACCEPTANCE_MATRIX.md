# ProofPath MVP acceptance matrix

**Snapshot:** 25 December 2026.  
Statuses: **PASS** = implemented and exercised by a test or smoke workflow; **PARTIAL** = implemented with explicit limits; **OUT OF MVP / NOT CLAIMED** = intentionally not represented as production-ready.

## Functional requirements

| ID | Requirement | Evidence | Status |
|---|---|---|---|
| FR-01 | Curriculum catalogue, concept mapping and prerequisite graph | Curriculum/domain tests and graph API | PASS |
| FR-02 | Synthetic learner profile | API validation and persistence tests | PASS |
| FR-03 | Diagnostic and follow-up assessments without answer-key leakage | API tests and hosted end-to-end smoke | PASS |
| FR-04 | Deterministic scoring, invalid input checks and atomic submission | Validation and rollback tests | PASS |
| FR-05 | Persist assessment sessions/observations | SQLite persistence tests | PASS |
| FR-06 | Explainable concept evidence and gap reasoning | Evidence boundary tests | PASS |
| FR-07 | Prerequisite-ordered personalised path | Topological ordering and journey tests | PASS |
| FR-08 | Grounded tutor, source IDs and abstention | Supported/unsupported and mocked model tests | PASS with entailment limitation |
| FR-09 | Teacher dashboard and intervention suggestions | API/dashboard tests | PASS |
| FR-10 | Scoped synthetic demo reset | Isolation tests | PASS |
| FR-11 | Teacher path and intervention reviews | Accept/edit/dismiss persistence tests | PASS |

## Non-functional and release gates

| ID | Requirement | Evidence | Status |
|---|---|---|---|
| NFR-01 | Python 3.11+ | Project metadata; hosted Python 3.12.16 and local Python 3.13.5 | PASS for tested versions |
| NFR-02 | Strict request validation | Pydantic models and API tests | PASS |
| NFR-03 | No real student records or secrets in demo data | Synthetic-only schemas and source review | PASS for supplied demo files |
| NFR-04 | Deterministic core tested | 52 hosted pytest tests pass | PASS |
| NFR-05 | Browser interface exercised | Playwright Chromium against Docker; no console/page/HTTP errors | PASS |
| NFR-06 | Reproducible setup and docs | README, dependency manifests and smoke scripts | PASS |
| NFR-07 | Docker build and container health | GitHub-hosted CI exact-main-commit run | PASS |
| NFR-08 | Real Chromium journey against Docker | Playwright + GitHub-hosted CI exact-main-commit run | PASS |

## Safety and product boundaries

- LLM cannot update authoritative assessment/evidence state: **PASS**.
- Missing curriculum evidence results in abstention: **PASS**.
- Optional model citation IDs are restricted to retrieved sources: **PASS**, but semantic entailment is not guaranteed.
- Teacher review is separate from assessment observations: **PASS**.
- Synthetic data clearly labelled: **PASS**.
- Production authentication, tenancy, retention and security assurance: **OUT OF MVP**.
- Educational efficacy and mastery calibration: **NOT CLAIMED**.

## Release conclusion

The implementation is published on `main`. Its exact commit, `027a04e43a8adc5b7b0fdda791984ed7bd6f2985`, passed 52 hosted automated tests, a 93% Python statement-coverage run, live HTTP checks, Docker build/start/health checks and a real Playwright Chromium journey against the running Docker container. This supports hackathon prototype readiness, not production school deployment or validated educational efficacy.
