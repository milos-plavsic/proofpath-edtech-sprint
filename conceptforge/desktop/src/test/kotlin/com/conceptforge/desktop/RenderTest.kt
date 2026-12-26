package com.conceptforge.desktop

import com.conceptforge.Visualizations
import com.conceptforge.gradientDescent
import java.awt.image.BufferedImage
import kotlin.test.Test
import kotlin.test.assertTrue

class RenderTest {
    private fun image(w: Int, h: Int): BufferedImage = BufferedImage(w, h, BufferedImage.TYPE_INT_RGB)

    private fun nonWhitePixels(img: BufferedImage): Int {
        var count = 0
        for (y in 0 until img.height) for (x in 0 until img.width) {
            if ((img.getRGB(x, y) and 0xFFFFFF) != 0xFFFFFF) count++
        }
        return count
    }

    @Test fun scatterChartDrawsPixels() {
        val img = image(400, 300)
        val g = img.createGraphics()
        val data = Visualizations.dataPoints(listOf(1.0, 2.0, 3.0), listOf(3.0, 5.0, 7.0))
        val line = Visualizations.regressionLine(2.0, 1.0, 1.0, 3.0)
        Charts.drawScatter(g, 400, 300, data, line, "Regression")
        g.dispose()
        assertTrue(nonWhitePixels(img) > 100, "scatter chart should draw visible content")
    }

    @Test fun lossChartDrawsPixels() {
        val img = image(400, 300)
        val g = img.createGraphics()
        val loss = { t: Double -> (t - 3) * (t - 3) }
        val run = gradientDescent(0.0, 0.1, loss, { 2 * (it - 3) })
        Charts.drawLoss(g, 400, 300, Visualizations.lossCurve(loss, -1.0, 7.0), Visualizations.descentPath(run), "Loss")
        g.dispose()
        assertTrue(nonWhitePixels(img) > 100, "loss chart should draw visible content")
    }

    @Test fun emptyChartsDoNotThrow() {
        val img = image(60, 60)
        val g = img.createGraphics()
        Charts.drawScatter(g, 60, 60, emptyList(), emptyList(), "empty")
        Charts.drawLoss(g, 60, 60, emptyList(), emptyList(), "empty")
        g.dispose()
    }
}
