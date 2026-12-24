// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.BatteryManager
import android.os.Build
import org.json.JSONObject

/**
 * Android returns Integer.MIN_VALUE when a battery property is unavailable.
 * Zero is valid for current/charge readings, and negative current is valid discharge.
 */
internal fun usableBatteryProperty(value: Long): Long? =
    value.takeUnless { it == Long.MIN_VALUE || it == Int.MIN_VALUE.toLong() }

/**
 * Best-effort battery snapshot from public Android APIs.
 * Unsupported values stay null; this class does not poll or run in the background.
 */
data class BatteryIntelligence(
    val levelPercent: Int?,
    val chargingStatus: String,
    val pluggedIn: Boolean?,
    val temperatureC: Double?,
    val voltageMv: Int?,
    val healthStatus: String,
    val currentMa: Double?,
    val chargeCounterMah: Double?,
    val cycleCount: Int? = null,
    val designCapacityMah: Double? = null,
    val fullChargeCapacityMah: Double? = null
) {
    val degradationPercent: Double?
        get() {
            val design = designCapacityMah ?: return null
            val full = fullChargeCapacityMah ?: return null
            if (design <= 0 || full <= 0) return null
            return ((design - full) / design * 100.0).coerceIn(0.0, 100.0)
        }

    val healthPercent: Double?
        get() = degradationPercent?.let { 100.0 - it }

    fun recommendations(): List<String> {
        val wearPercent = degradationPercent
        return buildList {
            if (temperatureC != null && temperatureC >= 50.0)
                add("Battery temperature is high. Disconnect charging if safe and stop heavy use.")
            else if (temperatureC != null && temperatureC >= 45.0)
                add("Battery temperature is elevated. Pause demanding workloads and let the device cool.")
            if (wearPercent != null && wearPercent >= 20.0)
                add("Measured capacity indicates notable battery wear. Consider a service assessment.")
            if (levelPercent != null && levelPercent <= 15 && pluggedIn == false)
                add("Battery is low. Enable the device's built-in battery saver if needed.")
            if (currentMa != null && currentMa < 0)
                add("The device reports battery discharge current. Check high-use apps in Android Settings.")
            if (isCharging(chargingStatus) && temperatureC != null &&
                temperatureC >= 40.0 && temperatureC < 45.0)
                add("Charging while warm. Reduce workload and avoid covering the device.")
        }
    }

    fun asJson(): JSONObject = JSONObject()
        .put("level_percent", levelPercent ?: JSONObject.NULL)
        .put("charging_status", chargingStatus)
        .put("plugged_in", pluggedIn ?: JSONObject.NULL)
        .put("temperature_c", temperatureC ?: JSONObject.NULL)
        .put("voltage_mv", voltageMv ?: JSONObject.NULL)
        .put("health_status", healthStatus)
        .put("current_ma", currentMa ?: JSONObject.NULL)
        .put("charge_counter_mah", chargeCounterMah ?: JSONObject.NULL)
        .put("cycle_count", cycleCount ?: JSONObject.NULL)
        .put("design_capacity_mah", designCapacityMah ?: JSONObject.NULL)
        .put("full_charge_capacity_mah", fullChargeCapacityMah ?: JSONObject.NULL)
        .put("degradation_percent", degradationPercent ?: JSONObject.NULL)
        .put("data_scope", "best_effort_public_android_apis")

    companion object {
        private fun isCharging(status: String) = status == "Charging" || status == "Full"

        fun collect(context: Context): BatteryIntelligence {
            val intent = context.registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
            val level = intent?.getIntExtra(BatteryManager.EXTRA_LEVEL, -1) ?: -1
            val scale = intent?.getIntExtra(BatteryManager.EXTRA_SCALE, -1) ?: -1
            val percent = if (level >= 0 && scale > 0) (level * 100 / scale) else null
            val status = when (intent?.getIntExtra(BatteryManager.EXTRA_STATUS, -1)) {
                BatteryManager.BATTERY_STATUS_CHARGING -> "Charging"
                BatteryManager.BATTERY_STATUS_DISCHARGING -> "Discharging"
                BatteryManager.BATTERY_STATUS_FULL -> "Full"
                BatteryManager.BATTERY_STATUS_NOT_CHARGING -> "Not charging"
                else -> "Unknown"
            }
            val plugged = intent?.getIntExtra(BatteryManager.EXTRA_PLUGGED, -1)?.let {
                when {
                    it < 0 -> null
                    it == 0 -> false
                    else -> true
                }
            }
            val tempRaw = intent?.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, -1) ?: -1
            val voltage = intent?.getIntExtra(BatteryManager.EXTRA_VOLTAGE, -1) ?: -1
            val health = when (intent?.getIntExtra(BatteryManager.EXTRA_HEALTH, -1)) {
                BatteryManager.BATTERY_HEALTH_GOOD -> "Good"
                BatteryManager.BATTERY_HEALTH_OVERHEAT -> "Overheat"
                BatteryManager.BATTERY_HEALTH_DEAD -> "Dead"
                BatteryManager.BATTERY_HEALTH_OVER_VOLTAGE -> "Over-voltage"
                BatteryManager.BATTERY_HEALTH_COLD -> "Cold"
                BatteryManager.BATTERY_HEALTH_UNSPECIFIED_FAILURE -> "Unspecified failure"
                else -> "Unknown"
            }
            val manager = context.getSystemService(Context.BATTERY_SERVICE) as BatteryManager
            fun property(id: Int): Long? {
                if (Build.VERSION.SDK_INT < 21) return null
                return usableBatteryProperty(manager.getLongProperty(id))?.takeIf { it >= 0L }
            }
            val currentUa = if (Build.VERSION.SDK_INT >= 21) {
                usableBatteryProperty(manager.getLongProperty(BatteryManager.BATTERY_PROPERTY_CURRENT_NOW))
            } else null
            val chargeUah = property(BatteryManager.BATTERY_PROPERTY_CHARGE_COUNTER)
            return BatteryIntelligence(
                levelPercent = percent,
                chargingStatus = status,
                pluggedIn = plugged,
                temperatureC = tempRaw.takeIf { it > 0 }?.div(10.0),
                voltageMv = voltage.takeIf { it > 0 },
                healthStatus = health,
                currentMa = currentUa?.div(1000.0),
                chargeCounterMah = chargeUah?.div(1000.0)
            )
        }
    }
}
