package com.conceptforge.desktop

import com.conceptforge.Diagnostics
import com.conceptforge.InputAction
import com.conceptforge.OpenAiCompatibleTutor
import com.conceptforge.Phase
import com.conceptforge.ProgressStore
import com.conceptforge.QuizController
import com.conceptforge.Report
import com.conceptforge.Status
import com.conceptforge.TutorConfig
import com.conceptforge.TutorReply
import com.conceptforge.Visualizations
import com.conceptforge.feedback
import com.conceptforge.gradientDescent
import com.conceptforge.train
import com.conceptforge.tutorFor
import java.awt.BorderLayout
import java.awt.Color
import java.awt.Dimension
import java.awt.FlowLayout
import java.awt.Font
import java.awt.Graphics
import java.awt.Graphics2D
import java.awt.GridLayout
import java.awt.event.KeyEvent
import java.awt.event.WindowAdapter
import java.awt.event.WindowEvent
import java.nio.file.Files
import java.nio.file.Path
import javax.swing.AbstractAction
import javax.swing.BorderFactory
import javax.swing.BoxLayout
import javax.swing.ButtonGroup
import javax.swing.JButton
import javax.swing.JComponent
import javax.swing.JFrame
import javax.swing.JLabel
import javax.swing.JPanel
import javax.swing.JProgressBar
import javax.swing.JRadioButton
import javax.swing.JScrollPane
import javax.swing.JTextArea
import javax.swing.KeyStroke
import javax.swing.SwingUtilities
import javax.swing.border.EmptyBorder

fun main() {
    val model = TutorConfig.fromEnv()?.let { OpenAiCompatibleTutor(it) }
    val tutor: (Report) -> TutorReply = { report -> tutorFor(report, model) }
    SwingUtilities.invokeLater { ConceptForgeFrame(tutor).isVisible = true }
}

class ConceptForgeFrame(private val tutor: (Report) -> TutorReply) : JFrame("ConceptForge") {
    private val progressFile: Path = Path.of(System.getProperty("user.home"), ".conceptforge", "progress.json")
    private var controller = QuizController(Diagnostics(), tutor = tutor)

    private val titleLabel = JLabel()
    private val progressBar = JProgressBar(0, 100)
    private val promptArea = JTextArea().apply { isEditable = false; lineWrap = true; wrapStyleWord = true; font = font.deriveFont(Font.BOLD, 16f) }
    private val optionsPanel = JPanel()
    private val messageArea = JTextArea().apply { isEditable = false; lineWrap = true; wrapStyleWord = true }
    private val tutorArea = JTextArea().apply { isEditable = false; lineWrap = true; wrapStyleWord = true; foreground = Color(0x225522) }
    private val actionButton = JButton()
    private val statusLabel = JLabel(" ")
    private val chartsPanel = ChartsPanel()
    private val contentPanel = JPanel()
    private val messageScroll = JScrollPane(messageArea)
    private val tutorScroll = JScrollPane(tutorArea)

    init {
        defaultCloseOperation = DO_NOTHING_ON_CLOSE
        addWindowListener(object : WindowAdapter() {
            override fun windowClosing(e: WindowEvent) {
                saveProgress(announce = false)
                dispose()
            }
        })
        layout = BorderLayout()
        add(buildHeader(), BorderLayout.NORTH)
        add(buildCentre(), BorderLayout.CENTER)
        add(buildFooter(), BorderLayout.SOUTH)
        installKeyBindings()
        if (Files.exists(progressFile)) runCatching { loadProgress(announce = false) }
        refresh()
        pack()
        setSize(Dimension(1120, 680))
        setLocationRelativeTo(null)
    }

    private fun buildHeader(): JPanel = JPanel(BorderLayout()).apply {
        border = EmptyBorder(10, 14, 6, 14)
        titleLabel.font = titleLabel.font.deriveFont(Font.BOLD, 18f)
        add(titleLabel, BorderLayout.WEST)
        progressBar.isStringPainted = true
        progressBar.preferredSize = Dimension(240, 18)
        add(progressBar, BorderLayout.EAST)
    }

    private fun buildCentre(): JPanel = JPanel(GridLayout(1, 2, 12, 0)).apply {
        border = EmptyBorder(4, 14, 4, 14)
        promptArea.rows = 2
        promptArea.border = EmptyBorder(4, 2, 8, 2)
        contentPanel.layout = BoxLayout(contentPanel, BoxLayout.Y_AXIS)
        optionsPanel.layout = BoxLayout(optionsPanel, BoxLayout.Y_AXIS)
        messageScroll.preferredSize = Dimension(400, 90)
        tutorScroll.preferredSize = Dimension(400, 120)
        actionButton.addActionListener { primaryAction() }

        val quiz = JPanel(BorderLayout())
        quiz.add(promptArea, BorderLayout.NORTH)
        quiz.add(contentPanel, BorderLayout.CENTER)
        quiz.add(actionButton, BorderLayout.SOUTH)
        add(quiz)
        add(chartsPanel)
    }

    private fun buildFooter(): JPanel = JPanel(BorderLayout()).apply {
        border = EmptyBorder(4, 14, 10, 14)
        add(statusLabel, BorderLayout.WEST)
        val buttons = JPanel(FlowLayout(FlowLayout.RIGHT))
        buttons.add(JButton("Save progress").apply { addActionListener { saveProgress(true) } })
        buttons.add(JButton("Load progress").apply { addActionListener { loadProgress(true) } })
        buttons.add(JButton("Restart").apply { addActionListener { restart() } })
        add(buttons, BorderLayout.EAST)
    }

    private fun installKeyBindings() {
        bind("UP", "move-up") { controller.handle(InputAction.MOVE_UP); refresh() }
        bind("DOWN", "move-down") { controller.handle(InputAction.MOVE_DOWN); refresh() }
        bind("ENTER", "confirm") { primaryAction() }
        bind("SPACE", "confirm-space") { primaryAction() }
        bind("RIGHT", "next") { if (controller.view().phase == Phase.REVIEW) { controller.handle(InputAction.NEXT); refresh() } }
        bind("S", "save") { saveProgress(true) }
        bind("L", "load") { loadProgress(true) }
    }

    private fun bind(key: String, name: String, action: () -> Unit) {
        rootPane.getInputMap(JComponent.WHEN_IN_FOCUSED_WINDOW).put(KeyStroke.getKeyStroke(key), name)
        rootPane.actionMap.put(name, object : AbstractAction() {
            override fun actionPerformed(e: java.awt.event.ActionEvent) = action()
        })
    }

    private fun primaryAction() {
        when (controller.view().phase) {
            Phase.ASKING -> controller.handle(InputAction.CONFIRM)
            Phase.REVIEW -> controller.handle(InputAction.NEXT)
            Phase.REMEDIATION -> controller.handle(InputAction.CONFIRM)
            Phase.DONE -> restart()
        }
        refresh()
    }

    private fun restart() {
        controller = QuizController(Diagnostics(), tutor = tutor)
        statusLabel.text = "Started a new session."
        refresh()
    }

    private fun refresh() {
        val view = controller.view()
        titleLabel.text = "ConceptForge - ${view.category?.id ?: "done"}"
        progressBar.value = (view.progress * 100).toInt()
        progressBar.string = "${view.categoryIndex}/${view.categoryCount} categories"

        promptArea.text = when (view.phase) {
            Phase.ASKING -> "Round ${view.round}: ${view.question?.prompt.orEmpty()}"
            Phase.REVIEW -> "Review for ${view.category?.id}"
            Phase.REMEDIATION -> "Study this, then reassess"
            Phase.DONE -> "All categories complete."
        }

        optionsPanel.removeAll()
        messageArea.text = ""
        tutorArea.text = ""
        when (view.phase) {
            Phase.ASKING -> {
                val group = ButtonGroup()
                view.question?.options?.forEachIndexed { i, option ->
                    val radio = JRadioButton("${option.id}) ${option.text}").apply {
                        isSelected = i == view.selectedIndex
                        alignmentX = 0f
                        addActionListener { controller.select(i); refresh() }
                    }
                    group.add(radio)
                    optionsPanel.add(radio)
                }
                actionButton.text = "Confirm answer (Enter)"
            }
            Phase.REVIEW -> {
                messageArea.text = buildString {
                    appendLine(view.message.orEmpty())
                    view.status?.let { appendLine("Status: $it") }
                }
                tutorArea.text = view.tutor?.let { renderTutor(it) }.orEmpty()
                actionButton.text = if (view.remediation != null) "Study this topic (Enter)" else "Continue (Enter)"
            }
            Phase.REMEDIATION -> {
                messageArea.text = view.remediation.orEmpty()
                tutorArea.text = view.tutor?.let { renderTutor(it) }.orEmpty()
                actionButton.text = "I have studied - reassess (Enter)"
            }
            Phase.DONE -> {
                messageArea.text = "Progress saved to $progressFile"
                actionButton.text = "Restart (Enter)"
            }
        }

        contentPanel.removeAll()
        if (optionsPanel.componentCount > 0) contentPanel.add(optionsPanel)
        if (messageArea.text.isNotBlank()) contentPanel.add(messageScroll)
        if (tutorArea.text.isNotBlank()) contentPanel.add(tutorScroll)
        contentPanel.revalidate()
        contentPanel.repaint()
        messageArea.caretPosition = 0
        tutorArea.caretPosition = 0
    }

    private fun renderTutor(reply: TutorReply): String = when (reply) {
        is TutorReply.Grounded -> "${reply.text}\nSource: ${reply.sourceId} - ${reply.url}"
        is TutorReply.Abstain -> "Tutor abstained: ${reply.reason}"
    }

    private fun saveProgress(announce: Boolean) {
        runCatching { ProgressStore.save(controller.diagnostics, progressFile) }
            .onSuccess { if (announce) statusLabel.text = "Saved to $progressFile" }
            .onFailure { if (announce) statusLabel.text = "Save failed: ${it.message}" }
    }

    private fun loadProgress(announce: Boolean) {
        runCatching { ProgressStore.loadInto(progressFile) }
            .onSuccess { controller = QuizController(it, tutor = tutor); if (announce) statusLabel.text = "Loaded $progressFile"; refresh() }
            .onFailure { if (announce) statusLabel.text = "Load failed: ${it.message}" }
    }
}

/** Regression scatter and gradient-descent loss path drawn with Java2D. */
class ChartsPanel : JPanel() {
    private val xs = listOf(1.0, 2.0, 3.0, 4.0, 5.0)
    private val ys = listOf(3.0, 5.0, 7.0, 9.0, 11.0)
    private val fit = train(xs, ys, 0.05).history.last()
    private val data = Visualizations.dataPoints(xs, ys)
    private val line = Visualizations.regressionLine(fit.w, fit.b, 1.0, 5.0)
    private val loss = { t: Double -> (t - 3) * (t - 3) }
    private val run = gradientDescent(0.0, 0.1, loss, { 2 * (it - 3) })
    private val curve = Visualizations.lossCurve(loss, -1.0, 7.0)
    private val path = Visualizations.descentPath(run)

    init {
        preferredSize = Dimension(560, 520)
        background = Color.WHITE
        border = BorderFactory.createEmptyBorder(4, 4, 4, 4)
    }

    override fun paintComponent(g: Graphics) {
        super.paintComponent(g)
        val g2 = g.create() as Graphics2D
        val half = height / 2
        Charts.drawScatter(g2, width, half, data, line, "Regression fit: y = %.2fx + %.2f".format(fit.w, fit.b))
        g2.translate(0, half)
        Charts.drawLoss(g2, width, height - half, curve, path, "Gradient descent (rate 0.1): loss %.4f".format(run.steps.last().loss))
        g2.dispose()
    }
}
