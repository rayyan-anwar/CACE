// Copyright (c) 2026 Rayyan Anwar
package org.ralpha.cace

import android.content.Context
import android.content.pm.PackageInfo
import android.content.pm.PackageManager
import android.os.Build
import java.io.File

data class ApkReport(
    val packageName: String,
    val versionName: String,
    val versionCode: Long,
    val minSdk: Int?,
    val targetSdk: Int?,
    val permissions: List<String>
) {
    fun asReport(): String = buildString {
        appendLine("CACE APK Inspection (metadata only)")
        appendLine("Package: $packageName")
        appendLine("Version: $versionName ($versionCode)")
        appendLine("Minimum SDK: ${minSdk ?: "Unknown"}")
        appendLine("Target SDK: ${targetSdk ?: "Unknown"}")
        appendLine("Declared permissions (${permissions.size}):")
        permissions.forEach { appendLine("• $it") }
        appendLine("No installation, execution, malware scan, or upload was performed.")
    }
}

object ApkInspector {
    @Suppress("DEPRECATION")
    fun inspect(context: Context, apk: File): ApkReport? {
        if (!apk.isFile || apk.length() <= 0L) return null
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
            permissions = info.requestedPermissions?.toList()?.sorted() ?: emptyList()
        )
    }
}
