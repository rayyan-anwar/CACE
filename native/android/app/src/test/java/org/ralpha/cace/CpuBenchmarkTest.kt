// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class CpuBenchmarkTest {
    @Test fun returnsPositiveMeasurements() {
        val result = CpuBenchmark.run(10_000)
        assertEquals(10_000, result.iterations)
        assertTrue(result.elapsedMs > 0)
        assertTrue(result.operationsPerSecond > 0)
        assertTrue(result.checksum > 0.0)
    }

    @Test(expected = IllegalArgumentException::class)
    fun rejectsUnboundedInput() {
        CpuBenchmark.run(Int.MAX_VALUE)
    }
}
