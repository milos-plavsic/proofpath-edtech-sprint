plugins { kotlin("jvm"); kotlin("plugin.serialization"); application; jacoco }
dependencies {
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.7.3")
    testImplementation(kotlin("test"))
}
kotlin { jvmToolchain(17) }
application { mainClass.set("com.conceptforge.DemoKt") }
tasks.named<JavaExec>("run") { standardInput = System.`in` }
tasks.test {
    useJUnitPlatform()
    testLogging { events("passed", "failed", "skipped") }
    finalizedBy(tasks.jacocoTestReport)
}
tasks.jacocoTestReport {
    dependsOn(tasks.test)
    reports { xml.required.set(true); html.required.set(true) }
}
