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

class DeclaredRequirementTest {
    @Test fun preservesUnknownAndRejectsInvalidValues() {
        assertEquals("Not supplied", evaluateDeclaredRequirement("", 8.0))
        assertEquals("Invalid requirement", evaluateDeclaredRequirement("-1", 8.0))
        assertEquals("Invalid requirement", evaluateDeclaredRequirement("NaN", 8.0))
        assertEquals("Unavailable", evaluateDeclaredRequirement("4", null))
    }

    @Test fun comparesOnlyFiniteNonNegativeDeclaredValues() {
        assertEquals("Meets declared requirement", evaluateDeclaredRequirement("4", 8.0))
        assertEquals("Below declared requirement", evaluateDeclaredRequirement("12", 8.0))
        assertEquals("Meets declared requirement", evaluateDeclaredRequirement("0", 0.0))
    }
}
