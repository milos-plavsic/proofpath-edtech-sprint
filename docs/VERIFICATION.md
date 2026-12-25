# Verification record

**Snapshot:** 25 December 2026  
**Repository:** [milos-plavsic/proofpath-edtech-sprint](https://github.com/milos-plavsic/proofpath-edtech-sprint)  
**Local environment:** Linux container, Python 3.13.5, Node.js 22.16.0. Docker Engine is unavailable. Local Chromium navigation is blocked by the environment administrator policy.

## Automated checks

| Check | Result |
|---|---|
| Full pytest regression suite | **PASS — 51 tests** |
| In-process API smoke | **PASS** |
| Live Uvicorn HTTP workflow | **PASS** |
| JavaScript syntax check | **PASS** |
| Python compilation | **PASS** |
| Wheel build and isolated installation smoke | **PASS**; static assets and curriculum included |
| Local Docker image build/run | **NOT VERIFIED**; Docker Engine unavailable |
| Local Playwright Chromium | **NOT VERIFIED**; loopback navigation blocked by environment policy |

The shared environment's pip check identifies an unrelated global dependency conflict: moviepy 2.2.1 requires pillow<12 while the shared environment has pillow 12.3.0. Neither package is a ProofPath dependency.

## Hosted CI evidence

| Field | Value |
|---|---|
| Workflow | ProofPath CI |
| Branch | mvp/publish-implementation-and-ci |
| Commit SHA | Pending |
| Workflow run ID / URL | Pending |
| Pytest | Pending hosted run |
| Docker build | Pending hosted run |
| Container health | Pending hosted run |
| Playwright Chromium against Docker | Pending hosted run |

A queued or in-progress run is not a pass. Update this table only from Actions results attached to the exact commit.

## Product limitations

- Optional live LLM integration is covered with mocked HTTP responses only; no external provider call was made during local verification.
- Source-ID validation establishes retrieved-source membership, not semantic entailment.
- There is no production authentication, tenant isolation or RBAC. The teacher actor is explicitly a demo identity.
- Only synthetic learner profiles are accepted by the initial API.
- Evidence thresholds are prototype heuristics, not validated psychometrics.
- No educational efficacy, causal grade improvement, customer ROI or production school deployment is claimed.
