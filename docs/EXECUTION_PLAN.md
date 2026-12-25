# Execution plan: 25–28 December 2026

**Hard deadline:** Monday, 28 December 2026, 23:00 Serbia time (CET), corresponding to 22:00 UTC / 17:00 Eastern Standard Time. Aim to submit several hours early.

## Phase 0 — resolve blockers (25 December)

- [ ] Contact VisionTech about remote participation/in-person attendance.
- [ ] Ask for the authoritative judging rubric because formal rules and structured judging configuration conflict.
- [ ] Ask whether prior open-source foundations are permitted and what disclosure they expect.
- [ ] Confirm how the pitch deck should be attached if there is no custom field.
- [ ] Confirm demo video platform/visibility constraints.

## Phase 1 — define the thin slice (25 December)

- [x] Create public project repository and publish the initial strategy/research baseline. Record the baseline commit SHA from GitHub.
- [ ] Select one curriculum unit and define concept IDs.
- [ ] Curate a small, appropriately licensed question/resource set.
- [ ] Define assessment attempt and evidence-state data model.
- [ ] Define synthetic learner scenario and expected diagnostic outcome.
- [ ] Build graph validation and deterministic gap/path logic.

## Phase 2 — complete the product journey (26 December)

- [ ] Implement FastAPI endpoints for curriculum, assessment, graph, path and learner progress.
- [ ] Implement React student flow.
- [ ] Implement prerequisite graph visualisation.
- [ ] Implement deterministic path planning.
- [ ] Implement curriculum retrieval and grounded tutor with fallback.
- [ ] Implement evidence-only progress updates.
- [ ] Implement teacher dashboard.
- [ ] Run integration tests through the complete journey.

## Phase 3 — differentiate and harden (27 December)

- [ ] Add source provenance and citation validation.
- [ ] Add abstention and insufficient-evidence states.
- [ ] Add teacher review for proposed intervention.
- [ ] Add graph/path/evidence regression tests.
- [ ] Add adversarial tests for prompt injection in retrieved content and invalid answer payloads.
- [ ] Test clean install and deployment.
- [ ] Freeze scope; fix defects rather than adding broad features.
- [ ] Prepare README, attribution, architecture diagram and pitch deck.
- [ ] Rehearse and record demo video.

## Phase 4 — submit (28 December)

- [ ] Re-check official event page and announcements.
- [ ] Verify public repository access and setup instructions.
- [ ] Verify demo deployment and video URL.
- [ ] Verify pitch deck is included as required by formal rules.
- [ ] Check that third-party tools, resources, datasets and libraries are acknowledged.
- [ ] Complete Devpost project description and required fields.
- [ ] Submit before the deadline.
- [ ] Re-open the project page and confirm it shows Submitted, not Draft.
- [ ] Save the final submission URL and commit SHA in this repository.

## Suggested engineering priorities

These are project priorities, not official judging weights:

- 35% complete working learner journey;
- 25% prerequisite graph, diagnosis and adaptive path;
- 15% teacher-facing evidence and analytics;
- 10% business validation and model;
- 15% demo, pitch and submission quality.

## Scope control

Do not add payments, full LMS features, multi-country curriculum import, production SSO, mobile apps, complex multi-agent collaboration or a predictive student-risk model unless the core journey is already complete and tested.
