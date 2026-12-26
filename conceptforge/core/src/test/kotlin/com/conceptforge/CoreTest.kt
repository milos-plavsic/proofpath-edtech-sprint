package com.conceptforge

import kotlin.test.*

class CoreTest {
    private val loss = { t: Double -> (t - 3) * (t - 3) }
    private val grad = { t: Double -> 2 * (t - 3) }
    private fun run(rate: Double, wrong: Boolean = false) = gradientDescent(0.0, rate, loss, grad, wrongDirection = wrong)
    private val dir = Misconception.GD_UPDATE_DIRECTION
    private val rate = Misconception.GD_LEARNING_RATE

    @Test fun converges() {
        val r = run(0.1); assertEquals(Outcome.CONVERGED, r.outcome); assertEquals(3.0, r.steps.last().theta, 1e-5)
    }
    @Test fun largeRates() {
        assertEquals(Outcome.OSCILLATING, run(1.0).outcome); assertEquals(Outcome.DIVERGED, run(1.1).outcome)
    }
    @Test fun wrongDirectionRaisesLoss() {
        val s = run(0.1, true).steps; assertTrue(s[1].loss > s[0].loss)
    }
    @Test fun deterministic() = assertEquals(run(0.3), run(0.3))
    @Test fun rejectsBadNumbers() {
        for (bad in listOf(0.0, -1.0, Double.NaN, Double.POSITIVE_INFINITY))
            assertFailsWith<IllegalArgumentException> { run(bad) }
    }
    @Test fun regressionMaths() {
        val x = listOf(1.0, 2.0); val y = listOf(2.0, 4.0)
        assertEquals(0.0, mse(x, y, 2.0, 0.0)); assertEquals(10.0, mse(x, y, 0.0, 0.0))
        assertEquals(Pair(-10.0, -6.0), mseGradient(x, y, 0.0, 0.0))
    }
    @Test fun twoQuestionsNeededAndTraced() {
        val d = Diagnostics { 1L }
        d.answer("Q-DIR-1", "b"); assertEquals(Status.POSSIBLE_GAP, d.status(dir))
        d.answer("Q-DIR-1", "c"); assertEquals(Status.POSSIBLE_GAP, d.status(dir))
        d.answer("Q-DIR-2", "a"); assertEquals(Status.EVIDENCE_SUPPORTED, d.status(dir))
        assertEquals(Status.NOT_ASSESSED, d.status(rate))
        assertEquals(listOf("Q-DIR-1", "Q-DIR-2"), d.transitions.last().questionIds)
        assertEquals(2, d.transitions.size)
    }
    @Test fun correctAndMixedEvidence() {
        val d = Diagnostics()
        d.answer("Q-LR-1", "c"); assertEquals(Status.INSUFFICIENT_EVIDENCE, d.status(rate))
        d.answer("Q-LR-2", "b"); assertEquals(Status.NEEDS_REASSESSMENT, d.status(rate))
    }
    @Test fun invalidAnswers() {
        assertFailsWith<IllegalArgumentException> { Diagnostics().answer("NOPE", "a") }
        assertFailsWith<IllegalArgumentException> { Diagnostics().answer("Q-DIR-1", "z") }
    }
    @Test fun questionBankIntegrity() {
        for (q in QUESTIONS) {
            assertEquals(1, q.options.count { it.correct })
            assertTrue(q.options.filter { !it.correct }.all { it.indicates == q.target && it.why.isNotBlank() })
        }
    }
    @Test fun tutor() {
        val r = assertIs<TutorReply.Grounded>(Tutor.explain("GD-LEARNING-RATE"))
        assertEquals(r.url, Tutor.source(r.sourceId).url)
        assertIs<TutorReply.Grounded>(Tutor.explain("LR-MSE-SQUARE"))
        assertIs<TutorReply.Abstain>(Tutor.explain("history"))
        assertFailsWith<IllegalArgumentException> { Tutor.source("FAKE") }
    }

    @Test fun everyCategoryNeedsTwoAnswersAndCanRecover() {
        for (m in Misconception.values()) {
            val d = Diagnostics()
            val (a, b) = QUESTIONS.filter { it.target == m && it.round == 1 }
            val (c, e) = QUESTIONS.filter { it.target == m && it.round == 2 }
            fun Question.wrong() = options.first { !it.correct }.id
            fun Question.right() = options.first { it.correct }.id
            d.answer(a.id, a.wrong()); assertNull(d.report(m).confidence)
            assertFailsWith<IllegalArgumentException> { d.study(m) }
            d.answer(b.id, b.wrong()); assertEquals(Status.EVIDENCE_SUPPORTED, d.status(m))
            assertFailsWith<IllegalArgumentException> { d.answer(c.id, c.right()) }
            d.study(m)
            d.answer(c.id, c.right()); assertEquals(Status.NEEDS_REASSESSMENT, d.status(m))
            d.answer(e.id, e.right()); assertEquals(Status.RECOVERED, d.status(m))
            assertEquals(4, d.report(m).evidence.size)
        }
    }
    @Test fun regressionTraining() {
        val x = listOf(1.0, 2.0, 3.0); val y = listOf(3.0, 5.0, 7.0)
        val fit = train(x, y, 0.1)
        assertEquals(Outcome.CONVERGED, fit.outcome); assertEquals(2.0, fit.history.last().w, 1e-4)
        assertEquals(Outcome.DIVERGED, train(x, y, 1.0).outcome)
        assertEquals(Outcome.NOT_CONVERGED, train(x, y, 0.0001, 10).outcome)
        assertFailsWith<IllegalArgumentException> { train(listOf(Double.NaN), listOf(1.0), 0.1) }
        assertEquals(7.0, predict(3.0, 2.0, 1.0))
    }
    @Test fun modelReplyMustCiteSuppliedSource() {
        val d = Diagnostics()
        d.answer("Q-DIR-1", "b")
        val report = d.report(dir)
        val bad = assertIs<TutorReply.Grounded>(tutorFor(report) { _, _ -> "made up" to "FAKE" })
        assertFalse(bad.text.startsWith("AI-generated"))
        val good = assertIs<TutorReply.Grounded>(tutorFor(report) { _, s -> "stub" to s.id })
        assertEquals("AI-generated: stub", good.text)
        assertIs<TutorReply.Abstain>(tutorFor(d.report(rate)))
    }
}
