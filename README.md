# ProofPath — Evidence-backed adaptive learning

**ProofPath** is an offline-first adaptive-learning prototype for the [Agora EdTech Sprint (HCM)](https://agora-edtech-sprint-hcm.devpost.com/). It connects diagnostic assessment to an explainable prerequisite graph, personalised learning sequence, source-grounded tutoring and teacher review.

**Status:** Functional hackathon MVP. The source, tests and hosted Docker/browser verification workflow are published on this branch. Docker and real-browser results remain pending until GitHub Actions completes successfully for the exact commit.  
**Deadline:** 28 December 2026, 23:00 Serbia time (CET). Re-check the [official rules](https://agora-edtech-sprint-hcm.devpost.com/rules).

## Product journey

diagnostic → concept evidence → prerequisite-gap explanation → learning path → grounded tutor → follow-up assessment → teacher review

The curriculum is deliberately narrow: Algebraic expressions → Linear equations → Functions → Quadratic functions.

## Local development

    python -m venv .venv
    python -m pip install -r requirements-browser.txt
    python -m pytest -q
    python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000. API documentation is at http://127.0.0.1:8000/docs.

Run in-process and live HTTP checks with:

    python scripts/smoke_test.py
    python scripts/live_smoke_test.py

For a real browser, install Playwright Chromium and run:

    python -m playwright install chromium
    python scripts/browser_smoke_test.py --base-url http://127.0.0.1:8000

For Docker:

    docker build --pull -t proofpath:local .
    docker run --rm -p 8000:8000 -e PROOFPATH_DB_PATH=/app/data/proofpath.sqlite3 proofpath:local

## Architecture

- **FastAPI** application and Pydantic request models.
- **SQLite** for synthetic learners, immutable assessment submissions and teacher-review records.
- **Deterministic knowledge graph engine** for prerequisite closure, evidence states and learning paths.
- **Curriculum-grounded tutor** with strict source-ID validation, abstention and a deterministic no-key fallback.
- **Vanilla HTML/CSS/JavaScript** frontend with a graph, student workspace and teacher view.
- **Playwright Chromium + Docker** end-to-end verification in GitHub Actions.

## Verification

See [docs/VERIFICATION.md](docs/VERIFICATION.md), [docs/ACCEPTANCE_MATRIX.md](docs/ACCEPTANCE_MATRIX.md) and [docs/CI_VALIDATION.md](docs/CI_VALIDATION.md).

## Evidence boundaries

- Learner profiles and curriculum examples are synthetic/illustrative, not a certified national curriculum.
- Mastery thresholds are transparent prototype heuristics, not validated psychometrics.
- Tutor source membership does not prove that every generated sentence is entailed by a cited source.
- Teacher review uses an unauthenticated demo actor. Production authentication, tenant isolation, retention and security controls are not implemented.
- No educational efficacy, causal grade improvement, customer ROI or production school readiness is claimed.

The competition research, business model, portfolio reuse analysis and pitch strategy remain in the other documentation files. The live Devpost website and organiser instructions prevail over this research snapshot.
