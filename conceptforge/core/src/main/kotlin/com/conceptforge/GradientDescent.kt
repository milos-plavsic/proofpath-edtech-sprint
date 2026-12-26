package com.conceptforge

import kotlin.math.abs

enum class Outcome { CONVERGED, DIVERGED, OSCILLATING, NOT_CONVERGED }
data class Step(val iteration: Int, val theta: Double, val loss: Double)
data class Run(val steps: List<Step>, val outcome: Outcome)

/** 1-D gradient descent. wrongDirection = true simulates stepping WITH the gradient. */
fun gradientDescent(
    start: Double, rate: Double, loss: (Double) -> Double, gradient: (Double) -> Double,
    maxIterations: Int = 200, tolerance: Double = 1e-6, wrongDirection: Boolean = false
): Run {
    require(start.isFinite()) { "start must be finite" }
    require(rate.isFinite() && rate > 0) { "rate must be positive and finite" }
    require(maxIterations in 1..100_000) { "maxIterations out of range" }
    val sign = if (wrongDirection) 1.0 else -1.0
    val steps = mutableListOf(Step(0, start, loss(start)))
    var theta = start
    var flipped = false
    for (i in 1..maxIterations) {
        val g = gradient(theta)
        if (abs(g) < tolerance) return Run(steps, Outcome.CONVERGED)
        val next = theta + sign * rate * g
        val l = loss(next)
        if (!next.isFinite() || !l.isFinite() || l > 1e12) return Run(steps, Outcome.DIVERGED)
        if (gradient(next) * g < 0) flipped = true
        theta = next
        steps += Step(i, theta, l)
    }
    val first = steps.first().loss
    val last = steps.last().loss
    val outcome = when {
        abs(gradient(theta)) < tolerance -> Outcome.CONVERGED
        last > first -> Outcome.DIVERGED
        flipped && last >= first * 0.999 -> Outcome.OSCILLATING
        else -> Outcome.NOT_CONVERGED
    }
    return Run(steps, outcome)
}

/** Linear regression y = w*x + b. */
fun mse(x: List<Double>, y: List<Double>, w: Double, b: Double): Double {
    check(x, y, w, b)
    return x.indices.sumOf { val r = y[it] - (w * x[it] + b); r * r } / x.size
}

/** Returns (dMSE/dw, dMSE/db). */
fun mseGradient(x: List<Double>, y: List<Double>, w: Double, b: Double): Pair<Double, Double> {
    check(x, y, w, b)
    val r = x.indices.map { y[it] - (w * x[it] + b) }
    return Pair(-2 * x.indices.sumOf { x[it] * r[it] } / x.size, -2 * r.sum() / x.size)
}

private fun check(x: List<Double>, y: List<Double>, w: Double, b: Double) {
    require(x.isNotEmpty() && x.size == y.size) { "x and y must be non-empty and equal size" }
    require((x + y + w + b).all { it.isFinite() }) { "values must be finite" }
}

fun predict(x: Double, w: Double, b: Double): Double = w * x + b

data class Fit(val w: Double, val b: Double, val loss: Double)
data class Training(val history: List<Fit>, val outcome: Outcome)

fun train(x: List<Double>, y: List<Double>, rate: Double, iterations: Int = 2000, tolerance: Double = 1e-6): Training {
    require(rate.isFinite() && rate > 0) { "rate must be positive and finite" }
    require(iterations in 1..100_000) { "iterations out of range" }
    var w = 0.0
    var b = 0.0
    val history = mutableListOf(Fit(w, b, mse(x, y, w, b)))
    for (i in 0..iterations) {
        val (dw, db) = mseGradient(x, y, w, b)
        if (abs(dw) < tolerance && abs(db) < tolerance) return Training(history, Outcome.CONVERGED)
        if (i == iterations) break
        w -= rate * dw
        b -= rate * db
        if (!w.isFinite() || !b.isFinite()) return Training(history, Outcome.DIVERGED)
        val loss = mse(x, y, w, b)
        if (!loss.isFinite() || loss > 1e12) return Training(history, Outcome.DIVERGED)
        history += Fit(w, b, loss)
    }
    return Training(history, if (history.last().loss > history.first().loss) Outcome.DIVERGED else Outcome.NOT_CONVERGED)
}
