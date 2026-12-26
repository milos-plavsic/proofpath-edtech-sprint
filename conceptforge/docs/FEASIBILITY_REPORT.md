# PICO feasibility report

Researched 2026-12-26 from official PICO developer sources (listed at the end). This replaces the
earlier preliminary version, which only covered the SDK's existence and left controller input,
rendering and packaging unexamined.

## Verdict

A PICO OS 6 spatial front-end for ConceptForge is **feasible**, and the learning logic is already done
and tested in `:core`. The remaining work is PICO-specific UI and packaging, which needs the PICO
Spatial SDK, Android Studio, and either the PICO Emulator or a PICO OS 6 headset. None of those are
available in this container, so the PICO app is **blocked on the environment**, not on design.

Recommended path: start from the official **Spatial UI** sample, keep the quiz flow as a planar
Compose window, and add a `Canvas` for the two visualizations. That avoids the hardest spatial
features (mesh, physics, ML) while still being a genuine spatial app.

## Platform facts (from official sources)

- **OS and device:** the PICO Spatial SDK targets **PICO OS 6**. Current hardware includes
  **PICO Space Pro**; older devices run PICO OS 5 and are not the SDK's target.
- **Project type:** samples are complete **Android/Kotlin Gradle projects** opened in Android Studio.
  `settings.gradle.kts` configures the SDK; the manifest declares spatial components.
- **UI framework:** the Spatial UI sample is **Jetpack Compose** based and provides:
  - `launch(::mainApp)`, `SpatialAppScope`, `DefaultWindowContainer`;
  - subwindows, `Toolbar`, `SpatialPopup`, `TitleBar`;
  - `TabBar` with `followViewpoints` (gaze-following), side navigation;
  - `Button`, `IconButton`, `Switch`, `Slider`, `SegmentControl`, `TextField`, `TextArea`;
  - `RichCoachmark`, `Snackbar`, progress indicators;
  - `PicoTheme` and `Vibrant` glassmorphism materials.
- **Run targets:** samples run on the **PICO Emulator** or a PICO OS 6 device. **Spatial Mesh** and
  **Spatial ML** require a physical device; a Compose/window UI app does not.
- **Interaction patterns shown in samples:** single-hand drag to rotate, pinch to scale, gaze-following
  navigation, and standard Compose clickable controls.
- **Environment setup:** install Android Studio with the PICO Spatial Plugin, then create a PICO
  Emulator from Device Manager. Official guide:
  https://developer.picoxr.com/document/spatial-sdk/set-up-development-environment/

## How ConceptForge maps onto it

| ConceptForge need | PICO building block | Risk |
|---|---|---|
| App shell | `DefaultWindowContainer` + `launch(::mainApp)` | Low (sample shows it) |
| Quiz as a 2-D panel in space | Compose `Column` in a planar window | Low |
| Options | `Button` / `SegmentControl` | Low |
| Feedback, remediation, tutor | inline card or `Snackbar` / subwindow | Low |
| Progress | linear progress indicator + `TabBar` | Low |
| Regression + loss charts | Compose `Canvas` fed by `Visualizations` | Medium (drawing, but no SDK APIs) |
| Controller input | map to `InputAction` (MOVE_UP/DOWN, CONFIRM, NEXT) | Medium (button codes unverified) |
| Persistence | `ProgressStore` JSON to `context.filesDir` | Low |
| AI tutor | HTTP from device; source-ID check unchanged | Medium (secrets, network policy) |

The four `InputAction`s and `QuizController` are already implemented and tested in `:core`, so the
spatial UI only has to translate device events into them.

## Risks and mitigations

| Risk | Likelihood | Mitigation |
|---|---|---|
| Wrong headset model / OS version for the competition | Medium | Confirm the target device before building; the SDK is OS 6 only |
| SDK setup time (Android Studio plugin, emulator, first build) | High | Start from the official Spatial UI sample; budget a day for setup |
| Controller/gaze button mapping differs from assumptions | Medium | Read the SDK input API on first build; keep mapping in one adapter |
| Rendering 3-D charts is harder than 2-D | Medium | Use Compose `Canvas` in a planar window; the math/data layer is already tested |
| AI credentials on device | Medium | Off by default; inject via build secret; keep offline fallback |
| Packaging/distribution rules for the competition | Unknown | Not researched here; check the competition and PICO Store rules |

## Explicitly not researched

- Exact controller button/axis codes and gaze events (needs the SDK input reference).
- Rendering budgets and performance limits on device.
- PICO Store packaging, signing and submission rules.
- Android XR API compatibility with PICO (do not assume; the Spatial SDK is the supported path).

## Sources

- PICO Spatial SDK Samples: https://github.com/Pico-Developer/PICO-Spatial-SDK-Samples
- Spatial UI sample: https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialUI
- Welcome Space sample: https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-WelcomeSpace
- Setup guide: https://developer.picoxr.com/document/spatial-sdk/set-up-development-environment/
- Developer site: https://developer.picoxr.com/
