package com.conceptforge.desktop

import com.conceptforge.Bounds
import com.conceptforge.LossSample
import com.conceptforge.Point
import com.conceptforge.Visualizations
import java.awt.BasicStroke
import java.awt.Color
import java.awt.Font
import java.awt.Graphics2D
import java.awt.Rectangle

/**
 * Java2D chart drawing. Kept separate from Swing so it can be rendered into an offscreen image
 * and verified without a display (see RenderTest).
 */
object Charts {
    private val BACKGROUND = Color(0xFFFFFF)
    private val AXIS = Color(0x444444)
    private val GRID = Color(0xE8E8E8)
    private val DATA = Color(0xD62728)
    private val LINE = Color(0x1F77B4)
    private val CURVE = Color(0xAAAAAA)
    private val PATH = Color(0x2CA02C)
    private const val INSET = 44

    fun drawScatter(g: Graphics2D, w: Int, h: Int, data: List<Point>, line: List<Point>, title: String) {
        g.color = BACKGROUND
        g.fillRect(0, 0, w, h)
        if (data.isEmpty() && line.isEmpty()) return
        val area = plotArea(w, h)
        drawAxes(g, area, title)
        val map = mapper(Visualizations.boundsOf(data, line), area)
        g.color = LINE
        g.stroke = BasicStroke(2.5f)
        drawPolyline(g, line.map(map))
        g.color = DATA
        for (p in data) {
            val q = map(p)
            g.fillOval(q.x.toInt() - 5, q.y.toInt() - 5, 10, 10)
        }
        g.stroke = BasicStroke(1f)
    }

    fun drawLoss(g: Graphics2D, w: Int, h: Int, curve: List<LossSample>, path: List<LossSample>, title: String) {
        g.color = BACKGROUND
        g.fillRect(0, 0, w, h)
        val curvePoints = curve.map { Point(it.theta, it.loss) }
        val pathPoints = path.map { Point(it.theta, it.loss) }
        if (curvePoints.isEmpty()) return
        val area = plotArea(w, h)
        drawAxes(g, area, title)
        val map = mapper(Visualizations.boundsOf(curvePoints, pathPoints), area)
        g.color = CURVE
        g.stroke = BasicStroke(1.5f)
        drawPolyline(g, curvePoints.map(map))
        g.color = PATH
        g.stroke = BasicStroke(2.5f)
        drawPolyline(g, pathPoints.map(map))
        if (pathPoints.isNotEmpty()) {
            val q = map(pathPoints.last())
            g.color = DATA
            g.fillOval(q.x.toInt() - 5, q.y.toInt() - 5, 10, 10)
        }
        g.stroke = BasicStroke(1f)
    }

    private fun plotArea(w: Int, h: Int) = Rectangle(
        INSET, INSET + 8,
        (w - 2 * INSET).coerceAtLeast(1),
        (h - 2 * INSET - 8).coerceAtLeast(1),
    )

    private fun mapper(bounds: Bounds, area: Rectangle): (Point) -> Point = { p ->
        val px = Visualizations.toPixel(p, bounds, area.width, area.height)
        Point(px.x + area.x, px.y + area.y)
    }

    private fun drawAxes(g: Graphics2D, area: Rectangle, title: String) {
        g.color = GRID
        for (i in 0..4) {
            val x = area.x + area.width * i / 4
            g.drawLine(x, area.y, x, area.y + area.height)
            val y = area.y + area.height * i / 4
            g.drawLine(area.x, y, area.x + area.width, y)
        }
        g.color = AXIS
        g.drawRect(area.x, area.y, area.width, area.height)
        g.font = Font(Font.SANS_SERIF, Font.BOLD, 13)
        g.drawString(title, area.x, area.y - 10)
    }

    private fun drawPolyline(g: Graphics2D, points: List<Point>) {
        if (points.size < 2) return
        val xs = points.map { it.x.toInt() }.toIntArray()
        val ys = points.map { it.y.toInt() }.toIntArray()
        g.drawPolyline(xs, ys, points.size)
    }
}
