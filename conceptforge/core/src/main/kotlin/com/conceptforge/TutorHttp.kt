package com.conceptforge

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.addJsonObject
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import kotlinx.serialization.json.put
import kotlinx.serialization.json.putJsonArray
import java.net.URI
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse
import java.time.Duration

/** Result of an HTTP POST. Status is the HTTP code, body is the raw response text. */
data class HttpResult(val status: Int, val body: String)

/** Swappable transport so the tutor can be tested without a network or real credentials. */
fun interface HttpTransport {
    fun post(url: String, headers: Map<String, String>, body: String): HttpResult
}

class JavaHttpTransport(
    private val client: HttpClient = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build(),
) : HttpTransport {
    override fun post(url: String, headers: Map<String, String>, body: String): HttpResult {
        val builder = HttpRequest.newBuilder(URI.create(url))
            .timeout(Duration.ofSeconds(30))
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofString(body))
        headers.forEach { (k, v) -> builder.header(k, v) }
        val response = client.send(builder.build(), HttpResponse.BodyHandlers.ofString())
        return HttpResult(response.statusCode(), response.body())
    }
}

/** Credentials for an OpenAI-compatible chat endpoint. Read from environment variables. */
data class TutorConfig(val endpoint: String, val apiKey: String, val model: String) {
    companion object {
        const val ENV_ENDPOINT = "CONCEPTFORGE_TUTOR_ENDPOINT"
        const val ENV_API_KEY = "CONCEPTFORGE_TUTOR_API_KEY"
        const val ENV_MODEL = "CONCEPTFORGE_TUTOR_MODEL"

        /** Returns null when no endpoint or key is configured, so the app stays offline by default. */
        fun fromEnv(env: Map<String, String> = System.getenv()): TutorConfig? {
            val endpoint = env[ENV_ENDPOINT]?.takeIf { it.isNotBlank() } ?: return null
            val key = env[ENV_API_KEY]?.takeIf { it.isNotBlank() } ?: return null
            val model = env[ENV_MODEL]?.takeIf { it.isNotBlank() } ?: "gpt-4o-mini"
            return TutorConfig(endpoint, key, model)
        }
    }
}

/**
 * Calls an OpenAI-compatible chat-completions endpoint. A reply is only returned when it cites the
 * supplied source ID; otherwise the caller falls back to the offline note. This keeps the grounding
 * guarantee even when a model is used.
 */
class OpenAiCompatibleTutor(
    private val config: TutorConfig,
    private val transport: HttpTransport = JavaHttpTransport(),
) : ExplanationModel {
    private val json = Json { ignoreUnknownKeys = true }

    override fun explain(prompt: String, source: Source): Pair<String, String>? {
        val result = runCatching {
            transport.post(config.endpoint, mapOf("Authorization" to "Bearer ${config.apiKey}"), buildRequest(prompt, source))
        }.getOrNull() ?: return null
        if (result.status !in 200..299) return null
        val content = extractContent(result.body)?.trim() ?: return null
        if (content.isEmpty()) return null
        return if (content.contains("SOURCE: ${source.id}")) content to source.id else null
    }

    private fun buildRequest(prompt: String, source: Source): String {
        val system = "You are a concise tutor for linear regression and gradient descent. " +
            "Answer using ONLY the supplied source. If the source is insufficient, say so. " +
            "End with a final line exactly: SOURCE: ${source.id}"
        val user = "Source id: ${source.id}\nTitle: ${source.title}\nPublisher: ${source.publisher}\n" +
            "Note: ${source.note}\n\nLearner evidence: $prompt"
        val root = buildJsonObject {
            put("model", config.model)
            put("temperature", 0.2)
            putJsonArray("messages") {
                addJsonObject { put("role", "system"); put("content", system) }
                addJsonObject { put("role", "user"); put("content", user) }
            }
        }
        return root.toString()
    }

    private fun extractContent(body: String): String? = runCatching {
        json.parseToJsonElement(body).jsonObject["choices"]?.jsonArray?.firstOrNull()?.jsonObject
            ?.get("message")?.jsonObject?.get("content")?.jsonPrimitive?.content
    }.getOrNull()
}
