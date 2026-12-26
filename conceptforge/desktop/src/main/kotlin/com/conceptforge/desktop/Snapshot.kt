package com.conceptforge.desktop

import com.conceptforge.Report
import com.conceptforge.TutorReply
import com.conceptforge.tutorFor
import java.awt.Robot
import java.io.File
import javax.imageio.ImageIO
import javax.swing.SwingUtilities
import kotlin.system.exitProcess

/**
 * Documentation helper: opens the app on a real (virtual) display and writes a screenshot.
 * Run through `xvfb-run -a ./gradlew :desktop:screenshot`. Not part of the shipped app.
 */
fun main(args: Array<String>) {
    val out = File(args.firstOrNull() ?: "app.png")
    val tutor: (Report) -> TutorReply = { tutorFor(it) }
    var frame: ConceptForgeFrame? = null
    SwingUtilities.invokeAndWait { frame = ConceptForgeFrame(tutor).also { it.isVisible = true } }
    Thread.sleep(1500)
    val f = requireNotNull(frame)
    val image = Robot().createScreenCapture(f.bounds)
    out.absoluteFile.parentFile?.mkdirs()
    ImageIO.write(image, "png", out)
    SwingUtilities.invokeAndWait { f.dispose() }
    println("wrote ${out.absolutePath} (${image.width}x${image.height})")
    exitProcess(0)
}
