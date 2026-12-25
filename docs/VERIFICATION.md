# Verification record

**Snapshot:** 25 December 2026  
**Repository:** [milos-plavsic/proofpath-edtech-sprint](https://github.com/milos-plavsic/proofpath-edtech-sprint)  
**Verified main commit:** `027a04e43a8adc5b7b0fdda791984ed7bd6f2985`  
**Hosted verification run:** [#51810848939 — ProofPath CI](https://github.com/milos-plavsic/proofpath-edtech-sprint/actions/runs/51810848939)  
**Runner:** GitHub-hosted Ubuntu, Python 3.12.16, Playwright-managed Chromium.

## Hosted Docker and browser verification

<badge color="success">PASS — exact main commit</badge>

The workflow for the exact `main` commit completed with conclusion `success`. All release steps below completed successfully.

| Check | Result |
|---|---|
| Install application, test and browser dependencies | **PASS** |
| Install Chromium and OS dependencies | **PASS** |
| Automated pytest regression suite | **PASS — 52 passed** |
| Python statement coverage | **93%** (600 statements; 44 missed) |
| In-process API smoke | **PASS** |
| Live Uvicorn HTTP workflow | **PASS** |
| JavaScript syntax check | **PASS** |
| Python compilation | **PASS** |
| Docker image build | **PASS** |
| Docker container startup | **PASS** |
| Container `/api/health` | **PASS** |
| Playwright Chromium journey against Docker | **PASS** |
| Browser console errors | **0 reported** |
| Browser page errors | **0 reported** |
| Failed HTTP responses | **0 reported** |
| Docker/browser cleanup | **PASS** |

The real browser journey exercised the four-node curriculum graph, diagnostic assessment, evidence/gap display, path review, curriculum-grounded tutor, follow-up assessment, intervention review where available, and demo reset.

The hosted run emitted one Starlette deprecation warning concerning the current TestClient/httpx integration. It did not fail the tests. Dependency maintenance should address this warning in a future cleanup.

## Local verification

| Check | Result |
|---|---|
| Local Python regression suite | **PASS — 51 tests** |
| In-process API smoke | **PASS** |
| Live Uvicorn HTTP workflow | **PASS** |
| JavaScript syntax check | **PASS** |
| Python compilation | **PASS** |
| Wheel build and isolated installation smoke | **PASS**; static assets and curriculum included |
| Local Docker image build/run | Not available in the local environment; superseded by successful hosted Docker run |
| Local Playwright Chromium | Local loopback navigation was blocked by environment policy; superseded by successful hosted Chromium run |

The shared local environment's pip check identified an unrelated global dependency conflict: moviepy 2.2.1 requires pillow<12 while the shared environment has pillow 12.3.0. Neither package is a ProofPath dependency.

## Remaining product limitations

- Optional live LLM integration is covered with mocked HTTP responses only; no external provider call was made in CI.
- Source-ID validation establishes retrieved-source membership, not semantic entailment.
- There is no production authentication, tenant isolation or RBAC. The teacher actor is explicitly a demo identity.
- Only synthetic learner profiles are accepted by the initial API.
- Evidence thresholds are prototype heuristics, not validated psychometrics.
- No educational efficacy, causal grade improvement, customer ROI or production school deployment is claimed.
