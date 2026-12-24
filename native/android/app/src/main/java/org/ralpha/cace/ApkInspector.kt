// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import android.content.Context
import android.content.pm.PackageInfo
import android.content.pm.PackageManager
import android.os.Build
import java.io.File
import java.io.IOException
import java.io.InputStream
import java.io.OutputStream
import java.util.zip.ZipFile

const val MAX_APK_BYTES = 512L * 1024 * 1024

private val ANDROID_NATIVE_ABIS = setOf("armeabi-v7a", "arm64-v8a", "x86", "x86_64")

/** Returns an ABI only for a conventional Android native-library ZIP path. */
fun nativeAbiFromZipEntry(entryName: String): String? {
    val parts = entryName.split('/', limit = 3)
    if (parts.size != 3 || parts[0] != "lib") return null
    if (parts[1] !in ANDROID_NATIVE_ABIS || !parts[2].endsWith(".so")) return null
    return parts[1]
}

/** Copies a user-selected APK without allowing an unbounded cache-file write. */
fun copyApkBounded(input: InputStream, output: OutputStream, maxBytes: Long = MAX_APK_BYTES): Long {
    require(maxBytes > 0) { "Maximum APK size must be positive." }
    val buffer = ByteArray(8 * 1024)
    var total = 0L
    while (true) {
        val count = input.read(buffer)
        if (count < 0) break
        if (count == 0) continue
        val remaining = maxBytes - total
        if (count.toLong() > remaining) {
            if (remaining > 0) output.write(buffer, 0, remaining.toInt())
            throw IOException("APK exceeds the ${maxBytes / (1024 * 1024)} MiB inspection limit.")
        }
        output.write(buffer, 0, count)
        total += count
    }
    return total
}

data class ApkReport(
    val packageName: String,
    val versionName: String,
    val versionCode: Long,
    val minSdk: Int?,
    val targetSdk: Int?,
    val permissions: List<String>,
    val apkSizeBytes: Long,
    val deviceSdk: Int,
    val nativeAbis: Set<String>?
) {
    val minSdkCompatibility: CompatibilityState
        get() = evaluateMinSdkCompatibility(minSdk, deviceSdk)
    val abiCompatibility: CompatibilityState
        get() = evaluateAbiCompatibility(nativeAbis, Build.SUPPORTED_ABIS.toSet())
    fun asReport(): String = buildString {
        appendLine("CACE APK Inspection (metadata only)")
        appendLine("Package: $packageName")
        appendLine("Version: $versionName ($versionCode)")
        appendLine("Minimum SDK: ${minSdk ?: "Unknown"}")
        appendLine("Target SDK: ${targetSdk ?: "Unknown"}")
        appendLine("APK download size: ${formatBytes(apkSizeBytes)}")
        appendLine("Minimum Android API compatibility: $minSdkCompatibility (device API $deviceSdk)")
        appendLine("Native ABIs: ${nativeAbis?.sorted()?.joinToString().orEmpty().ifBlank { if (nativeAbis == null) "Unknown" else "None declared" }}")
        appendLine("Native ABI compatibility: $abiCompatibility")
        appendLine("Declared permissions (${permissions.size}):")
        permissions.forEach { appendLine("• $it") }
        appendLine("No installation, execution, malware scan, or upload was performed.")
    }
}

object ApkInspector {
    @Suppress("DEPRECATION")
    fun inspect(context: Context, apk: File): ApkReport? {
        if (!apk.isFile || apk.length() <= 0L || apk.length() > MAX_APK_BYTES) return null
        val flags = PackageManager.GET_PERMISSIONS
        val info: PackageInfo = if (Build.VERSION.SDK_INT >= 33) {
            context.packageManager.getPackageArchiveInfo(apk.absolutePath, PackageManager.PackageInfoFlags.of(flags.toLong()))
        } else {
            context.packageManager.getPackageArchiveInfo(apk.absolutePath, flags)
        } ?: return null
        val app = info.applicationInfo
        return ApkReport(
            packageName = info.packageName,
            versionName = info.versionName ?: "Unknown",
            versionCode = if (Build.VERSION.SDK_INT >= 28) info.longVersionCode else info.versionCode.toLong(),
            minSdk = app?.minSdkVersion,
            targetSdk = app?.targetSdkVersion,
            permissions = info.requestedPermissions?.toList()?.sorted() ?: emptyList(),
            apkSizeBytes = apk.length(),
            deviceSdk = Build.VERSION.SDK_INT,
            nativeAbis = readNativeAbis(apk)
        )
    }

    /** Reads ZIP entry names only; no APK content is extracted or executed. */
    private fun readNativeAbis(apk: File): Set<String>? = runCatching {
        ZipFile(apk).use { zip ->
            val abis = mutableSetOf<String>()
            val entries = zip.entries()
            var count = 0
            var complete = true
            while (entries.hasMoreElements()) {
                if (++count > 100_000) {
                    complete = false
                    break
                }
                val entry = entries.nextElement()
                if (!entry.isDirectory) {
                    nativeAbiFromZipEntry(entry.name)?.let(abis::add)
                }
            }
            if (complete) abis else null
        }
    }.getOrNull()
}
