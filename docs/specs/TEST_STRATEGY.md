# Test strategy

## Test layers

1. **Domain tests:** graph validity, cycles, missing nodes, stable prerequisite order, answer normalisation and evidence-state thresholds.
2. **API tests:** schema rejection, answer-key secrecy, invalid/duplicate/foreign answer IDs, one-time submission, atomicity, tutor abstention, review persistence and synthetic-only records.
3. **Persistence tests:** SQLite records survive application-instance restart; teacher review history remains separate.
4. **Smoke tests:** FastAPI TestClient and a separate real Uvicorn process exercise the key API journey.
5. **Frontend syntax/build checks:** Node syntax validation, Python compileall and package/wheel checks.
6. **Real browser:** Playwright Chromium executes diagnostic, path review, tutor, follow-up, intervention and reset flows.
7. **Container:** Docker build, container boot, HTTP health and Playwright journey against the running container.

## Required checks

    python -m pytest -q --cov=app --cov-report=term-missing
    python scripts/smoke_test.py
    python scripts/live_smoke_test.py
    node --check app/static/app.js
    python -m compileall -q app data tests scripts
    docker build --pull -t proofpath:local .
    docker run --rm -p 8000:8000 proofpath:local
    python scripts/browser_smoke_test.py --base-url http://127.0.0.1:8000

The GitHub Actions workflow performs the Docker and Chromium checks on a hosted Ubuntu runner. Do not mark these passed until the workflow succeeds for the exact commit.
