package com.conceptforge

import kotlinx.serialization.Serializable
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.nio.file.Files
import java.nio.file.Path

@Serializable
data class SavedAnswer(val questionId: String, val misconception: String, val optionId: String)

@Serializable
data class SavedTransition(
    val misconception: String,
    val previous: String,
    val next: String,
    val questionIds: List<String>,
    val rule: String,
    val reason: String,
    val timestamp: Long,
)

/** On-disk progress. Enums are stored by name so the format stays readable and stable. */
@Serializable
data class ProgressState(
    val version: Int = CURRENT_VERSION,
    val answers: List<SavedAnswer> = emptyList(),
    val studied: List<String> = emptyList(),
    val transitions: List<SavedTransition> = emptyList(),
) {
    companion object { const val CURRENT_VERSION = 1 }
}

/** Saves and restores [Diagnostics] state as JSON. Pure file I/O; no Android or PICO dependency. */
object ProgressStore {
    private val json = Json { prettyPrint = true; ignoreUnknownKeys = true; encodeDefaults = true }

    fun encode(state: ProgressState): String = json.encodeToString(state)
    fun decode(text: String): ProgressState = json.decodeFromString(text)

    fun save(state: ProgressState, path: Path) {
        path.toAbsolutePath().parent?.let { Files.createDirectories(it) }
        Files.writeString(path, encode(state))
    }

    fun load(path: Path): ProgressState = decode(Files.readString(path))

    fun save(diagnostics: Diagnostics, path: Path) = save(diagnostics.snapshot(), path)

    fun loadInto(path: Path, clock: () -> Long = System::currentTimeMillis): Diagnostics =
        Diagnostics.restore(load(path), clock)
}
