// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import kotlin.math.sqrt

data class BenchmarkResult(val iterations: Int, val elapsedMs: Long, val operationsPerSecond: Long, val checksum: Double)

object CpuBenchmark {
    fun run(iterations: Int = 400_000): BenchmarkResult {
        require(iterations in 10_000..2_000_000) { "Iterations must be between 10,000 and 2,000,000." }
        var checksum = 0.0
        val start = System.nanoTime()
        for (i in 1..iterations) {
            checksum += sqrt((i % 10_000 + 1).toDouble())
        }
        val elapsedMs = ((System.nanoTime() - start) / 1_000_000).coerceAtLeast(1)
        return BenchmarkResult(iterations, elapsedMs, iterations * 1_000L / elapsedMs, checksum)
    }
}
