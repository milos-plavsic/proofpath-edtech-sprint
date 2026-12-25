# ProofPath — Evidence-backed adaptive learning

**ProofPath** is an offline-first adaptive-learning prototype for the [Agora EdTech Sprint (HCM)](https://agora-edtech-sprint-hcm.devpost.com/). It connects diagnostic assessment to an explainable prerequisite graph, personalised learning sequence, source-grounded tutoring and teacher review.

<badge>Implementation published on main</badge> <badge color="success">Hosted Docker + Chromium CI passed</badge>

**Verified commit:** `027a04e43a8adc5b7b0fdda791984ed7bd6f2985`  
**Hosted verification:** [GitHub Actions run #51810848939](https://github.com/milos-plavsic/proofpath-edtech-sprint/actions/runs/51810848939)  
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

## Guided demo

Open the app and choose **Play Alex's story** for a repeatable walkthrough that runs through the real assessment, tutor and educator-review APIs. Alex and the response pattern are fictional and scripted. The dashboard values demonstrate application behaviour only; they are not evidence of student learning gains. See [the synthetic journey](docs/SYNTHETIC_STUDENT_JOURNEY.md), [the presenter script](docs/PITCH_NARRATIVE.md) and [the demo plan](docs/DEMO_AND_PITCH.md).

## Verification

The published `main` commit above has a successful GitHub-hosted workflow on Ubuntu / Python 3.12:

- **52 pytest tests passed**.
- **93% Python statement coverage**.
- In-process API and live Uvicorn HTTP smoke checks passed.
- JavaScript syntax and Python compilation checks passed.
- Docker image built successfully; container started and passed `/api/health`.
- Playwright Chromium completed the learner workflow against the running Docker container.
- No browser console errors, page errors or failed HTTP responses were reported.
- Browser and container cleanup completed successfully.

See [docs/VERIFICATION.md](docs/VERIFICATION.md), [docs/ACCEPTANCE_MATRIX.md](docs/ACCEPTANCE_MATRIX.md) and [docs/CI_VALIDATION.md](docs/CI_VALIDATION.md).

## Evidence boundaries

- Learner profiles and curriculum examples are synthetic/illustrative, not a certified national curriculum.
- Mastery thresholds are transparent prototype heuristics, not validated psychometrics.
- Tutor source membership does not prove that every generated sentence is entailed by a cited source.
- Teacher review uses an unauthenticated demo actor. Production authentication, tenant isolation, retention and security controls are not implemented.
- No educational efficacy, causal grade improvement, customer ROI or production school readiness is claimed.

The competition research, business model, portfolio reuse analysis and pitch strategy remain in the other documentation files. The live Devpost website and organiser instructions prevail over this research snapshot.
