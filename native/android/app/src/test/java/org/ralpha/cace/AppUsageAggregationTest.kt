package org.ralpha.cace

import org.junit.Assert.assertEquals
import org.junit.Test

class AppUsageAggregationTest {
    @Test
    fun aggregatesAndFiltersUsageRecords() {
        val result = aggregateForegroundUsage(
            listOf(
                "com.example.reader" to 60_000L,
                "com.example.reader" to 120_000L,
                "com.example.video" to 90_000L,
                "org.ralpha.cace" to 900_000L,
                "com.example.zero" to 0L,
                "" to 10L
            ),
            ownPackage = "org.ralpha.cace"
        )
        assertEquals(
            listOf(
                AppUsageRecord("com.example.reader", 180_000L),
                AppUsageRecord("com.example.video", 90_000L)
            ),
            result
        )
    }

    @Test(expected = IllegalArgumentException::class)
    fun rejectsNonPositiveResultLimit() {
        aggregateForegroundUsage(emptyList(), "org.ralpha.cace", limit = 0)
    }
}
