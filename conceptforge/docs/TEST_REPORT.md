# Test report

Executed 2026-12-26 with `./gradlew build --no-daemon`. All tests pass.

## Totals

| Module | Tests | Failures | Skipped |
|---|---|---|---|
| `core` | 33 | 0 | 0 |
| `desktop` | 3 | 0 | 0 |
| **Total** | **36** | **0** | **0** |

The previous ZIP contained 14 `@Test` methods in `CoreTest.kt` (the review note said 11; the file
has 14), none of which had been run. All 14 now compile and pass, and 22 further tests were added.

## Breakdown

### `core` — `CoreTest` (14, pre-existing)

Covers gradient descent outcomes, determinism, input rejection, regression maths, evidence rules,
question-bank integrity, the tutor and abstention, full reassessment for every category, and the
source-citation check for model replies.

### `core` — `ProgressTest` (4)

- `snapshotRoundTripsThroughJson`
- `savedFileCanBeLoadedBack` (writes and re-reads a real file)
- `unsupportedVersionIsRejected`
- `corruptedAnswerIsRejected`

### `core` — `VisualizationTest` (6)

Regression line endpoints, data pairing, loss-curve sampling, descent path vs run, pixel y-flip,
and bounds handling for flat data.

### `core` — `InteractionTest` (4)

- `selectionWrapsAround`
- `wrongAnswersLeadToRemediationThenRecovery` (full flow: diagnose → remediate → reassess → recovered → done)
- `correctAnswersSkipRemediation`
- `progressAdvancesAcrossCategories`

### `core` — `AiTutorTest` (5)

- `acceptsReplyThatCitesSource`
- `rejectsReplyWithWrongCitation`
- `rejectsErrorAndMalformedResponses`
- `sendsModelAndSourceInRequest` (checks URL, `Authorization` header, model and source ID in the body)
- `configRequiresEndpointAndKey`

These use a fake `HttpTransport`, so no network or real credentials are needed.

### `desktop` — `RenderTest` (3)

Renders the scatter chart and the loss chart into offscreen `BufferedImage`s and asserts visible
pixels were drawn, plus an empty-data safety check. This exercises the actual Java2D drawing code
without a display.

## Coverage (`core`, JaCoCo)

| Counter | Covered | Missed | Coverage |
|---|---|---|---|
| Line | 405 | 60 | **87.1%** |
| Instruction | 4954 | 965 | 83.7% |
| Branch | 312 | 172 | 64.5% |

Report: `core/build/reports/jacoco/test/html/index.html`.

## Reproduce

```bash
./gradlew build --no-daemon
./gradlew :core:jacocoTestReport --no-daemon
# raw results
cat core/build/test-results/test/*.xml
```
