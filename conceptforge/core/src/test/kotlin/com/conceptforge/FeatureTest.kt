package com.conceptforge

import kotlin.test.*
import java.nio.file.Files

class ProgressTest {
    private val m = Misconception.GD_UPDATE_DIRECTION

    private fun studiedDiagnostics(): Diagnostics {
        val d = Diagnostics { 7L }
        val (a, b) = QUESTIONS.filter { it.target == m && it.round == 1 }
        d.answer(a.id, a.options.first { !it.correct }.id)
        d.answer(b.id, b.options.first { !it.correct }.id)
        d.study(m)
        val (c, _) = QUESTIONS.filter { it.target == m && it.round == 2 }
        d.answer(c.id, c.options.first { it.correct }.id)
        return d
    }

    @Test fun snapshotRoundTripsThroughJson() {
        val original = studiedDiagnostics()
        val restored = Diagnostics.restore(ProgressStore.decode(ProgressStore.encode(original.snapshot()))) { 7L }
        assertEquals(original.status(m), restored.status(m))
        assertEquals(original.report(m).evidence.size, restored.report(m).evidence.size)
        assertEquals(original.report(m).confidence, restored.report(m).confidence)
        assertEquals(original.transitions.size, restored.transitions.size)
    }

    @Test fun savedFileCanBeLoadedBack() {
        val dir = Files.createTempDirectory("cf-progress")
        val path = dir.resolve("nested/progress.json")
        val original = studiedDiagnostics()
        ProgressStore.save(original, path)
        assertTrue(Files.exists(path))
        val restored = ProgressStore.loadInto(path) { 7L }
        assertEquals(original.status(m), restored.status(m))
        assertEquals(original.report(m).evidence.map { it.questionId },
            restored.report(m).evidence.map { it.questionId })
        Files.deleteIfExists(path)
        Files.deleteIfExists(path.parent)
        Files.deleteIfExists(dir)
    }

    @Test fun unsupportedVersionIsRejected() {
        val bad = ProgressState(version = 999)
        assertFailsWith<IllegalArgumentException> { Diagnostics.restore(bad) }
    }

    @Test fun corruptedAnswerIsRejected() {
        val bad = ProgressState(answers = listOf(SavedAnswer("Q-DIR-1", m.name, "z")))
        assertFailsWith<IllegalArgumentException> { Diagnostics.restore(bad) }
    }
}

class VisualizationTest {
    @Test fun regressionLineEndpoints() {
        val line = Visualizations.regressionLine(2.0, 1.0, 0.0, 4.0, samples = 5)
        assertEquals(5, line.size)
        assertEquals(Point(0.0, 1.0), line.first())
        assertEquals(Point(4.0, 9.0), line.last())
    }

    @Test fun dataPointsPairUp() {
        val pts = Visualizations.dataPoints(listOf(1.0, 2.0), listOf(3.0, 4.0))
        assertEquals(listOf(Point(1.0, 3.0), Point(2.0, 4.0)), pts)
        assertFailsWith<IllegalArgumentException> { Visualizations.dataPoints(listOf(1.0), emptyList()) }
    }

    @Test fun lossCurveSampleCountAndValues() {
        val curve = Visualizations.lossCurve({ (it - 3) * (it - 3) }, 0.0, 6.0, samples = 7)
        assertEquals(7, curve.size)
        assertEquals(9.0, curve.first().loss)
        assertEquals(9.0, curve.last().loss)
        assertTrue(curve.any { it.loss == 0.0 })
    }

    @Test fun descentPathMirrorsRun() {
        val run = gradientDescent(0.0, 0.1, { (it - 3) * (it - 3) }, { 2 * (it - 3) })
        val path = Visualizations.descentPath(run)
        assertEquals(run.steps.size, path.size)
        assertEquals(run.steps.last().theta, path.last().theta)
    }

    @Test fun pixelMappingFlipsY() {
        val b = Bounds(0.0, 10.0, 0.0, 10.0)
        val low = Visualizations.toPixel(Point(0.0, 0.0), b, 100, 100)
        val high = Visualizations.toPixel(Point(0.0, 10.0), b, 100, 100)
        assertEquals(100.0, low.y, 1e-9)
        assertEquals(0.0, high.y, 1e-9)
    }

    @Test fun boundsPadAndHandleFlatData() {
        val b = Visualizations.bounds(listOf(Point(5.0, 5.0)))
        assertTrue(b.width > 0 && b.height > 0)
    }
}

class InteractionTest {
    private fun moveTo(ctrl: QuizController, index: Int) {
        repeat(index) { ctrl.handle(InputAction.MOVE_DOWN) }
    }

    @Test fun selectionWrapsAround() {
        val ctrl = QuizController(Diagnostics(), categories = listOf(Misconception.LR_SLOPE_INT))
        val n = ctrl.view().question!!.options.size
        ctrl.handle(InputAction.MOVE_UP)
        assertEquals(n - 1, ctrl.view().selectedIndex)
        ctrl.handle(InputAction.MOVE_DOWN)
        assertEquals(0, ctrl.view().selectedIndex)
    }

    @Test fun wrongAnswersLeadToRemediationThenRecovery() {
        val m = Misconception.GD_UPDATE_DIRECTION
        val ctrl = QuizController(Diagnostics { 0L }, categories = listOf(m))

        repeat(2) {
            val q = ctrl.view().question!!
            moveTo(ctrl, q.options.indexOfFirst { !it.correct })
            ctrl.handle(InputAction.CONFIRM)
        }
        val review = ctrl.view()
        assertEquals(Phase.REVIEW, review.phase)
        assertEquals(Status.EVIDENCE_SUPPORTED, review.status)

        val remediation = ctrl.handle(InputAction.NEXT)
        assertEquals(Phase.REMEDIATION, remediation.phase)
        assertIs<TutorReply.Grounded>(remediation.tutor)

        val round2 = ctrl.handle(InputAction.CONFIRM)
        assertEquals(Phase.ASKING, round2.phase)
        assertEquals(2, round2.round)

        repeat(2) {
            val q = ctrl.view().question!!
            moveTo(ctrl, q.options.indexOfFirst { it.correct })
            ctrl.handle(InputAction.CONFIRM)
        }
        assertEquals(Status.RECOVERED, ctrl.view().status)
        assertEquals(Phase.DONE, ctrl.handle(InputAction.NEXT).phase)
    }

    @Test fun correctAnswersSkipRemediation() {
        val m = Misconception.LR_SLOPE_INT
        val ctrl = QuizController(Diagnostics { 0L }, categories = listOf(m))
        repeat(2) {
            val q = ctrl.view().question!!
            moveTo(ctrl, q.options.indexOfFirst { it.correct })
            ctrl.handle(InputAction.CONFIRM)
        }
        val review = ctrl.view()
        assertEquals(Phase.REVIEW, review.phase)
        assertEquals(Status.NO_GAP_INDICATED, review.status)
        assertEquals(Phase.DONE, ctrl.handle(InputAction.NEXT).phase)
    }

    @Test fun progressAdvancesAcrossCategories() {
        val ctrl = QuizController(Diagnostics { 0L }, categories = Misconception.values().toList())
        assertEquals(5, ctrl.view().categoryCount)
        assertEquals(0.0, ctrl.view().progress)
        repeat(2) {
            val q = ctrl.view().question!!
            moveTo(ctrl, q.options.indexOfFirst { it.correct })
            ctrl.handle(InputAction.CONFIRM)
        }
        ctrl.handle(InputAction.NEXT)
        assertEquals(1, ctrl.view().categoryIndex)
        assertEquals(0.2, ctrl.view().progress, 1e-9)
    }
}

class AiTutorTest {
    private val source = Tutor.source("GML-DIRECTION")

    private fun reply(content: String) =
        """{"choices":[{"message":{"content":${JsonEscape.quote(content)}}}]}"""

    @Test fun acceptsReplyThatCitesSource() {
        val t = OpenAiCompatibleTutor(TutorConfig("http://x", "k", "m"),
            HttpTransport { _, _, _ -> HttpResult(200, reply("Use the negative gradient. SOURCE: ${source.id}")) })
        val out = assertNotNull(t.explain("evidence", source))
        assertEquals(source.id, out.second)
        assertTrue(out.first.startsWith("Use the negative gradient"))
    }

    @Test fun rejectsReplyWithWrongCitation() {
        val t = OpenAiCompatibleTutor(TutorConfig("http://x", "k", "m"),
            HttpTransport { _, _, _ -> HttpResult(200, reply("Made up. SOURCE: GML-OTHER")) })
        assertNull(t.explain("evidence", source))
    }

    @Test fun rejectsErrorAndMalformedResponses() {
        val error = OpenAiCompatibleTutor(TutorConfig("http://x", "k", "m"),
            HttpTransport { _, _, _ -> HttpResult(500, "boom") })
        assertNull(error.explain("e", source))
        val malformed = OpenAiCompatibleTutor(TutorConfig("http://x", "k", "m"),
            HttpTransport { _, _, _ -> HttpResult(200, "not json") })
        assertNull(malformed.explain("e", source))
    }

    @Test fun sendsModelAndSourceInRequest() {
        var seenUrl = ""
        var seenHeaders: Map<String, String> = emptyMap()
        var seenBody = ""
        val t = OpenAiCompatibleTutor(TutorConfig("https://api.example/v1/chat", "secret", "gpt-test"),
            HttpTransport { url, headers, body -> seenUrl = url; seenHeaders = headers; seenBody = body
                HttpResult(200, reply("ok SOURCE: ${source.id}")) })
        t.explain("evidence", source)
        assertEquals("https://api.example/v1/chat", seenUrl)
        assertEquals("Bearer secret", seenHeaders["Authorization"])
        assertTrue(seenBody.contains("gpt-test"))
        assertTrue(seenBody.contains(source.id))
    }

    @Test fun configRequiresEndpointAndKey() {
        assertNull(TutorConfig.fromEnv(emptyMap()))
        assertNull(TutorConfig.fromEnv(mapOf(TutorConfig.ENV_ENDPOINT to "http://e")))
        val c = assertNotNull(TutorConfig.fromEnv(mapOf(
            TutorConfig.ENV_ENDPOINT to "http://e", TutorConfig.ENV_API_KEY to "k")))
        assertEquals("gpt-4o-mini", c.model)
    }
}

/** Minimal JSON string quoting for building fake API responses in tests. */
private object JsonEscape {
    fun quote(s: String): String {
        val sb = StringBuilder("\"")
        for (ch in s) when (ch) {
            '\\' -> sb.append("\\\\")
            '"' -> sb.append("\\\"")
            '\n' -> sb.append("\\n")
            '\r' -> sb.append("\\r")
            '\t' -> sb.append("\\t")
            else -> sb.append(ch)
        }
        return sb.append("\"").toString()
    }
}
