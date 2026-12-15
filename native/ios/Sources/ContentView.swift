// Copyright (c) 2026 Rayyan Anwar
import SwiftUI
import UIKit

struct ContentView: View {
    @State private var report = DeviceReport.collect()
    @State private var benchmarkText = "Run a short local CPU workload to estimate compute throughput."
    @State private var isRunning = false
    @State private var showingShare = false

    var body: some View {
        NavigationStack {
            List {
                Section("Device") {
                    LabeledContent("Device", value: report.deviceModel)
                    LabeledContent("OS", value: report.osVersion)
                    LabeledContent("Logical CPU cores", value: "\(report.logicalCores)")
                    LabeledContent("Physical memory", value: report.memoryText)
                    LabeledContent("Storage free", value: report.storageFreeText)
                    LabeledContent("Storage capacity", value: report.storageTotalText)
                    LabeledContent("Battery", value: report.batteryText)
                    Button("Refresh device information") { report = DeviceReport.collect() }
                }
                Section("CPU benchmark") {
                    Text(benchmarkText)
                    Button(isRunning ? "Running…" : "Run CPU benchmark") {
                        guard !isRunning else { return }
                        isRunning = true
                        Task {
                            let result = await Task.detached(priority: .userInitiated) {
                                CpuBenchmark.run()
                            }.value
                            benchmarkText = result
                            isRunning = false
                        }
                    }
                    .disabled(isRunning)
                }
                Section("Report") {
                    Button("Share local report") { showingShare = true }
                }
                Section("Privacy and limitations") {
                    Text("CACE uses public iOS APIs. iOS does not permit unrestricted inspection of other apps, installed package inventories, thermal sensors, or low-level hardware counters.")
                    Text("No account, analytics SDK, background upload, or special privacy permission is used.")
                    Text("The CPU result is a short workload sample, not a guarantee of sustained performance.")
                }
            }
            .navigationTitle("CACE")
            .sheet(isPresented: $showingShare) {
                ShareSheet(items: [report.asText() + "\n\nCPU benchmark: " + benchmarkText])
            }
        }
    }
}

struct DeviceReport {
    let deviceModel: String
    let osVersion: String
    let logicalCores: Int
    let memoryText: String
    let storageFreeText: String
    let storageTotalText: String
    let batteryText: String

    static func collect() -> DeviceReport {
        let process = ProcessInfo.processInfo
        UIDevice.current.isBatteryMonitoringEnabled = true
        let battery = UIDevice.current.batteryLevel
        let attributes = try? FileManager.default.attributesOfFileSystem(forPath: NSHomeDirectory())
        let total = (attributes?[.systemSize] as? NSNumber)?.int64Value ?? 0
        let free = (attributes?[.systemFreeSize] as? NSNumber)?.int64Value ?? 0
        return DeviceReport(
            deviceModel: UIDevice.current.model,
            osVersion: UIDevice.current.systemVersion,
            logicalCores: process.processorCount,
            memoryText: ByteCountFormatter.string(fromByteCount: Int64(process.physicalMemory), countStyle: .memory),
            storageFreeText: free > 0 ? ByteCountFormatter.string(fromByteCount: free, countStyle: .file) : "Unavailable",
            storageTotalText: total > 0 ? ByteCountFormatter.string(fromByteCount: total, countStyle: .file) : "Unavailable",
            batteryText: battery >= 0 ? "\(Int((battery * 100).rounded()))%" : "Unavailable"
        )
    }

    func asText() -> String {
        """
        CACE iOS Device Report
        Device: \(deviceModel)
        iOS: \(osVersion)
        Logical CPU cores: \(logicalCores)
        Physical memory: \(memoryText)
        Storage free: \(storageFreeText)
        Storage capacity: \(storageTotalText)
        Battery: \(batteryText)
        Collection: public iOS APIs; local only
        """
    }
}

enum CpuBenchmark {
    static func run(iterations: Int = 400_000) -> String {
        var checksum = 0.0
        let start = DispatchTime.now().uptimeNanoseconds
        for index in 1...iterations {
            checksum += sqrt(Double(index % 10_000 + 1))
        }
        let elapsed = max(1, (DispatchTime.now().uptimeNanoseconds - start) / 1_000_000)
        let rate = UInt64(iterations) * 1_000 / elapsed
        return "\(rate) operations/s • \(elapsed) ms • checksum \(String(format: "%.2f", checksum))"
    }
}

struct ShareSheet: UIViewControllerRepresentable {
    let items: [Any]
    func makeUIViewController(context: Context) -> UIActivityViewController {
        UIActivityViewController(activityItems: items, applicationActivities: nil)
    }
    func updateUIViewController(_ controller: UIActivityViewController, context: Context) {}
}
