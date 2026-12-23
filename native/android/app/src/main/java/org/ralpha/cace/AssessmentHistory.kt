// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.time.Instant

data class HistoryRecord(val title: String, val createdAt: String, val content: String)

object AssessmentHistory {
    private const val PREFS = "cace_local_history"
    private const val KEY_RECORDS = "records"
    private const val KEY_ENABLED = "enabled"
    private const val MAX_RECORDS = 40
    private const val MAX_RECORD_CHARS = 64 * 1024

    fun isEnabled(context: Context): Boolean =
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getBoolean(KEY_ENABLED, true)

    fun setEnabled(context: Context, enabled: Boolean) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putBoolean(KEY_ENABLED, enabled).apply()
    }

    @Synchronized
    fun export(context: Context): String = load(context).joinToString("\n\n") {
        "\${it.createdAt} • \${it.title}\n\${it.content}"
    }

    @Synchronized
    fun load(context: Context): List<HistoryRecord> {
        val raw = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY_RECORDS, "[]") ?: "[]"
        return runCatching {
            val array = JSONArray(raw)
            (0 until array.length()).mapNotNull { index ->
                val item = array.optJSONObject(index) ?: return@mapNotNull null
                val title = item.optString("title").takeIf(String::isNotBlank) ?: return@mapNotNull null
                val content = item.optString("content")
                if (content.isBlank() || content.length > MAX_RECORD_CHARS) return@mapNotNull null
                HistoryRecord(title, item.optString("created_at"), content)
            }.take(MAX_RECORDS)
        }.getOrDefault(emptyList())
    }

    @Synchronized
    fun save(context: Context, title: String, content: String) {
        if (!isEnabled(context) || title.isBlank() || content.isBlank()) return
        val records = (listOf(HistoryRecord(title.take(100), Instant.now().toString(), content.take(MAX_RECORD_CHARS))) +
            load(context)).take(MAX_RECORDS)
        val array = JSONArray()
        records.forEach { record ->
            array.put(JSONObject()
                .put("title", record.title)
                .put("created_at", record.createdAt)
                .put("content", record.content))
        }
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit().putString(KEY_RECORDS, array.toString()).commit()
    }

    @Synchronized
    fun clear(context: Context) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().remove(KEY_RECORDS).apply()
    }
}
