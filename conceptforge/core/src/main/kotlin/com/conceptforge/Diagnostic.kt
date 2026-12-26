package com.conceptforge

enum class Misconception(val id: String) {
    LR_SLOPE_INT("LR-SLOPE-INT"), LR_RESIDUAL_SIGN("LR-RESIDUAL-SIGN"), LR_MSE_SQUARE("LR-MSE-SQUARE"),
    GD_UPDATE_DIRECTION("GD-UPDATE-DIRECTION"), GD_LEARNING_RATE("GD-LEARNING-RATE")
}

data class Option(val id: String, val text: String, val indicates: Misconception? = null, val why: String = "", val correct: Boolean = false)
data class Question(val id: String, val objective: String, val target: Misconception, val prompt: String, val options: List<Option>, val round: Int = 1)

private fun q(id: String, m: Misconception, prompt: String, right: String, wrong1: String, why1: String,
    wrong2: String, why2: String, round: Int = 1): Question {
    val base = listOf(Option("", wrong1, m, why1), Option("", right, correct = true), Option("", wrong2, m, why2))
    val shift = (id.last().digitToInt() + m.ordinal) % 3
    val options = (base.drop(shift) + base.take(shift)).mapIndexed { i, o -> o.copy(id = "abc"[i].toString()) }
    return Question(id, "Check ${m.id}", m, prompt, options, round)
}

private val SI = Misconception.LR_SLOPE_INT
private val RS = Misconception.LR_RESIDUAL_SIGN
private val SQ = Misconception.LR_MSE_SQUARE
private val DIR = Misconception.GD_UPDATE_DIRECTION
private val RATE = Misconception.GD_LEARNING_RATE

val QUESTIONS = listOf(
    q("Q-SI-1", SI, "In y = 4x + 7, what is the intercept?", "7", "4", "Reads the slope as the intercept", "11", "Adds slope and intercept"),
    q("Q-SI-2", SI, "score = 5*hours + 40. How much does score rise per extra hour?", "5", "40", "Reads the intercept as the slope", "45", "Adds both parameters"),
    q("Q-SI-3", SI, "A line is 10 at x = 0 and rises 3 per unit of x. Which equation?", "y = 3x + 10", "y = 10x + 3", "Swaps slope and intercept", "y = 13x", "Merges both parameters", 2),
    q("Q-SI-4", SI, "In y = -2x + 9, what is y at x = 0?", "9", "-2", "Uses the slope as the starting value", "7", "Adds slope and intercept", 2),
    q("Q-RS-1", RS, "Actual 10, predicted 7. What is the residual?", "3", "-3", "Subtracts actual from predicted", "17", "Adds the values"),
    q("Q-RS-2", RS, "A residual is -4. Where is the prediction?", "Above the actual value", "Below the actual value", "Reverses what a negative residual means", "On the actual value", "Ignores the residual"),
    q("Q-RS-3", RS, "Actual 5, predicted 8. What is the residual?", "-3", "3", "Drops the direction", "13", "Adds the values", 2),
    q("Q-RS-4", RS, "A data point lies above the line. Its residual is", "positive", "negative", "Reverses the direction", "zero", "Treats it as on the line", 2),
    q("Q-SQ-1", SQ, "Residuals are 1 and -3. What is the MSE?", "5", "-1", "Averages without squaring", "2", "Averages absolute values"),
    q("Q-SQ-2", SQ, "Why are residuals squared in MSE?", "Signs cannot cancel and large errors weigh more", "To keep the error direction", "Expects squaring to keep sign", "To weigh all errors equally", "Misses the extra weight on large errors"),
    q("Q-SQ-3", SQ, "Residuals are 2 and 2. What is the MSE?", "4", "2", "Skips squaring", "8", "Sums squares without averaging", 2),
    q("Q-SQ-4", SQ, "Residuals are 4 and -4. What is the MSE?", "16", "0", "Lets signs cancel", "4", "Uses absolute values", 2),
    q("Q-DIR-3", DIR, "Weight 5, loss slope 2, rate 0.1. New weight?", "4.8", "5.2", "Adds the gradient step", "7", "Adds the whole gradient", 2),
    q("Q-DIR-4", DIR, "The loss slope is +3. Which move lowers the loss locally?", "Decrease the weight a little", "Increase the weight a little", "Moves with the gradient", "Increase the weight a lot", "Moves uphill further", 2),
    q("Q-LR-3", RATE, "On (t-3)^2, rate 1.0 bounces between 0 and 6. What helps?", "Lower the rate", "Raise the rate", "Expects bigger steps to settle", "Only run more iterations", "Misses that the step size causes it", 2),
    q("Q-LR-4", RATE, "Rate 0.0001 barely changes the loss in 100 steps. Why is that likely?", "The steps are too small", "The steps are too large", "Reverses the effect of the rate", "The loss must already be minimal", "Confuses slow progress with convergence", 2),
    Question("Q-DIR-1", "Explain why the gradient is subtracted", DIR, "Why does gradient descent subtract the gradient?", listOf(
        Option("a", "The gradient points uphill, so we step the opposite way", correct = true),
        Option("b", "The gradient points to the minimum, so we follow it", DIR, "Treats the gradient as the direction to move"),
        Option("c", "Subtracting keeps the parameter positive", DIR, "Does not link the sign to loss increase"))),
    Question("Q-DIR-2", "Apply the update sign to a negative slope", DIR, "At the current weight the slope of the loss is -4. What happens to the weight?", listOf(
        Option("a", "It decreases, because the slope is negative", DIR, "Moves with the gradient"),
        Option("b", "It increases", correct = true),
        Option("c", "It stays the same until the slope is positive", DIR, "Assumes only positive slopes cause updates"))),
    Question("Q-LR-1", "Predict the effect of a very large step", RATE, "Loss keeps jumping up and growing. What is the most likely cause?", listOf(
        Option("a", "The learning rate is too small", RATE, "Links instability to small steps"),
        Option("b", "A larger rate would settle it", RATE, "Assumes bigger steps are always better"),
        Option("c", "The learning rate is too large", correct = true))),
    Question("Q-LR-2", "Recognise slow convergence", RATE, "Loss falls steadily but very slowly. Which change is a sensible experiment?", listOf(
        Option("a", "Increase the learning rate a little", correct = true),
        Option("b", "Decrease the learning rate", RATE, "Assumes smaller steps converge faster"),
        Option("c", "Make the learning rate as large as possible", RATE, "Ignores overshooting"))),
)

enum class Status { NOT_ASSESSED, INSUFFICIENT_EVIDENCE, NO_GAP_INDICATED, POSSIBLE_GAP, EVIDENCE_SUPPORTED, NEEDS_REASSESSMENT, RECOVERED }
data class Evidence(val questionId: String, val optionId: String, val correct: Boolean, val indicates: Misconception?)
data class Transition(val misconception: Misconception, val previous: Status, val next: Status,
    val questionIds: List<String>, val rule: String, val reason: String, val timestamp: Long)

/** confidence = share of latest-round answers showing the misconception. Not calibrated; null under 2 answers. */
data class Report(val misconception: Misconception, val status: Status, val evidence: List<Evidence>,
    val confidence: Double?, val explanation: String, val remediation: String?, val reassessment: String)

/** Prototype rules, not calibrated psychometrics. Only the first attempt per question counts. */
class Diagnostics(private val clock: () -> Long = System::currentTimeMillis) {
    private val answers = LinkedHashMap<String, Pair<Misconception, Evidence>>()
    private val history = mutableListOf<Transition>()
    val transitions: List<Transition> get() = history.toList()

    private val studied = mutableSetOf<Misconception>()

    fun status(m: Misconception): Status = rule(m).first

    private fun evidence(m: Misconception, round: Int) = answers.values
        .filter { a -> a.first == m && QUESTIONS.first { it.id == a.second.questionId }.round == round }.map { it.second }

    /** Call after the learner has read the remediation; unlocks round 2. */
    fun study(m: Misconception) {
        require(evidence(m, 1).size == QUESTIONS.count { it.target == m && it.round == 1 }) { "answer all diagnostic questions first" }
        require(evidence(m, 1).any { it.indicates == m }) { "nothing to remediate for ${m.id}" }
        studied += m
    }

    fun report(m: Misconception): Report {
        val (s, _, reason) = rule(m)
        val all = evidence(m, 1) + evidence(m, 2)
        val latest = evidence(m, 2).ifEmpty { evidence(m, 1) }
        val confidence = if (latest.size < 2) null else latest.count { it.indicates == m }.toDouble() / latest.size
        val gap = all.any { it.indicates == m }
        return Report(m, s, all, confidence, reason, if (gap && s != Status.RECOVERED) REMEDIATION[m] else null,
            when { s == Status.RECOVERED -> "passed"; !gap -> "not needed"; m in studied -> "open"; else -> "study first" })
    }

    private fun rule(m: Misconception): Triple<Status, String, String> {
        val seen = answers.values.filter { it.first == m }.map { it.second }
        val bad = seen.count { it.indicates == m }
        val good = seen.count { it.correct }
        val later = evidence(m, 2)
        if (later.isNotEmpty()) return when {
            later.any { it.indicates == m } ->
                if (bad >= 2) Triple(Status.EVIDENCE_SUPPORTED, "R6", "Gap seen again after study")
                else Triple(Status.POSSIBLE_GAP, "R6", "Gap seen again after study")
            later.size >= 2 -> Triple(Status.RECOVERED, "R7", "Two new correct answers after study")
            else -> Triple(Status.NEEDS_REASSESSMENT, "R8", "One more new answer needed")
        }
        return when {
            seen.isEmpty() -> Triple(Status.NOT_ASSESSED, "R0", "No answers yet")
            bad > 0 && good > 0 -> Triple(Status.NEEDS_REASSESSMENT, "R5", "Answers disagree")
            bad >= 2 -> Triple(Status.EVIDENCE_SUPPORTED, "R4", "Two independent questions agree")
            bad == 1 -> Triple(Status.POSSIBLE_GAP, "R3", "One question suggests a gap")
            good >= 2 -> Triple(Status.NO_GAP_INDICATED, "R2", "Two independent correct answers")
            else -> Triple(Status.INSUFFICIENT_EVIDENCE, "R1", "Only one correct answer")
        }
    }

    fun answer(questionId: String, optionId: String): Evidence {
        val q = requireNotNull(QUESTIONS.find { it.id == questionId }) { "unknown question $questionId" }
        val o = requireNotNull(q.options.find { it.id == optionId }) { "unknown option $optionId" }
        answers[questionId]?.let { return it.second }
        require(q.round == 1 || q.target in studied) { "study ${q.target.id} before reassessment" }
        val previous = status(q.target)
        val evidence = Evidence(q.id, o.id, o.correct, o.indicates)
        answers[q.id] = q.target to evidence
        val (next, ruleId, reason) = rule(q.target)
        if (next != previous) history += Transition(q.target, previous, next,
            answers.values.filter { it.first == q.target }.map { it.second.questionId }, ruleId, reason, clock())
        return evidence
    }

    /** Serializable copy of all learner state, so progress can be saved and resumed. */
    fun snapshot(): ProgressState = ProgressState(
        version = ProgressState.CURRENT_VERSION,
        answers = answers.map { (questionId, pair) ->
            SavedAnswer(questionId, pair.first.name, pair.second.optionId)
        },
        studied = studied.map { it.name },
        transitions = history.map {
            SavedTransition(it.misconception.name, it.previous.name, it.next.name,
                it.questionIds, it.rule, it.reason, it.timestamp)
        },
    )

    companion object {
        /** Rebuilds a Diagnostics instance from saved progress, re-deriving correctness from the question bank. */
        fun restore(state: ProgressState, clock: () -> Long = System::currentTimeMillis): Diagnostics {
            require(state.version == ProgressState.CURRENT_VERSION) { "unsupported progress version ${state.version}" }
            val d = Diagnostics(clock)
            for (saved in state.answers) {
                val q = requireNotNull(QUESTIONS.find { it.id == saved.questionId }) { "unknown question ${saved.questionId}" }
                require(q.target.name == saved.misconception) { "misconception mismatch for ${saved.questionId}" }
                val o = requireNotNull(q.options.find { it.id == saved.optionId }) { "unknown option ${saved.optionId}" }
                d.answers[q.id] = q.target to Evidence(q.id, o.id, o.correct, o.indicates)
            }
            state.studied.forEach { d.studied += Misconception.valueOf(it) }
            state.transitions.forEach {
                d.history += Transition(Misconception.valueOf(it.misconception), Status.valueOf(it.previous),
                    Status.valueOf(it.next), it.questionIds, it.rule, it.reason, it.timestamp)
            }
            return d
        }
    }
}

fun feedback(m: Misconception, s: Status): String {
    val topic = when (m) { SI -> "slope and intercept"; RS -> "residual direction"; SQ -> "squaring in MSE"
        DIR -> "the gradient update direction"; else -> "learning-rate selection" }
    return when (s) {
        Status.EVIDENCE_SUPPORTED, Status.POSSIBLE_GAP -> "Your responses suggest that $topic may need further practice."
        Status.NEEDS_REASSESSMENT -> "Your answers on $topic differ. Another example could help."
        Status.RECOVERED -> "Your new answers on $topic were correct."
        Status.NO_GAP_INDICATED -> "No gap in $topic was indicated by these questions."
        else -> "There is not enough evidence about $topic yet."
    }
}

val REMEDIATION = mapOf(
    SI to "Set x = 0 to find the intercept, then raise x by 1 to see the slope.",
    RS to "Compute actual minus predicted for one point above and one below the line.",
    SQ to "Square each residual first, then average the squares.",
    DIR to "Take one step each way from the same point and compare the loss.",
    RATE to "Run rates 0.001, 0.1, 1.0 and 1.1 on the same loss and compare the histories.",
)
