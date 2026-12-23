// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import android.app.AppOpsManager
import android.app.usage.UsageStatsManager
import android.content.Context
import android.os.Process

data class AppUsageRecord(val packageName: String, val foregroundMillis: Long)

fun aggregateForegroundUsage(
    records: Iterable<Pair<String, Long>>,
    ownPackage: String,
    limit: Int = 10
): List<AppUsageRecord> {
    require(limit > 0) { "Result limit must be positive." }
    return records
        .filter { (name, duration) -> name.isNotBlank() && name != ownPackage && duration > 0L }
        .groupBy({ it.first }, { it.second })
        .map { (name, durations) -> AppUsageRecord(name, durations.sum()) }
        .sortedByDescending { it.foregroundMillis }
        .take(limit)
}

object AppUsage {
    private const val WINDOW_MILLIS = 7L * 24 * 60 * 60 * 1000

    fun hasAccess(context: Context): Boolean {
        val appOps = context.getSystemService(Context.APP_OPS_SERVICE) as AppOpsManager
        return appOps.checkOpNoThrow(
            AppOpsManager.OPSTR_GET_USAGE_STATS,
            Process.myUid(),
            context.packageName
        ) == AppOpsManager.MODE_ALLOWED
    }

    fun lastSevenDays(context: Context, nowMillis: Long = System.currentTimeMillis()): List<AppUsageRecord> {
        val manager = context.getSystemService(Context.USAGE_STATS_SERVICE) as UsageStatsManager
        val stats = manager.queryUsageStats(
            UsageStatsManager.INTERVAL_DAILY,
            (nowMillis - WINDOW_MILLIS).coerceAtLeast(0L),
            nowMillis
        ).orEmpty()
        return aggregateForegroundUsage(
            stats.map { it.packageName to it.totalTimeInForeground },
            context.packageName
        )
    }
}

fun formatUsageDuration(millis: Long): String {
    val minutes = millis / 60_000L
    val hours = minutes / 60L
    val remainder = minutes % 60L
    return if (hours > 0L) "${hours}h ${remainder}m" else "${minutes}m"
}
