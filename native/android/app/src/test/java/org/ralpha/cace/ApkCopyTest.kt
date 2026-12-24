// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.IOException
import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test

class ApkCopyTest {
    @Test fun copiesWithinLimit() {
        val input = ByteArrayInputStream(byteArrayOf(1, 2, 3))
        val output = ByteArrayOutputStream()
        assertEquals(3L, copyApkBounded(input, output, 3))
        assertEquals(listOf<Byte>(1, 2, 3), output.toByteArray().toList())
    }

    @Test fun rejectsOversizedInputBeforeWritingExcessBytes() {
        val output = ByteArrayOutputStream()
        assertThrows(IOException::class.java) {
            copyApkBounded(ByteArrayInputStream(byteArrayOf(1, 2, 3, 4)), output, 3)
        }
        assertEquals(listOf<Byte>(1, 2, 3), output.toByteArray().toList())
    }

    @Test(expected = IllegalArgumentException::class)
    fun rejectsInvalidLimit() {
        copyApkBounded(ByteArrayInputStream(byteArrayOf(1)), ByteArrayOutputStream(), 0)
    }
}
