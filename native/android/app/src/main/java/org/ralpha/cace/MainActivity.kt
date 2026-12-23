// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { Surface(Modifier.fillMaxSize()) { CaceHome() } } }
    }
}

@Composable
private fun CaceHome() {
    val context = LocalContext.current
    var snapshot by remember { mutableStateOf(DeviceSnapshot.collect(context)) }
    var battery by remember { mutableStateOf(BatteryIntelligence.collect(context)) }
    var benchmark by remember { mutableStateOf<BenchmarkResult?>(null) }
    var apkReport by remember { mutableStateOf<ApkReport?>(null) }
    var message by remember { mutableStateOf("All analysis stays on this device.") }
    var busy by remember { mutableStateOf(false) }

    val apkPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri == null) return@rememberLauncherForActivityResult
        busy = true
        message = "Inspecting APK metadata…"
        val resolver = context.contentResolver
        CoroutineScope(Dispatchers.IO).launch {
            val result = runCatching {
                val file = File.createTempFile("cace-apk-", ".apk", context.cacheDir)
                try {
                    resolver.openInputStream(uri)?.use { input ->
                        file.outputStream().use { output -> input.copyTo(output) }
                    } ?: error("The selected file could not be opened.")
                    ApkInspector.inspect(context, file) ?: error("Android could not read this APK manifest.")
                } finally {
                    file.delete()
                }
            }
            withContext(Dispatchers.Main) {
                apkReport = result.getOrNull()
                message = result.exceptionOrNull()?.message ?: "APK metadata inspection complete."
                busy = false
            }
        }
    }

    Column(
        modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("CACE", style = MaterialTheme.typography.headlineLarge)
        Text("Compute Analysis & Evaluation", style = MaterialTheme.typography.titleMedium)
        Text("Android device diagnostics • local CPU benchmark • APK metadata")
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("${snapshot.manufacturer} ${snapshot.model}", style = MaterialTheme.typography.titleLarge)
                Text("Android ${snapshot.androidVersion} (API ${snapshot.sdk})")
                Text("CPU logical cores: ${snapshot.cpuCores}")
                Text("RAM: ${formatBytes(snapshot.availableRamBytes)} available / ${formatBytes(snapshot.totalRamBytes)}")
                Text("App-accessible storage: ${formatBytes(snapshot.freeStorageBytes)} free / ${formatBytes(snapshot.totalStorageBytes)}")
                Text("Battery: ${battery.levelPercent?.let { "$it%" } ?: "Unavailable"}")
                OutlinedButton(onClick = { snapshot = DeviceSnapshot.collect(context); battery = BatteryIntelligence.collect(context) }) { Text("Refresh device data") }
            }
        }
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("Battery Intelligence", style = MaterialTheme.typography.titleLarge)
                Text("Charging: ${battery.chargingStatus} · ${battery.healthStatus}")
                Text("Temperature: ${battery.temperatureC?.let { String.format("%.1f °C", it) } ?: "Unavailable"}")
                Text("Voltage: ${battery.voltageMv?.let { "$it mV" } ?: "Unavailable"}")
                Text("Current: ${battery.currentMa?.let { String.format("%.0f mA", it) } ?: "Unavailable"}")
                Text("Charge counter: ${battery.chargeCounterMah?.let { String.format("%.0f mAh", it) } ?: "Unavailable"}")
                Text("Cycle count and battery capacity health: unavailable unless the device exposes supported capacity data.")
                battery.recommendations().forEach { Text("• $it", style = MaterialTheme.typography.bodySmall) }
            }
        }
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("CPU benchmark", style = MaterialTheme.typography.titleLarge)
                Text(benchmark?.let { "${it.operationsPerSecond} operations/s • ${it.elapsedMs} ms • checksum ${"%.2f".format(it.checksum)}" } ?: "Run a bounded local CPU workload. Results vary by device temperature and background activity.")
                Button(enabled = !busy, onClick = {
                    busy = true
                    CoroutineScope(Dispatchers.IO).launch {
                        val result = runCatching { CpuBenchmark.run() }
                        withContext(Dispatchers.Main) {
                            benchmark = result.getOrNull()
                            message = result.exceptionOrNull()?.message ?: "Benchmark complete."
                            busy = false
                        }
                    }
                }) { Text(if (busy) "Working…" else "Run CPU benchmark") }
            }
        }
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("APK inspection", style = MaterialTheme.typography.titleLarge)
                Text("Choose an APK to read its package name, version, SDK declarations and requested permissions. CACE will not install or run it.")
                Button(enabled = !busy, onClick = { apkPicker.launch(arrayOf("application/vnd.android.package-archive", "application/octet-stream")) }) { Text("Select APK") }
                apkReport?.let { Text(it.asReport()) }
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(onClick = {
                val report = buildString {
                    append(snapshot.asReport())
                    appendLine().appendLine("Battery Intelligence:")
                    append(battery.asJson().toString(2))
                    benchmark?.let { appendLine().appendLine("CPU benchmark: ${it.operationsPerSecond} operations/s; ${it.elapsedMs} ms") }
                    apkReport?.let { appendLine().appendLine(it.asReport()) }
                }
                context.startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).apply {
                    type = "text/plain"
                    putExtra(Intent.EXTRA_SUBJECT, "CACE Android report")
                    putExtra(Intent.EXTRA_TEXT, report + "\n\nPortable JSON report (schema 1.2):\n" + snapshot.asJson(benchmark))
                }, "Share CACE report"))
            }) { Text("Share report") }
        }
        Text(message, style = MaterialTheme.typography.bodySmall)
        Text("Privacy: no account, analytics SDK, background upload, or special permission is required.", style = MaterialTheme.typography.bodySmall)
        Text("A benchmark is a short workload sample, not a guarantee of real-world performance.", style = MaterialTheme.typography.bodySmall)
    }
}
