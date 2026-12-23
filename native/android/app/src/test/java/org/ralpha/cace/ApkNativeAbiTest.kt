// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ApkNativeAbiTest {
    @Test fun recognizesOnlyKnownAndroidNativeLibraryPaths() {
        assertEquals("arm64-v8a", nativeAbiFromZipEntry("lib/arm64-v8a/libsample.so"))
        assertEquals("x86_64", nativeAbiFromZipEntry("lib/x86_64/libsample.so"))
        assertNull(nativeAbiFromZipEntry("assets/arm64-v8a/libsample.so"))
        assertNull(nativeAbiFromZipEntry("lib/not-a-real-abi/libsample.so"))
        assertNull(nativeAbiFromZipEntry("lib/arm64-v8a/readme.txt"))
        assertNull(nativeAbiFromZipEntry("lib/arm64-v8a/"))
    }
}
