package com.conceptforge

/** Abstract input a controller (PICO controller, keyboard, on-screen buttons) maps onto. */
enum class InputAction { MOVE_UP, MOVE_DOWN, CONFIRM, NEXT }

enum class Phase { ASKING, REVIEW, REMEDIATION, DONE }

/** Immutable snapshot the UI renders. The UI never mutates diagnostics directly. */
data class QuizView(
    val phase: Phase,
    val category: Misconception?,
    val categoryIndex: Int,
    val categoryCount: Int,
    val round: Int,
    val question: Question?,
    val selectedIndex: Int,
    val message: String?,
    val status: Status?,
    val remediation: String?,
    val tutor: TutorReply?,
) {
    val progress: Double get() = if (categoryCount == 0) 0.0 else categoryIndex.toDouble() / categoryCount
}

/**
 * Platform-agnostic quiz flow: diagnostic questions, evidence report, remediation, then reassessment.
 * The same controller backs the JVM desktop app and (via a thin binding) the PICO spatial UI.
 */
class QuizController(
    val diagnostics: Diagnostics,
    val categories: List<Misconception> = Misconception.values().toList(),
    private val tutor: (Report) -> TutorReply = { tutorFor(it) },
) {
    init { require(categories.isNotEmpty()) { "at least one category is required" } }

    private var categoryIndex = 0
    private var round = 1
    private var questions: List<Question> = questionsFor(categories[0], 1)
    private var questionIndex = 0
    private var selected = 0
    private var phase: Phase = Phase.ASKING
    private var message: String? = null
    private var lastReport: Report? = null
    private var lastTutor: TutorReply? = null

    private fun questionsFor(m: Misconception, r: Int) = QUESTIONS.filter { it.target == m && it.round == r }

    private val category: Misconception? get() = categories.getOrNull(categoryIndex)
    val isDone: Boolean get() = phase == Phase.DONE

    fun view(): QuizView = QuizView(
        phase = phase,
        category = category,
        categoryIndex = categoryIndex,
        categoryCount = categories.size,
        round = round,
        question = if (phase == Phase.ASKING) questions.getOrNull(questionIndex) else null,
        selectedIndex = selected,
        message = message,
        status = when (phase) {
            Phase.REVIEW, Phase.REMEDIATION -> lastReport?.status
            Phase.ASKING -> category?.let { diagnostics.status(it) }
            Phase.DONE -> null
        },
        remediation = lastReport?.remediation,
        tutor = lastTutor,
    )

    /** Directly selects an option while asking (used by pointer/touch UIs). Ignored otherwise. */
    fun select(index: Int): QuizView {
        if (phase == Phase.ASKING) {
            val q = questions.getOrNull(questionIndex)
            if (q != null && index in q.options.indices) selected = index
        }
        return view()
    }

    /** Applies one controller action and returns the new view. Invalid actions are ignored. */
    fun handle(action: InputAction): QuizView {
        when (phase) {
            Phase.ASKING -> handleAsking(action)
            Phase.REVIEW -> if (action == InputAction.NEXT) leaveReview()
            Phase.REMEDIATION -> if (action == InputAction.CONFIRM || action == InputAction.NEXT) beginReassessment()
            Phase.DONE -> Unit
        }
        return view()
    }

    private fun handleAsking(action: InputAction) {
        val q = questions.getOrNull(questionIndex) ?: return
        when (action) {
            InputAction.MOVE_UP -> selected = (selected - 1 + q.options.size) % q.options.size
            InputAction.MOVE_DOWN -> selected = (selected + 1) % q.options.size
            InputAction.CONFIRM -> confirmAnswer(q)
            InputAction.NEXT -> Unit
        }
    }

    private fun confirmAnswer(q: Question) {
        diagnostics.answer(q.id, q.options[selected].id)
        questionIndex++
        selected = 0
        if (questionIndex >= questions.size) finishRound()
    }

    private fun finishRound() {
        val m = category ?: return
        val report = diagnostics.report(m)
        lastReport = report
        lastTutor = if (round == 1 && report.remediation != null) tutor(report) else null
        message = feedback(m, report.status)
        phase = Phase.REVIEW
    }

    private fun leaveReview() {
        val report = lastReport
        if (round == 1 && report?.remediation != null) {
            phase = Phase.REMEDIATION
            message = report.remediation
        } else {
            advanceCategory()
        }
    }

    private fun beginReassessment() {
        val m = category ?: return
        diagnostics.study(m)
        round = 2
        questions = questionsFor(m, 2)
        questionIndex = 0
        selected = 0
        lastTutor = null
        message = null
        phase = Phase.ASKING
    }

    private fun advanceCategory() {
        categoryIndex++
        if (categoryIndex >= categories.size) {
            phase = Phase.DONE
            message = null
            return
        }
        round = 1
        questions = questionsFor(categories[categoryIndex], 1)
        questionIndex = 0
        selected = 0
        lastReport = null
        lastTutor = null
        message = null
        phase = Phase.ASKING
    }
}
