// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import android.content.Intent
import android.net.Uri
import android.provider.Settings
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
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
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
    val scope = rememberCoroutineScope()
    var snapshot by remember { mutableStateOf(DeviceSnapshot.collect(context)) }
    var battery by remember { mutableStateOf(BatteryIntelligence.collect(context)) }
    var benchmark by remember { mutableStateOf<BenchmarkResult?>(null) }
    var apkReport by remember { mutableStateOf<ApkReport?>(null) }
    var message by remember { mutableStateOf("All analysis stays on this device.") }
    var busy by remember { mutableStateOf(false) }
    var history by remember { mutableStateOf(AssessmentHistory.load(context)) }
    var historyEnabled by remember { mutableStateOf(AssessmentHistory.isEnabled(context)) }
    var showClearHistory by remember { mutableStateOf(false) }
    var usageAccess by remember { mutableStateOf(AppUsage.hasAccess(context)) }
    var usageRecords by remember { mutableStateOf<List<AppUsageRecord>>(emptyList()) }
    var requirementAppName by remember { mutableStateOf("") }
    var requiredRamGiB by remember { mutableStateOf("") }
    var requiredStorageGiB by remember { mutableStateOf("") }
    var requiredCpuCores by remember { mutableStateOf("") }

    val apkPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri == null) return@rememberLauncherForActivityResult
        busy = true
        message = "Inspecting APK metadata…"
        val resolver = context.contentResolver
        scope.launch(Dispatchers.IO) {
            val result = runCatching {
                val file = File.createTempFile("cace-apk-", ".apk", context.cacheDir)
                try {
                    resolver.openInputStream(uri)?.use { input ->
                        file.outputStream().use { output -> copyApkBounded(input, output) }
                    } ?: error("The selected file could not be opened.")
                    ApkInspector.inspect(context, file) ?: error("CACE could not read this APK or it exceeds the 512 MiB inspection limit.")
                } finally {
                    file.delete()
                }
            }
            result.getOrNull()?.let { AssessmentHistory.save(context, "APK: ${it.packageName}", it.asReport()) }
            withContext(Dispatchers.Main) {
                apkReport = result.getOrNull()
                history = AssessmentHistory.load(context)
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
                Text("Battery: ${snapshot.batteryPercent?.let { "$it%" } ?: "Unavailable"}")
                OutlinedButton(onClick = {
                    val refreshedSnapshot = DeviceSnapshot.collect(context)
                    snapshot = refreshedSnapshot
                    battery = BatteryIntelligence.collect(context)
                    val reportText = refreshedSnapshot.asReport() + "\n\nBattery Intelligence:\n" + battery.asJson().toString(2)
                    scope.launch(Dispatchers.IO) {
                        AssessmentHistory.save(context, "Device snapshot", reportText)
                        val updatedHistory = AssessmentHistory.load(context)
                        withContext(Dispatchers.Main) { history = updatedHistory }
                    }
                }) { Text("Refresh device data") }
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
                    scope.launch(Dispatchers.IO) {
                        val result = runCatching { CpuBenchmark.run() }
                        result.getOrNull()?.let {
                            AssessmentHistory.save(context, "CPU benchmark", "${it.operationsPerSecond} operations/s • ${it.elapsedMs} ms • checksum ${it.checksum}")
                        }
                        withContext(Dispatchers.Main) {
                            benchmark = result.getOrNull()
                            history = AssessmentHistory.load(context)
                            message = result.exceptionOrNull()?.message ?: "Benchmark complete."
                            busy = false
                        }
                    }
                }) { Text(if (busy) "Working…" else "Run CPU benchmark") }
            }
        }
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("App requirements comparison", style = MaterialTheme.typography.titleLarge)
                Text("Enter requirements from the app publisher. CACE compares them with this device profile; this is not a performance guarantee.")
                OutlinedTextField(value = requirementAppName, onValueChange = { requirementAppName = it }, label = { Text("App name (optional)") }, singleLine = true)
                OutlinedTextField(value = requiredRamGiB, onValueChange = { requiredRamGiB = it }, label = { Text("Minimum RAM (GiB)") }, singleLine = true)
                OutlinedTextField(value = requiredStorageGiB, onValueChange = { requiredStorageGiB = it }, label = { Text("Minimum free storage (GiB)") }, singleLine = true)
                OutlinedTextField(value = requiredCpuCores, onValueChange = { requiredCpuCores = it }, label = { Text("Minimum logical CPU cores") }, singleLine = true)
                Text("RAM: ${evaluateDeclaredRequirement(requiredRamGiB, snapshot.totalRamBytes / 1_073_741_824.0)}")
                Text("Free storage: ${evaluateDeclaredRequirement(requiredStorageGiB, snapshot.freeStorageBytes / 1_073_741_824.0)}")
                Text("Logical CPU cores: ${evaluateDeclaredRequirement(requiredCpuCores, snapshot.cpuCores.toDouble())}")
                OutlinedButton(onClick = {
                    val name = requirementAppName.ifBlank { "User-supplied requirements" }
                    val summary = listOf(
                        "App: $name",
                        "RAM: ${evaluateDeclaredRequirement(requiredRamGiB, snapshot.totalRamBytes / 1_073_741_824.0)}",
                        "Free storage: ${evaluateDeclaredRequirement(requiredStorageGiB, snapshot.freeStorageBytes / 1_073_741_824.0)}",
                        "Logical CPU cores: ${evaluateDeclaredRequirement(requiredCpuCores, snapshot.cpuCores.toDouble())}",
                        "Source: user-entered requirements compared with Android device information. Not a performance guarantee."
                    ).joinToString("\n")
                    AssessmentHistory.save(context, "App compatibility: $name", summary)
                    history = AssessmentHistory.load(context)
                }) { Text("Save comparison to local history") }
            }
        }
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("App usage (optional)", style = MaterialTheme.typography.titleLarge)
                Text("With your permission, Android reports approximate foreground time for apps over the last 7 days. This does not provide per-app CPU, RAM or exact battery consumption.")
                Text(if (usageAccess) "Usage Access: enabled" else "Usage Access: not enabled")
                OutlinedButton(onClick = {
                    context.startActivity(Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS))
                }) { Text("Open Usage Access settings") }
                Button(enabled = !busy, onClick = {
                    usageAccess = AppUsage.hasAccess(context)
                    if (usageAccess) {
                        busy = true
                        scope.launch(Dispatchers.IO) {
                            val result = runCatching { AppUsage.lastSevenDays(context) }
                            result.getOrNull()?.let { records ->
                                AssessmentHistory.save(
                                    context,
                                    "7-day app foreground usage",
                                    records.joinToString("\n") { "${it.packageName}: ${formatUsageDuration(it.foregroundMillis)}" }
                                        .ifBlank { "No app foreground usage data was returned." } +
                                        "\nSource: Android UsageStatsManager; OS-reported foreground duration, not CPU/RAM/battery."
                                )
                            }
                            withContext(Dispatchers.Main) {
                                usageRecords = result.getOrDefault(emptyList())
                                history = AssessmentHistory.load(context)
                                message = result.exceptionOrNull()?.message ?: "7-day app usage refreshed."
                                busy = false
                            }
                        }
                    } else {
                        message = "Enable Usage Access in Android settings, return to CACE, then refresh."
                    }
                }) { Text("Check access & refresh 7-day usage") }
                usageRecords.forEach { record ->
                    Text("${record.packageName} • ${formatUsageDuration(record.foregroundMillis)}")
                }
            }
        }
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("APK inspection", style = MaterialTheme.typography.titleLarge)
                Text("Choose an APK to read its package name, version, SDK declarations and requested permissions. CACE will not install or run it. Maximum file size: 512 MiB.")
                Button(enabled = !busy, onClick = { apkPicker.launch(arrayOf("application/vnd.android.package-archive", "application/octet-stream")) }) { Text("Select APK") }
                apkReport?.let { Text(it.asReport()) }
            }
        }
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("Saved on this device", style = MaterialTheme.typography.titleLarge)
                Text("${history.size} recent records stored locally. They remain through app updates and are removed if CACE is uninstalled or its app data is cleared.")
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = {
                        historyEnabled = !historyEnabled
                        AssessmentHistory.setEnabled(context, historyEnabled)
                    }) { Text(if (historyEnabled) "Pause history" else "Resume history") }
                    OutlinedButton(enabled = history.isNotEmpty(), onClick = {
                        val intent = Intent(Intent.ACTION_SEND).apply {
                            type = "text/plain"
                            putExtra(Intent.EXTRA_SUBJECT, "CACE assessment history")
                            putExtra(Intent.EXTRA_TEXT, AssessmentHistory.export(context))
                        }
                        context.startActivity(Intent.createChooser(intent, "Export CACE history"))
                    }) { Text("Export history") }
                }
                history.firstOrNull()?.let { Text("Latest: ${it.title} • ${it.createdAt}") }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(enabled = history.isNotEmpty(), onClick = { showClearHistory = true }) { Text("Clear history") }
                }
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
        Text("Privacy: no account, analytics SDK or background upload. Core diagnostics need no special access; app-usage history is optional and requires your explicit Usage Access approval.", style = MaterialTheme.typography.bodySmall)
        Text("Saved history is private to this app and is not backed up or synced. Export reports before uninstalling CACE.", style = MaterialTheme.typography.bodySmall)
        Text("A benchmark is a short workload sample, not a guarantee of real-world performance.", style = MaterialTheme.typography.bodySmall)
    }

    if (showClearHistory) {
        AlertDialog(
            onDismissRequest = { showClearHistory = false },
            title = { Text("Clear saved history?") },
            text = { Text("This permanently deletes CACE's locally saved assessment history on this device.") },
            confirmButton = {
                TextButton(onClick = {
                    AssessmentHistory.clear(context)
                    history = emptyList()
                    showClearHistory = false
                }) { Text("Clear") }
            },
            dismissButton = {
                TextButton(onClick = { showClearHistory = false }) { Text("Cancel") }
            }
        )
    }
}
