# Hosted Docker and real-browser validation

The workflow `.github/workflows/ci.yml` executes on GitHub-hosted `ubuntu-latest` so Docker Engine and Playwright's managed Chromium browser are available.

It runs:

1. Python 3.12 environment setup and dependency installation.
2. Playwright Chromium and operating-system dependency installation.
3. Full pytest suite with coverage.
4. In-process API, live Uvicorn and static syntax/compile checks.
5. Docker image build.
6. Container startup and health polling.
7. Complete Playwright Chromium journey against the running container.
8. Container logs and browser screenshot artifact on failure.

## Evidence policy

A queued or running Actions workflow is not a pass. The Docker and browser requirements must remain **NOT VERIFIED** until the workflow associated with the exact commit finishes successfully. Record run ID, URL, commit SHA and result in `docs/VERIFICATION.md`.

## Manual commands

    python -m pip install -r requirements-browser.txt
    python -m playwright install --with-deps chromium
    python -m pytest -q --cov=app --cov-report=term-missing
    docker build --pull -t proofpath:local .
    docker run --rm -p 8000:8000 proofpath:local
    python scripts/browser_smoke_test.py --base-url http://127.0.0.1:8000
