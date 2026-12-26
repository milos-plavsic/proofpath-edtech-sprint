# ProofPath audit (completed)

Repository: `milos-plavsic/proofpath-edtech-sprint` (Agora EdTech Sprint prototype).
Audited 2026-12-26 by cloning the repository and running its test suite. The earlier version of this
document was explicitly incomplete ("read the README only, no clone possible"); this replaces it.

## Baseline actually reproduced

| Item | Result |
|---|---|
| Default branch | `main` |
| HEAD at audit time | `7f61c4e61e45971d869b7e372373f2267a1537ce` ("docs: record verified Docker and Chromium CI results") |
| Commit named in README | `027a04e43a8adc5b7b0fdda791984ed7bd6f2985` — **exists**, fetched and checked out for the test run |
| Open pull requests | 1 (per repository metadata) |
| Test functions in `tests/` | **52** (`test_api.py` 7, `test_api_teacher_tutor.py` 14, `test_api_validation.py` 14, `test_config.py` 3, `test_domain.py` 14) |
| `pytest -q --cov=app` at `027a04e` | **52 passed**, **93% total** coverage (`TOTAL 600 stmts, 44 missed`) |
| Toolchain used | Python 3.13.15, fastapi 0.168.5, pydantic 2.14.4, pytest 9.2.0 |

The README's headline claims ("52 pytest tests passed", "93% coverage") are therefore **verified at the
named commit**. The commit SHA in the README is not the current HEAD, but it is a real ancestor and
reproduces the claimed numbers.

## Claims checked against the code

| Claim | Verified? | Where |
|---|---|---|
| Deterministic graph engine (prerequisite closure, evidence, paths) | Yes, by reading | `app/domain.py`: `topological_order`, `validate_curriculum`, `prerequisite_closure`, `evidence_for_concept`, `build_gap_report`, `build_learning_path` |
| Source-ID validation on model output | Yes, by reading | `app/tutor.py`: `_parse_model_payload` rejects output whose `source_ids` are not a subset of the allowed set |
| Abstention | Yes, by reading | `app/tutor.py`: `abstention(...)` returns a grounded refusal |
| No-key fallback | Yes, by reading | `app/tutor.py`: `_configured_llm()` returns `None` unless base URL, model and key are all set; `_deterministic_answer` then assembles a note from curated sources |
| FastAPI + SQLite + vanilla JS frontend | Yes, by file layout | `app/main.py`, `app/repository.py`, `app/static/*` |
| 52 tests / 93% coverage | Yes, reproduced | test run above |

## Not reproduced here

- Docker build / container start / `/api/health`.
- Playwright Chromium end-to-end journey against Docker.
- The hosted GitHub Actions run (run id `51810848939`) referenced by the README.

These are heavier environment steps; I did not re-run them. I am not contradicting the README's claims
about them, only noting they were not independently reproduced in this audit. The Python unit/API
suite and coverage, which are the substantive correctness claims, were reproduced.

## What ConceptForge reuses

ConceptForge is Kotlin, not Python, so it does not copy ProofPath code. It reuses the *ideas* that the
audit confirmed:

- **Source-ID validation.** `OpenAiCompatibleTutor` keeps a model reply only if it ends with
  `SOURCE: <id>` for the supplied source (`core/TutorHttp.kt`; `AiTutorTest`).
- **Abstention.** `Tutor.explain` and `tutorFor` return `TutorReply.Abstain` when no source matches
  (`core/Tutor.kt`; `CoreTest.tutor`).
- **No-key fallback.** The AI adapter is optional; without `CONCEPTFORGE_TUTOR_*` the app uses curated
  notes (`TutorConfig.fromEnv`, `desktop/Main.kt`).
- **Evidence states and transitions.** `Diagnostics` records evidence and status transitions
  (`core/Diagnostic.kt`; `CoreTest.twoQuestionsNeededAndTraced`).

Web-specific parts deliberately not carried over: FastAPI, the SQLite schema, and the JavaScript UI.
ConceptForge targets Kotlin/JVM and PICO instead.

## Conclusion

The audit is complete. ProofPath's Python correctness claims are reproducible at the commit it names.
ConceptForge's grounding guarantees are an independent Kotlin re-implementation, tested against a fake
transport rather than copied.
