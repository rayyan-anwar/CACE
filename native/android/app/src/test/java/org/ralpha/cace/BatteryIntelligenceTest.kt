// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class BatteryIntelligenceTest {
    @Test fun acceptsZeroAndNegativeCurrentButRejectsUnavailableSentinels() {
        assertEquals(0L, usableBatteryProperty(0L))
        assertEquals(-500_000L, usableBatteryProperty(-500_000L))
        assertNull(usableBatteryProperty(Int.MIN_VALUE.toLong()))
        assertNull(usableBatteryProperty(Long.MIN_VALUE))
    }

    @Test fun computesDegradationOnlyWhenBothCapacitiesExist() {
        val measured = BatteryIntelligence(80, "Discharging", false, 32.0, 3900, "Good", -450.0, 3200.0,
            cycleCount = 300, designCapacityMah = 4000.0, fullChargeCapacityMah = 3200.0)
        assertEquals(20.0, measured.degradationPercent!!, 0.001)
        assertEquals(80.0, measured.healthPercent!!, 0.001)
    }

    @Test fun doesNotInventHealthWhenCapacityIsUnavailable() {
        val unknown = BatteryIntelligence(80, "Discharging", false, null, null, "Unknown", null, null)
        assertNull(unknown.degradationPercent)
        assertNull(unknown.healthPercent)
    }

    @Test fun zeroOrNegativeFullCapacityRemainsUnavailable() {
        val zero = BatteryIntelligence(80, "Discharging", false, null, null, "Unknown", null, null,
            designCapacityMah = 4000.0, fullChargeCapacityMah = 0.0)
        val negative = zero.copy(fullChargeCapacityMah = -1.0)
        assertNull(zero.degradationPercent)
        assertNull(zero.healthPercent)
        assertNull(negative.degradationPercent)
    }

    @Test fun avoidsDuplicateWarmChargingWarningAtHighTemperature() {
        val hotAndCharging = BatteryIntelligence(60, "Charging", true, 48.0, 3900, "Good", 500.0, 3000.0)
        val recommendations = hotAndCharging.recommendations()
        assertTrue(recommendations.any { it.contains("temperature is elevated", ignoreCase = true) })
        assertFalse(recommendations.any { it.contains("Charging while warm", ignoreCase = true) })
    }

    @Test fun warnsOnHighTemperatureAndLowBattery() {
        val hot = BatteryIntelligence(10, "Discharging", false, 47.0, 3800, "Good", -500.0, null)
        val recommendations = hot.recommendations()
        assertTrue(recommendations.any { it.contains("temperature", ignoreCase = true) })
        assertTrue(recommendations.any { it.contains("low", ignoreCase = true) })
    }
}
