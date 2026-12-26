package com.conceptforge

private fun ask(d: Diagnostics, q: Question): Boolean {
    println("\n${q.id}: ${q.prompt}")
    q.options.forEach { println("  ${it.id}) ${it.text}") }
    while (true) {
        print("Answer: ")
        val choice = readlnOrNull()?.trim()?.lowercase() ?: return false
        if (q.options.any { it.id == choice }) { d.answer(q.id, choice); return true }
        println("Choose a, b or c.")
    }
}

fun main() {
    for (rate in listOf(0.001, 0.1, 1.0, 1.1)) {
        val run = gradientDescent(0.0, rate, { (it - 3) * (it - 3) }, { 2 * (it - 3) }, maxIterations = 100)
        println("rate=$rate outcome=${run.outcome} finalLoss=${run.steps.last().loss}")
    }
    val fit = train(listOf(1.0, 2.0, 3.0), listOf(3.0, 5.0, 7.0), 0.1)
    println("regression: ${fit.outcome} ${fit.history.last()}")
    val d = Diagnostics()
    for (m in Misconception.values()) {
        for (q in QUESTIONS.filter { it.target == m && it.round == 1 }) if (!ask(d, q)) return
        val first = d.report(m)
        println("${first.status}: ${feedback(m, first.status)}")
        if (first.remediation == null) continue
        println("Study: ${first.remediation}\n${tutorFor(first)}\nPress Enter when ready.")
        readlnOrNull() ?: return
        d.study(m)
        for (q in QUESTIONS.filter { it.target == m && it.round == 2 }) if (!ask(d, q)) return
        println("After reassessment: ${d.report(m).status}")
    }
    d.transitions.forEach(::println)
}
