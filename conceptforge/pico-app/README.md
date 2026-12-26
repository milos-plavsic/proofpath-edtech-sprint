# ConceptForge PICO spatial app (integration plan)

Status: **not built in this environment.** This folder is the integration plan for the PICO OS 6
spatial front-end. The reasoning is in [../docs/FEASIBILITY_REPORT.md](../docs/FEASIBILITY_REPORT.md).
All learning logic already exists, compiles and is tested in `:core`; only the PICO-specific rendering
and packaging are missing, and those need the PICO Spatial SDK, the PICO Emulator or a PICO OS 6
headset, and Android Studio. None of those are available in this container.

I am deliberately not shipping generated PICO source that has never been compiled. That would repeat
the "it was generated, so it must be done" mistake. Instead this file is a concrete build plan.

## What already exists and is reused

`:core` (JVM, 33 tests, 87% line coverage) exposes everything the spatial UI needs:

| Need | Core API |
|---|---|
| Ask questions, record evidence, reassess | `QuizController`, `Diagnostics`, `InputAction`, `QuizView`, `Phase` |
| Read the current question, options and selection | `QuizView.question`, `selectedIndex` |
| Show feedback, remediation and grounded tutor text | `QuizView.message`, `remediation`, `tutor` |
| Draw the regression line and gradient-descent path | `Visualizations`, `train`, `gradientDescent` |
| Save and resume a session | `ProgressStore`, `Diagnostics.snapshot()` / `restore()` |
| Optional AI tutor | `OpenAiCompatibleTutor`, `TutorConfig.fromEnv()` |

The `:desktop` module is the runnable reference client for the same core; see
`docs/screenshots/app.png`.

## PICO target (verified from official sources)

- PICO Spatial SDK targets **PICO OS 6** and builds **Android/Kotlin** projects in Android Studio.
- The **Spatial UI** sample is **Jetpack Compose** based and provides `DefaultWindowContainer`,
  `SpatialAppScope`, `launch(::mainApp)`, `TabBar` with `followViewpoints` (gaze-following),
  `Button`, `Slider`, `SegmentControl`, `TextField`, `Coachmark`, `Snackbar`, progress indicators and
  `Vibrant` glass materials.
- Samples run on the **PICO Emulator** or a **PICO OS 6 device**. Spatial Mesh and Spatial ML require
  a physical device; a 2-D/Compose UI app does not.
- Setup guide: https://developer.picoxr.com/document/spatial-sdk/set-up-development-environment/
- Samples: https://github.com/Pico-Developer/PICO-Spatial-SDK-Samples
- Spatial UI sample: https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialUI

## Build steps (when the SDK is available)

1. Install Android Studio and the PICO Spatial Plugin; create a **PICO Emulator** (Device Manager).
2. Start from the official **Spatial UI** sample (clone it) so the manifest, Gradle plugin and
   `settings.gradle.kts` SDK configuration are known-good.
3. Add `:core` to the sample. Because `:core` is a plain Kotlin/JVM library, either:
   - publish it to `mavenLocal()` and depend on it, or
   - copy `core/src/main/kotlin` into a Kotlin Android module (the code has no JVM-desktop imports
     except `Progress.kt`'s `java.nio.file`, which the Android app replaces with a `Context`-based
     store — see "Persistence" below).
4. Replace the sample's home screen with the quiz flow below.
5. Run on the emulator, then on a PICO OS 6 headset.

## Screen mapping

| ConceptForge screen | PICO Spatial UI building block |
|---|---|
| App shell | `launch(::mainApp)`, `SpatialAppScope`, `DefaultWindowContainer` |
| Quiz panel | Compose `Column` inside a planar window with `TitleBar` |
| Options | `Button` / `SegmentControl`; selected option highlighted |
| Feedback + remediation | `Snackbar` or an inline card; `Coachmark` for first-run guidance |
| Grounded tutor | A subwindow (`SpatialPopup` or subwindow) with the note + source URL |
| Visualizations | Compose `Canvas` drawing `Visualizations` output (see below) |
| Navigation / progress | `TabBar` with `followViewpoints`, plus a linear progress indicator |

## Input mapping (controller / gaze / hand)

The spatial UI translates device input into the four core `InputAction`s and calls
`QuizController.handle(action)` or `QuizController.select(index)`:

| Input | `InputAction` |
|---|---|
| Stick / d-pad up, gaze up | `MOVE_UP` |
| Stick / d-pad down, gaze down | `MOVE_DOWN` |
| Trigger / pinch / click on "Confirm" | `CONFIRM` |
| Trigger / click on "Continue" / "Study" | `NEXT` |

Gaze-following navigation uses the SDK's `followViewpoints`. Exact controller button codes must be
read from the SDK's input API on the first build; that is one of the unverified items in the
feasibility report.

## Rendering the visualizations in Compose

```kotlin
@Composable
fun LossChart(run: Run, curve: List<LossSample>, modifier: Modifier = Modifier) {
    val bounds = remember(run, curve) {
        Visualizations.boundsOf(
            curve.map { Point(it.theta, it.loss) },
            Visualizations.descentPath(run).map { Point(it.theta, it.loss) },
        )
    }
    Canvas(modifier) {
        fun map(p: Point) = Visualizations.toPixel(p, bounds, size.width.toInt(), size.height.toInt())
        val curvePx = curve.map { map(Point(it.theta, it.loss)) }
        for (i in 1 until curvePx.size) {
            drawLine(Color.Gray, Offset(curvePx[i - 1].x.toFloat(), curvePx[i - 1].y.toFloat()),
                Offset(curvePx[i].x.toFloat(), curvePx[i].y.toFloat()))
        }
        // draw the descent path and current point the same way
    }
}
```

## Persistence

`ProgressStore` uses `java.nio.file`, which is fine on the JVM/desktop. On Android, write
`ProgressStore.encode(diagnostics.snapshot())` to `context.filesDir/progress.json` and read it back
with `Diagnostics.restore(ProgressStore.decode(text))`. The JSON schema is versioned
(`ProgressState.CURRENT_VERSION`), so migrations are explicit.

## AI tutor credentials

The AI tutor is optional and off by default. Set:

- `CONCEPTFORGE_TUTOR_ENDPOINT` (OpenAI-compatible `/chat/completions` URL)
- `CONCEPTFORGE_TUTOR_API_KEY`
- `CONCEPTFORGE_TUTOR_MODEL` (optional, default `gpt-4o-mini`)

On device, inject these from the build/secret store, never hard-code them. A reply is used only if it
cites the supplied source ID; otherwise the offline note is shown.

## Acceptance checklist for the PICO build

- [ ] Project builds in Android Studio with the PICO Spatial Plugin.
- [ ] App launches in the PICO Emulator inside a `DefaultWindowContainer`.
- [ ] All five categories can be answered; remediation appears after a gap; reassessment runs.
- [ ] Regression and loss visualizations render in a Compose `Canvas`.
- [ ] Controller/gaze input drives `MOVE_UP/MOVE_DOWN/CONFIRM/NEXT`.
- [ ] Progress survives app restart.
- [ ] Optional AI tutor returns a grounded note or abstains.
- [ ] Runs on a PICO OS 6 headset, not only the emulator.
