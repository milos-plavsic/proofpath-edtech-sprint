package com.conceptforge

import kotlin.math.max
import kotlin.math.min

/** A 2-D point in data space. */
data class Point(val x: Double, val y: Double)

/** A sample of a 1-D loss landscape: parameter value and the loss there. */
data class LossSample(val theta: Double, val loss: Double)

/** Axis-aligned data bounds, used to fit a chart. */
data class Bounds(val minX: Double, val maxX: Double, val minY: Double, val maxY: Double) {
    val width: Double get() = maxX - minX
    val height: Double get() = maxY - minY
}

/**
 * Deterministic, UI-independent chart data. The spatial/desktop UI only draws these points,
 * so visualizations can be tested without a renderer.
 */
object Visualizations {
    /** Paired (x, y) observations for a scatter plot. */
    fun dataPoints(x: List<Double>, y: List<Double>): List<Point> {
        require(x.isNotEmpty() && x.size == y.size) { "x and y must be non-empty and equal size" }
        return x.indices.map { Point(x[it], y[it]) }
    }

    /** Points on y = w*x + b across [xMin, xMax]. */
    fun regressionLine(w: Double, b: Double, xMin: Double, xMax: Double, samples: Int = 100): List<Point> {
        require(xMin < xMax) { "xMin must be below xMax" }
        require(samples in 2..10_000) { "samples out of range" }
        val step = (xMax - xMin) / (samples - 1)
        return (0 until samples).map { i -> val x = xMin + step * i; Point(x, w * x + b) }
    }

    /** Points on the loss curve across [thetaMin, thetaMax]. */
    fun lossCurve(loss: (Double) -> Double, thetaMin: Double, thetaMax: Double, samples: Int = 200): List<LossSample> {
        require(thetaMin < thetaMax) { "thetaMin must be below thetaMax" }
        require(samples in 2..10_000) { "samples out of range" }
        val step = (thetaMax - thetaMin) / (samples - 1)
        return (0 until samples).map { i -> val t = thetaMin + step * i; LossSample(t, loss(t)) }
    }

    /** The optimizer's trajectory, one sample per iteration. */
    fun descentPath(run: Run): List<LossSample> = run.steps.map { LossSample(it.theta, it.loss) }

    /** Bounds of scatter points with optional padding (as a fraction of the range). */
    fun bounds(points: List<Point>, pad: Double = 0.1): Bounds {
        require(points.isNotEmpty()) { "no points" }
        val xs = points.map { it.x }
        val ys = points.map { it.y }
        var minX = xs.min(); var maxX = xs.max()
        var minY = ys.min(); var maxY = ys.max()
        if (maxX == minX) { minX -= 1.0; maxX += 1.0 }
        if (maxY == minY) { minY -= 1.0; maxY += 1.0 }
        val dx = (maxX - minX) * pad
        val dy = (maxY - minY) * pad
        return Bounds(minX - dx, maxX + dx, minY - dy, maxY + dy)
    }

    /** Bounds that cover several point groups, so a fitted line stays in view. */
    fun boundsOf(vararg groups: List<Point>, pad: Double = 0.1): Bounds = bounds(groups.flatMap { it }, pad)

    /** Maps a data point into pixel space. y is flipped because screen y grows downward. */
    fun toPixel(p: Point, bounds: Bounds, width: Int, height: Int): Point {
        require(width > 0 && height > 0) { "width and height must be positive" }
        val x = (p.x - bounds.minX) / bounds.width * width
        val y = height - (p.y - bounds.minY) / bounds.height * height
        return Point(x, y)
    }

    /** Loss against iteration, for a convergence chart. */
    fun lossByIteration(run: Run): List<Point> = run.steps.map { Point(it.iteration.toDouble(), it.loss) }

    /** Min/max loss in a run as bounds. */
    fun lossRange(run: Run): Bounds {
        val samples = descentPath(run)
        val losses = samples.map { it.loss }
        val lo = losses.min(); val hi = losses.max()
        return Bounds(0.0, samples.size.toDouble(), min(lo, hi), max(lo, hi))
    }
}
