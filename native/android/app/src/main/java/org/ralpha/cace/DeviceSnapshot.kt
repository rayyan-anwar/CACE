// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.app.ActivityManager
import android.os.BatteryManager
import android.os.Build
import android.os.StatFs
import java.util.Locale
import org.json.JSONArray
import org.json.JSONObject
import java.time.Instant

data class DeviceSnapshot(
    val manufacturer: String,
    val model: String,
    val androidVersion: String,
    val sdk: Int,
    val cpuCores: Int,
    val totalRamBytes: Long,
    val availableRamBytes: Long,
    val totalStorageBytes: Long,
    val freeStorageBytes: Long,
    val batteryPercent: Int?
) {
    fun asReport(): String = """
        CACE Android Device Report
        Manufacturer: $manufacturer
        Model: $model
        Android: $androidVersion (API $sdk)
        CPU logical cores: $cpuCores
        RAM total: ${formatBytes(totalRamBytes)}
        RAM available: ${formatBytes(availableRamBytes)}
        Storage total: ${formatBytes(totalStorageBytes)}
        Storage free: ${formatBytes(freeStorageBytes)}
        Battery: ${batteryPercent?.let { "$it%" } ?: "Unavailable"}
        Collection: local device APIs; no upload
    """.trimIndent()

    fun asJson(benchmark: BenchmarkResult?): String {
        val device = JSONObject()
            .put("manufacturer", manufacturer)
            .put("model", model)
            .put("logical_cores", cpuCores)
            .put("ram_total_bytes", totalRamBytes)
            .put("ram_available_bytes", availableRamBytes)
            .put("storage_total_bytes", totalStorageBytes)
            .put("storage_available_bytes", freeStorageBytes)
            .put("cpu_model", JSONObject.NULL)
            .put("physical_cores", JSONObject.NULL)
            .put("gpu_name", JSONObject.NULL)
            .put("gpu_vendor", JSONObject.NULL)
            .put("gpu_backend", JSONObject.NULL)
        val capabilities = JSONObject()
            .put("cpu_benchmark", true)
            .put("gpu_benchmark", JSONObject.NULL)
            .put("cuda", JSONObject.NULL)
            .put("directml", JSONObject.NULL)
            .put("apk_metadata_inspection", true)
            .put("thermal_data", JSONObject.NULL)
        val benchmarkItems = JSONArray()
        if (benchmark != null) {
            benchmarkItems.put(JSONObject()
                .put("name", "bounded_cpu_sqrt")
                .put("status", "completed")
                .put("backend", "CPU")
                .put("duration_ms", benchmark.elapsedMs)
                .put("throughput", benchmark.operationsPerSecond)
                .put("unit", "operations_per_second")
                .put("details", JSONObject()
                    .put("iterations", benchmark.iterations)
                    .put("checksum", benchmark.checksum)))
        }
        return JSONObject()
            .put("schema", "cace.device-report")
            .put("schema_version", "1.2")
            .put("generated_at", Instant.now().toString())
            .put("source_revision", JSONObject.NULL)
            .put("platform", JSONObject()
                .put("name", "Android")
                .put("version", androidVersion)
                .put("architecture", Build.SUPPORTED_ABIS.firstOrNull() ?: JSONObject.NULL))
            .put("device", device)
            .put("capabilities", capabilities)
            .put("benchmarks", benchmarkItems)
            .put("limitations", JSONArray()
                .put("GPU and thermal telemetry are not collected by this client.")
                .put("The CPU benchmark is a short sample, not sustained performance certification."))
            .put("privacy", JSONObject()
                .put("local_only", true)
                .put("uploaded", false)
                .put("redacted", true))
            .toString(2)
    }

    companion object {
        fun collect(context: Context): DeviceSnapshot {
            val memory = ActivityManager.MemoryInfo()
            (context.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager).getMemoryInfo(memory)
            val stat = StatFs(context.filesDir.absolutePath)
            val battery = context.registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
            val level = battery?.getIntExtra(BatteryManager.EXTRA_LEVEL, -1) ?: -1
            val scale = battery?.getIntExtra(BatteryManager.EXTRA_SCALE, -1) ?: -1
            val percent = if (level >= 0 && scale > 0) (level * 100 / scale) else null
            return DeviceSnapshot(
                manufacturer = Build.MANUFACTURER.orEmpty().replaceFirstChar { if (it.isLowerCase()) it.titlecase(Locale.ROOT) else it.toString() },
                model = Build.MODEL.orEmpty(),
                androidVersion = Build.VERSION.RELEASE.orEmpty(),
                sdk = Build.VERSION.SDK_INT,
                cpuCores = Runtime.getRuntime().availableProcessors(),
                totalRamBytes = memory.totalMem,
                availableRamBytes = memory.availMem,
                totalStorageBytes = stat.totalBytes,
                freeStorageBytes = stat.availableBytes,
                batteryPercent = percent
            )
        }
    }
}

fun formatBytes(bytes: Long): String {
    if (bytes < 0) return "Unknown"
    val units = listOf("B", "KB", "MB", "GB", "TB")
    var value = bytes.toDouble()
    var unit = 0
    while (value >= 1024 && unit < units.lastIndex) { value /= 1024; unit++ }
    return String.format(Locale.ROOT, "%.1f %s", value, units[unit])
}
