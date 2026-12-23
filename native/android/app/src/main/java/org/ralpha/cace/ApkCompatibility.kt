// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

enum class CompatibilityState { COMPATIBLE, INCOMPATIBLE, UNKNOWN, NOT_APPLICABLE }

fun evaluateMinSdkCompatibility(minSdk: Int?, deviceSdk: Int): CompatibilityState =
    when {
        minSdk == null || minSdk <= 0 || deviceSdk <= 0 -> CompatibilityState.UNKNOWN
        minSdk <= deviceSdk -> CompatibilityState.COMPATIBLE
        else -> CompatibilityState.INCOMPATIBLE
    }

fun evaluateAbiCompatibility(
    nativeAbis: Set<String>?,
    supportedAbis: Set<String>
): CompatibilityState = when {
    nativeAbis == null -> CompatibilityState.UNKNOWN
    nativeAbis.isEmpty() -> CompatibilityState.NOT_APPLICABLE
    nativeAbis.any { it in supportedAbis } -> CompatibilityState.COMPATIBLE
    else -> CompatibilityState.INCOMPATIBLE
}
