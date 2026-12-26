plugins { kotlin("jvm"); application }
dependencies {
    implementation(project(":core"))
    testImplementation(kotlin("test"))
}
kotlin { jvmToolchain(17) }
application { mainClass.set("com.conceptforge.desktop.MainKt") }
tasks.test { useJUnitPlatform(); testLogging { events("passed", "failed", "skipped") } }

tasks.register<JavaExec>("screenshot") {
    group = "documentation"
    description = "Render the desktop app to a PNG (needs a display, e.g. xvfb-run)"
    mainClass.set("com.conceptforge.desktop.SnapshotKt")
    classpath = sourceSets["main"].runtimeClasspath
    args(rootProject.file("docs/screenshots/app.png").absolutePath)
}
