# Requirements traceability

Audited 2026-12-26 against the code in this repository. Statuses:

- **VERIFIED** — implemented and exercised by a test or a real run in this repository.
- **PARTIAL** — implemented but with a named limit.
- **BLOCKED (external)** — cannot be completed without an external resource (SDK, device, credentials).
- **NOT DONE** — no implementation.

Evidence names the test class/method or the command whose output is in `evidence/execution_log.md`.

## Functional requirements

| # | Requirement | Status | Evidence / remaining |
|---|---|---|---|
| F1 | Five misconception categories | VERIFIED | `Diagnostic.kt`; `CoreTest.questionBankIntegrity`, `CoreTest.everyCategoryNeedsTwoAnswersAndCanRecover` |
| F2 | Diagnostic question engine (2 diagnostic + 2 reassessment per category) | VERIFIED | `CoreTest.twoQuestionsNeededAndTraced`, `CoreTest.everyCategoryNeedsTwoAnswersAndCanRecover` |
| F3 | Evidence rules with statuses and transition log | VERIFIED | `Diagnostic.kt` rules R0–R8; `CoreTest.twoQuestionsNeededAndTraced` |
| F4 | Reassessment after remediation | VERIFIED | `CoreTest.everyCategoryNeedsTwoAnswersAndCanRecover`, `InteractionTest.wrongAnswersLeadToRemediationThenRecovery` |
| F5 | Regression maths (MSE, gradient, training) | VERIFIED | `CoreTest.regressionMaths`, `CoreTest.regressionTraining` |
| F6 | Gradient descent maths and outcome classification | VERIFIED | `CoreTest.converges`, `CoreTest.largeRates`, `CoreTest.wrongDirectionRaisesLoss`, `CoreTest.rejectsBadNumbers` |
| F7 | Regression visualization data | VERIFIED | `Visualization.kt`; `VisualizationTest.regressionLineEndpoints`, `desktop/RenderTest.scatterChartDrawsPixels` |
| F8 | Gradient descent visualization data | VERIFIED | `Visualization.kt`; `VisualizationTest.descentPathMirrorsRun`, `desktop/RenderTest.lossChartDrawsPixels` |
| F9 | Visualizations rendered in a running app | VERIFIED (JVM) | Swing `ChartsPanel`; screenshot `docs/screenshots/app.png` captured under Xvfb |
| F10 | Grounded tutor (curated source notes) | VERIFIED | `Tutor.kt`; `CoreTest.tutor`, `CoreTest.modelReplyMustCiteSuppliedSource` |
| F11 | Source-ID validation | VERIFIED | `TutorHttp.kt`; `AiTutorTest.acceptsReplyThatCitesSource`, `rejectsReplyWithWrongCitation` |
| F12 | Abstention when no source matches | VERIFIED | `CoreTest.tutor` (`history` → `Abstain`), `AiTutorTest.rejectsErrorAndMalformedResponses` |
| F13 | AI model integration (real adapter) | VERIFIED (logic) / BLOCKED (live) | `TutorHttp.kt`; `AiTutorTest` covers request shape, citation check, error handling. Live calls need `CONCEPTFORGE_TUTOR_*` credentials |
| F14 | Progress saving and resume | VERIFIED | `Progress.kt`; `ProgressTest.snapshotRoundTripsThroughJson`, `savedFileCanBeLoadedBack` |
| F15 | Controller / input interaction model | VERIFIED (abstract) | `Interaction.kt` `QuizController` + `InputAction`; `InteractionTest.*` |
| F16 | Keyboard/pointer driving the same controller | VERIFIED (JVM) | `desktop/Main.kt` key bindings; screenshot |
| F17 | PICO spatial UI (3-D) | BLOCKED (external) | Needs PICO Spatial SDK + emulator/headset; plan in `pico-app/README.md` |
| F18 | PICO controller/gaze input | BLOCKED (external) | Same; core `InputAction` mapping documented in `pico-app/README.md` |

## Engineering requirements

| # | Requirement | Status | Evidence / remaining |
|---|---|---|---|
| E1 | Kotlin compiles | VERIFIED | `./gradlew build` → BUILD SUCCESSFUL (JDK 17, Kotlin 2.0.21) |
| E2 | Gradle wrapper included | VERIFIED | `gradlew`, `gradlew.bat`, `gradle/wrapper/*` present |
| E3 | Unit tests written and executed | VERIFIED | 33 core + 3 desktop tests, 0 failures; `docs/TEST_REPORT.md` |
| E4 | Integration tests | VERIFIED | `InteractionTest` full flow, `ProgressTest.savedFileCanBeLoadedBack`, `AiTutorTest` adapter end-to-end |
| E5 | Coverage measured | VERIFIED | JaCoCo: 87.1% line, 83.7% instruction, 64.5% branch on `core` |
| E6 | Application build artifact | VERIFIED | `core` and `desktop` distributions (`.zip`/`.tar`) built |
| E7 | Runnable application | VERIFIED (JVM) | Swing app launched under Xvfb; screenshot captured |
| E8 | CI workflow | PARTIAL | `.github/workflows/test.yml` runs `./gradlew build`; not executed by GitHub from this environment |
| E9 | Documentation with evidence | VERIFIED | build/test/audit/feasibility docs updated from real runs |
| E10 | PICO app build artifact | BLOCKED (external) | Requires SDK/emulator/device |

## What changed in this pass

The previous table listed Kotlin compilation, unit tests, the application build and the
visualizations as `NOT VERIFIED`/`FAIL`, and the ZIP had no wrapper. This pass:

- added the Gradle wrapper and made `./gradlew build` green;
- executed all tests (14 original + 19 new) and recorded real results and coverage;
- implemented progress saving, visualization data + rendering, the controller model, and the AI
  adapter, each with tests;
- built and ran a reference desktop app and captured a screenshot;
- rewrote the ProofPath audit from an actual clone and test run;
- expanded the PICO feasibility report from official sources.

## Genuine remaining gaps

1. **PICO spatial app** — blocked on the PICO Spatial SDK, emulator/headset, and Android Studio.
2. **Live AI tutor** — blocked on API credentials; the adapter and its grounding check are tested.
3. **CI on GitHub** — the workflow is correct but has not been run by GitHub from here.
4. **Psychometric calibration** — the rules are a transparent prototype, not validated measurement.
