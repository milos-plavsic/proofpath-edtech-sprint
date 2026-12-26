# Build report

Executed in this repository on 2026-12-26. This replaces the earlier "not attempted" report.

## Environment

| Tool | Version |
|---|---|
| OS | Debian GNU/Linux 13 (trixie) |
| JDK | Temurin 17.0.21.1+2 (installed for this build; no JDK was present initially) |
| Gradle | 8.10.2 (via the committed wrapper) |
| Kotlin | 2.0.21 |
| kotlinx.serialization | 1.7.3 |
| JaCoCo | bundled with the Gradle `jacoco` plugin |

## Commands and results

| Command | Result |
|---|---|
| `gradle wrapper --gradle-version 8.10.2 --distribution-type bin` | Generated `gradlew`, `gradlew.bat`, `gradle/wrapper/` |
| `./gradlew build --no-daemon` | **BUILD SUCCESSFUL** — compiled `core` and `desktop`, ran 36 tests, built jars and distributions |
| `./gradlew :core:test :core:jacocoTestReport --no-daemon` | **BUILD SUCCESSFUL** — 33 tests, coverage report written |
| `printf ... \| ./gradlew :core:run` | Console demo ran end to end (gradient descent rates, regression fit, quiz flow) |
| `xvfb-run -a ./gradlew :desktop:screenshot` | Launched the Swing app on a virtual display and wrote `docs/screenshots/app.png` (1120×680) |

## Artifacts

- `core/build/libs/core.jar`
- `core/build/distributions/core.zip` / `core.tar`
- `desktop/build/libs/desktop.jar`
- `desktop/build/distributions/desktop.zip` / `desktop.tar`
- `core/build/reports/jacoco/test/html/index.html`
- `docs/screenshots/app.png`

## Notes

- The Gradle wrapper downloads Gradle 8.10.2 on first use, so no system Gradle is required.
- The toolchain uses `jvmToolchain(17)`; the build fails cleanly if a JDK 17 toolchain is unavailable.
- Xvfb was installed only to capture a real screenshot of the Swing app. The app itself is a normal
  `application` distribution and does not depend on Xvfb.
