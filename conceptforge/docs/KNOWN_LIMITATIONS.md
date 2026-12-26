# Known limitations

Honest boundaries as of 2026-12-26.

## Not built here

- **PICO spatial app.** Blocked on the PICO Spatial SDK, PICO Emulator or OS 6 headset, and Android
  Studio. The plan and integration contract are in `pico-app/README.md`.
- **Live AI tutor.** The adapter and its source-citation check are tested against a fake HTTP
  transport, but no real model endpoint was called (no API key in this environment).
- **GitHub-hosted CI.** The workflow runs `./gradlew build` and is correct, but it was not executed by
  GitHub from here; the same command was run locally.

## Prototype choices, not validated measurement

- The five categories, the 20 questions, and rules R0–R8 are a transparent prototype. Confidence is a
  simple share of answers, not a calibrated psychometric estimate.
- One reassessment round per category, with two questions each. No spaced repetition, no adaptive
  difficulty.
- The desktop app is a 2-D reference client. It exercises the same `QuizController` and charts a PICO
  app would, but it is not the spatial UI.

## Grounding boundary

- The AI adapter checks that a reply **cites the supplied source ID**. That proves the model named the
  right source; it does **not** prove every sentence is entailed by it. This is the same limitation
  ProofPath documents.
- Curated source notes were checked against Google Machine Learning Crash Course pages on 2026-12-26,
  but the pages were read as text, not archived.

## Engineering

- Line coverage on `core` is 87.1% (branch 64.5%). The uncovered paths are mostly error branches and
  the interactive console demo.
- Persistence on Android needs a small adapter (`ProgressStore` uses `java.nio.file` on the JVM). The
  JSON schema is versioned so this is a drop-in change.
- No accessibility, localization, or telemetry.
- The `desktop` module has no UI tests beyond offscreen chart rendering; it is a reference client, not
  the graded deliverable.
