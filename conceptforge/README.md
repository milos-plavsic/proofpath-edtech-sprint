# ConceptForge

**Problem:** students get linear regression and gradient descent answers wrong for identifiable
reasons. ConceptForge diagnoses five specific misconceptions, shows the evidence, remediates, and
reassesses — with a grounded tutor and live visualizations.

![ConceptForge desktop app](docs/screenshots/app.png)

## Status

| Area | State |
|---|---|
| `core` learning engine | **Built, compiled, 33 tests passing, 87% line coverage** |
| `desktop` reference app (JVM/Swing) | **Built, 3 render tests passing, launched under Xvfb for the screenshot** |
| Gradle wrapper + CI | **Included; CI runs `./gradlew build`** |
| PICO spatial front-end | **Not built** — needs the PICO Spatial SDK, PICO Emulator / OS 6 headset, Android Studio. Plan in [pico-app/README.md](pico-app/README.md) |
| AI tutor | **Implemented and tested** against a fake HTTP transport; live calls need an API key |
| Progress saving | **Implemented and tested** (versioned JSON) |

Everything under `core` and `desktop` was actually compiled and executed in this repository; the
numbers above come from the runs recorded in [evidence/execution_log.md](evidence/execution_log.md).
The one thing that is not built is the PICO headset front-end, and that is an environment blocker,
not an unfinished idea.

## What it does

- Five misconception categories: slope/intercept, residual sign, squaring in MSE, gradient update
  direction, and learning rate. Each has two diagnostic and two reassessment questions.
- Deterministic evidence rules turn answers into a status (`POSSIBLE_GAP`, `EVIDENCE_SUPPORTED`,
  `RECOVERED`, ...) with a transition log.
- Remediation plus a source-grounded tutor. The tutor abstains when no source matches, and an
  optional AI adapter is only trusted when it cites the supplied source ID.
- Regression fitting and 1-D gradient descent, with chart data for a regression scatter/line and a
  loss curve with the descent path.
- Progress saved to versioned JSON and resumed.
- A platform-agnostic `QuizController` state machine (the same one a PICO spatial UI would bind to)
  driven by four abstract input actions.

## Modules

```
core/      pure Kotlin learning engine (no UI), fully tested
  Diagnostic.kt      questions, evidence rules, statuses, snapshot/restore
  GradientDescent.kt 1-D gradient descent + linear regression training
  Tutor.kt           curated sources, abstention, grounded note builder
  TutorHttp.kt       OpenAI-compatible adapter with source-ID validation
  Progress.kt        versioned JSON persistence
  Visualization.kt   chart data (scatter, line, loss curve, path)
  Interaction.kt     QuizController input/state machine
  Demo.kt            console demo
desktop/   runnable Swing reference app (charts, controller-style keys, save/load)
pico-app/  integration plan for the PICO OS 6 spatial front-end (not built here)
docs/      audit, traceability, feasibility, build and test reports
```

## Build, test, run

Requires JDK 17. The Gradle wrapper is included, so no global Gradle is needed.

```bash
./gradlew build                 # compiles both modules, runs all 36 tests, builds jars
./gradlew :core:test            # core tests + coverage report
./gradlew :core:run             # console demo (interactive)
./gradlew :desktop:run          # Swing app (needs a display)
./gradlew :core:jacocoTestReport
```

Coverage report: `core/build/reports/jacoco/test/html/index.html`.

To regenerate the screenshot on a headless machine:

```bash
xvfb-run -a ./gradlew :desktop:screenshot
```

## Optional AI tutor

Off by default. Set `CONCEPTFORGE_TUTOR_ENDPOINT`, `CONCEPTFORGE_TUTOR_API_KEY` and optionally
`CONCEPTFORGE_TUTOR_MODEL` to enable the OpenAI-compatible adapter. Without them the app uses the
curated offline notes. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Documentation

- [Requirements traceability](docs/REQUIREMENTS_TRACEABILITY.md) — requirement by requirement, with evidence
- [Architecture](docs/ARCHITECTURE.md)
- [Build report](docs/BUILD_REPORT.md) and [test report](docs/TEST_REPORT.md)
- [PICO feasibility](docs/FEASIBILITY_REPORT.md) and [PICO setup](docs/PICO_SETUP.md)
- [ProofPath audit](docs/PROOFPATH_CODE_AUDIT.md)
- [Known limitations](docs/KNOWN_LIMITATIONS.md) and [next steps](docs/IMPLEMENTATION_PLAN.md)
