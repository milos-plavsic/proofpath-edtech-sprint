# PICO setup (step by step)

This is the exact sequence to build the spatial front-end once the SDK is available. The integration
contract is in [../pico-app/README.md](../pico-app/README.md). None of these steps can run in the
current container (no Android Studio, no PICO SDK, no emulator/headset).

## 1. Install the toolchain

1. Install **Android Studio** (latest stable).
2. Install the **PICO Spatial Plugin** (Android Studio → Settings → Plugins).
3. Follow the official setup guide:
   https://developer.picoxr.com/document/spatial-sdk/set-up-development-environment/

## 2. Create a PICO Emulator

1. Android Studio → **Tools → Device Manager**.
2. **Add a new device → Create a PICO Emulator**.
3. Start the emulator.

A physical **PICO OS 6** device (e.g. PICO Space Pro) with USB debugging enabled can be used instead.
Spatial Mesh and Spatial ML require a physical device; the ConceptForge UI does not.

## 3. Get a known-good starting point

```bash
git clone https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialUI
```

Open it in Android Studio and run it on the emulator once, to confirm the SDK, plugin and emulator all
work before changing anything.

## 4. Add the ConceptForge core

Option A — publish to Maven local:

```bash
# in this repository
./gradlew :core:publishToMavenLocal   # add the maven-publish plugin first
```

Option B — copy sources. `core/src/main/kotlin` has no desktop-only imports except `Progress.kt`
(`java.nio.file`). On Android, replace the file I/O with `Context`:

```kotlin
val file = File(context.filesDir, "progress.json")
file.writeText(ProgressStore.encode(diagnostics.snapshot()))
val restored = Diagnostics.restore(ProgressStore.decode(file.readText()))
```

Everything else (`Diagnostic`, `GradientDescent`, `Tutor`, `TutorHttp`, `Visualization`,
`Interaction`) is plain Kotlin/JVM and works on Android.

## 5. Build the quiz screen

- Put the flow in a planar `DefaultWindowContainer` with a `TitleBar`.
- Render `QuizView` from `QuizController`: prompt, options as `Button`/`SegmentControl`, message and
  tutor text, progress indicator.
- Translate controller/gaze input to `InputAction` and call `QuizController.handle(...)`; call
  `QuizController.select(index)` for direct taps.
- Draw the charts with a Compose `Canvas` using `Visualizations` (snippet in `pico-app/README.md`).

## 6. Persist and configure

- Save/load with `ProgressStore` against `context.filesDir`.
- Enable the AI tutor only if `CONCEPTFORGE_TUTOR_ENDPOINT` and `CONCEPTFORGE_TUTOR_API_KEY` are
  injected; otherwise the offline notes are used.

## 7. Verify

Run the acceptance checklist in [../pico-app/README.md](../pico-app/README.md): launch on the
emulator, complete all five categories, confirm remediation and reassessment, see both charts,
confirm controller/gaze input, restart and confirm progress survives, and run on a real headset.

## Reference links

- Samples: https://github.com/Pico-Developer/PICO-Spatial-SDK-Samples
- Spatial UI: https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialUI
- Setup guide: https://developer.picoxr.com/document/spatial-sdk/set-up-development-environment/
