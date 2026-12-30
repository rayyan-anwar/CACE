// Copyright (c) 2026 Rayyan Anwar
import SwiftUI
import UIKit

struct ContentView: View {
    @State private var report = DeviceReport.collect()
    @State private var benchmarkText = "Run a short local CPU workload to estimate compute throughput."
    @State private var isRunning = false
    @State private var showingShare = false
    @State private var shareItems: [Any] = []
    @State private var historyEnabled = UserDefaults.standard.object(forKey: "cace.history.enabled") as? Bool ?? true
    @State private var savedHistory: [String] = UserDefaults.standard.stringArray(forKey: "cace.history") ?? []
    @State private var appName = ""
    @State private var requiredRamGiB = ""
    @State private var requiredStorageGiB = ""
    @State private var requiredLogicalCores = ""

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
                    LabeledContent("Battery level", value: report.batteryText)
                    LabeledContent("Charging state", value: report.batteryStatusText)
                    Button("Refresh device information") {
                        report = DeviceReport.collect()
                        saveHistory(report.asText())
                    }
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
                            saveHistory("CPU benchmark: " + result)
                            isRunning = false
                        }
                    }
                    .disabled(isRunning)
                }
                Section("App compatibility (declared requirements)") {
                    Text("Compare publisher-provided or user-entered requirements with this device. CACE does not inspect other App Store apps.")
                        .font(.footnote)
                    TextField("App name (optional)", text: $appName)
                    TextField("Minimum RAM (GiB)", text: $requiredRamGiB).keyboardType(.decimalPad)
                    TextField("Minimum free storage (GiB)", text: $requiredStorageGiB).keyboardType(.decimalPad)
                    TextField("Minimum logical CPU cores", text: $requiredLogicalCores).keyboardType(.numberPad)
                    LabeledContent("RAM", value: requirementStatus(requiredRamGiB, available: Double(report.physicalMemoryBytes) / 1_073_741_824))
                    LabeledContent("Free storage", value: requirementStatus(requiredStorageGiB, available: report.storageFreeBytes.map { Double($0) / 1_073_741_824 }))
                    LabeledContent("Logical CPU cores", value: requirementStatus(requiredLogicalCores, available: Double(report.logicalCores)))
                    Button("Save comparison to local history") {
                        let label = appName.trimmingCharacters(in: .whitespacesAndNewlines)
                        let summary = [
                            "App: " + (label.isEmpty ? "User-supplied requirements" : label),
                            "RAM: " + requirementStatus(requiredRamGiB, available: Double(report.physicalMemoryBytes) / 1_073_741_824),
                            "Free storage: " + requirementStatus(requiredStorageGiB, available: report.storageFreeBytes.map { Double($0) / 1_073_741_824 }),
                            "Logical CPU cores: " + requirementStatus(requiredLogicalCores, available: Double(report.logicalCores)),
                            "Source: user-entered requirements compared with public iOS device information. Not a performance guarantee."
                        ].joined(separator: "\n")
                        saveHistory("App compatibility: " + (label.isEmpty ? "unnamed app" : label), summary)
                    }
                }
                Section("Report") {
                    Button("Share local report") {
                        shareItems = [report.asText() + "\n\nCPU benchmark: " + benchmarkText, report.asJSON(benchmarkText: benchmarkText)]
                        showingShare = true
                    }
                }
                Section("Saved on this device") {
                    Text("\(savedHistory.count) recent records are stored locally and survive app updates.")
                    Toggle("Save history", isOn: $historyEnabled)
                        .onChange(of: historyEnabled) { enabled in
                            UserDefaults.standard.set(enabled, forKey: "cace.history.enabled")
                        }
                    Button("Export saved history") {
                        shareItems = [savedHistory.joined(separator: "\n\n")]
                        showingShare = true
                    }
                    .disabled(savedHistory.isEmpty)
                    if let latest = savedHistory.first { Text("Latest: " + latest).font(.footnote) }
                    Button("Clear history", role: .destructive) {
                        savedHistory = []
                        UserDefaults.standard.removeObject(forKey: "cace.history")
                    }
                    .disabled(savedHistory.isEmpty)
                    Text("History is not backed up or synced. iOS removes app data when CACE is uninstalled.")
                        .font(.footnote)
                }
                Section("Privacy and limitations") {
                    Text("CACE uses public iOS APIs. iOS does not permit unrestricted inspection of other apps, installed package inventories, thermal sensors, or low-level hardware counters.")
                    Text("No account, analytics SDK, background upload, or special privacy permission is used.")
                    Text("The CPU result is a short workload sample, not a guarantee of sustained performance.")
                }
            }
            .navigationTitle("CACE")
            .sheet(isPresented: $showingShare) {
                ShareSheet(items: shareItems)
            }
        }
    }

    private func requirementStatus(_ raw: String, available: Double?) -> String {
        let value = raw.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !value.isEmpty else { return "Not supplied" }
        guard let required = Double(value), required.isFinite, required >= 0 else {
            return "Invalid requirement"
        }
        guard let available, available.isFinite, available >= 0 else { return "Unavailable" }
        return required <= available ? "Meets declared requirement" : "Below declared requirement"
    }

    private func saveHistory(_ value: String) {
        guard historyEnabled else { return }
        let entry = ISO8601DateFormatter().string(from: Date()) + " • " + value
        savedHistory.insert(entry, at: 0)
        savedHistory = Array(savedHistory.prefix(40))
        UserDefaults.standard.set(savedHistory, forKey: "cace.history")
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
    let batteryStatusText: String
    let physicalMemoryBytes: Int64
    let storageFreeBytes: Int64?
    let storageTotalBytes: Int64?

    static func collect() -> DeviceReport {
        let process = ProcessInfo.processInfo
        UIDevice.current.isBatteryMonitoringEnabled = true
        let battery = UIDevice.current.batteryLevel
        let batteryState = UIDevice.current.batteryState
        let chargingState: String
        switch batteryState {
        case .charging: chargingState = "Charging"
        case .full: chargingState = "Full"
        case .unplugged: chargingState = "On battery"
        default: chargingState = "Unavailable"
        }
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
            batteryText: battery >= 0 ? "\(Int((battery * 100).rounded()))%" : "Unavailable",
            batteryStatusText: chargingState,
            physicalMemoryBytes: Int64(process.physicalMemory),
            storageFreeBytes: free > 0 ? free : nil,
            storageTotalBytes: total > 0 ? total : nil
        )
    }

    func asJSON(benchmarkText: String) -> String {
        let parts = benchmarkText.components(separatedBy: " • ")
        let rate = parts.first?.replacingOccurrences(of: " operations/s", with: "").trimmingCharacters(in: .whitespaces)
        let elapsed = parts.count > 1 ? parts[1].replacingOccurrences(of: " ms", with: "").trimmingCharacters(in: .whitespaces) : nil
        let checksum = parts.count > 2 ? parts[2].replacingOccurrences(of: "checksum ", with: "") : nil
        let throughput = rate.flatMap { UInt64($0) }
        let duration = elapsed.flatMap { Double($0) }
        let didRun = throughput != nil && duration != nil
        let benchmark: [String: Any] = [
            "name": "bounded_cpu_sqrt",
            "status": didRun ? "completed" : "skipped",
            "backend": "CPU",
            "duration_ms": duration as Any? ?? NSNull(),
            "throughput": throughput as Any? ?? NSNull(),
            "unit": "operations_per_second",
            "details": ["iterations": 400000, "checksum": checksum as Any? ?? NSNull()]
        ]
        let formatter = ISO8601DateFormatter()
        let payload: [String: Any] = [
            "schema": "cace.device-report",
            "schema_version": "1.2",
            "generated_at": formatter.string(from: Date()),
            "source_revision": NSNull(),
            "platform": ["name": "iOS", "version": osVersion, "architecture": NSNull()] as [String: Any],
            "device": [
                "manufacturer": "Apple", "model": deviceModel, "logical_cores": logicalCores,
                "ram_total_bytes": physicalMemoryBytes,
                "storage_total_bytes": storageTotalBytes as Any? ?? NSNull(),
                "storage_available_bytes": storageFreeBytes as Any? ?? NSNull(),
                "ram_available_bytes": NSNull(), "physical_cores": NSNull(), "cpu_model": NSNull(),
                "gpu_name": NSNull(), "gpu_vendor": NSNull(), "gpu_backend": NSNull()
            ] as [String: Any],
            "capabilities": [
                "cpu_benchmark": true, "gpu_benchmark": NSNull(), "cuda": NSNull(),
                "directml": NSNull(), "apk_metadata_inspection": NSNull(), "thermal_data": NSNull()
            ] as [String: Any],
            "benchmarks": didRun ? [benchmark] : [],
            "limitations": [
                "iOS public APIs do not expose detailed GPU, thermal or physical-core telemetry to ordinary apps.",
                "The CPU benchmark is a short sample, not sustained performance certification."
            ],
            "privacy": ["local_only": true, "uploaded": false, "redacted": true]
        ]
        guard let data = try? JSONSerialization.data(withJSONObject: payload, options: [.prettyPrinted, .sortedKeys]),
              let text = String(data: data, encoding: .utf8) else {
            return "{\"error\":\"Unable to serialize CACE report\"}"
        }
        return text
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
        Charging state: \(batteryStatusText)
        Battery health, temperature and cycle count: Not exposed through the public iOS APIs used by CACE.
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
