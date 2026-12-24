package org.ralpha.cace

import org.junit.Assert.assertEquals
import org.junit.Test

class ApkCompatibilityTest {
    @Test fun checksMinimumAndroidVersion() {
        assertEquals(CompatibilityState.COMPATIBLE, evaluateMinSdkCompatibility(26, 35))
        assertEquals(CompatibilityState.INCOMPATIBLE, evaluateMinSdkCompatibility(36, 35))
        assertEquals(CompatibilityState.UNKNOWN, evaluateMinSdkCompatibility(null, 35))
    }

    @Test fun checksNativeAbiWithoutInventingMissingInformation() {
        assertEquals(
            CompatibilityState.COMPATIBLE,
            evaluateAbiCompatibility(setOf("arm64-v8a", "armeabi-v7a"), setOf("arm64-v8a"))
        )
        assertEquals(
            CompatibilityState.INCOMPATIBLE,
            evaluateAbiCompatibility(setOf("x86"), setOf("arm64-v8a"))
        )
        assertEquals(
            CompatibilityState.NOT_APPLICABLE,
            evaluateAbiCompatibility(emptySet(), setOf("arm64-v8a"))
        )
        assertEquals(
            CompatibilityState.UNKNOWN,
            evaluateAbiCompatibility(null, setOf("arm64-v8a"))
        )
    }
}
