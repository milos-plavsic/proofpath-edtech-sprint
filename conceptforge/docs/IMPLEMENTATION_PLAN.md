# Next steps

Ordered by dependency. Items 1–3 are blocked on external resources; 4–5 are optional polish.

1. **PICO spatial app.** Start from the official Spatial UI sample, add `:core`, build the quiz screen
   in a `DefaultWindowContainer`, draw the charts with a Compose `Canvas`, and map controller/gaze
   input to `InputAction`. See [../pico-app/README.md](../pico-app/README.md) and
   [PICO_SETUP.md](PICO_SETUP.md). Verify on the emulator, then a PICO OS 6 headset.
2. **Live AI tutor.** Provide `CONCEPTFORGE_TUTOR_ENDPOINT`, `CONCEPTFORGE_TUTOR_API_KEY`,
   `CONCEPTFORGE_TUTOR_MODEL`; run a real request; confirm the source-ID check still holds and that
   failures fall back to the offline note. Inject secrets through the build, not source.
3. **CI on GitHub.** Push the repository and confirm `.github/workflows/test.yml` passes and uploads
   the test/coverage artifacts.
4. **Calibration.** Have students attempt the questions, record outcomes, and tune the R0–R8
   thresholds and confidence. Replace "prototype heuristic" with measured behaviour.
5. **Polish.** Android persistence adapter, accessibility labels, localization, and richer chart
   interaction (hover/scrub on the loss curve).

## Already done (for reference)

- Gradle wrapper; `./gradlew build` green; 36 tests; 87% line coverage.
- Progress saving, visualization data + rendering, controller state machine, AI adapter — all tested.
- Runnable desktop reference app with a captured screenshot.
- Completed ProofPath audit and expanded PICO feasibility report.
