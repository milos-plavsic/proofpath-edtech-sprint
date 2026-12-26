# Audit of the original input ZIP (and what this pass fixed)

The original ZIP was audited by reading only; nothing was compiled. It found the following problems.
The right-hand column is the state after this pass.

| Original finding | Now |
|---|---|
| Only 4 questions for 2 of 5 categories | Fixed earlier: 20 questions, 2 diagnostic + 2 reassessment for all 5 (`CoreTest.questionBankIntegrity`) |
| No recovery path from mixed evidence | Fixed: R5/R6/R7/R8 and `study()` (`CoreTest.everyCategoryNeedsTwoAnswersAndCanRecover`) |
| No confidence or remediation | Fixed: `Report.confidence`, `REMEDIATION`, `feedback()` |
| MSE accepted NaN | Fixed: `check()` rejects non-finite values (`CoreTest.rejectsBadNumbers`) |
| No regression training | Fixed: `train()` (`CoreTest.regressionTraining`) |
| Tutor not tied to the learner's answers | Fixed: `tutorFor()` uses the wrong options' `why` (`CoreTest.modelReplyMustCiteSuppliedSource`) |
| No PICO app | **Still open — blocked on SDK/device.** Plan in `pico-app/README.md` |
| No Gradle wrapper | Fixed: wrapper committed; `./gradlew build` green |

## Newly found and fixed in this pass

| Finding | Fix |
|---|---|
| Tests written but never executed | Ran them: 36 pass; coverage 87% line |
| No progress persistence | `Progress.kt` + `ProgressTest` |
| No visualization code | `Visualization.kt` + `VisualizationTest` + Swing renderer + `RenderTest` + screenshot |
| No controller/input model | `Interaction.kt` + `InteractionTest` |
| AI hook had no adapter | `TutorHttp.kt` + `AiTutorTest` |
| ProofPath audit incomplete | Completed from a real clone and test run |
| PICO feasibility incomplete | Expanded from official sources |

## Still open

- PICO spatial app (external: SDK, emulator/headset).
- Live AI call (external: credentials).
- GitHub-hosted CI run (needs a push).
- Psychometric calibration (needs student data).
