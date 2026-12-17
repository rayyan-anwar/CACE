# CACE report format (schema 1.2)

Copyright (c) 2026 Rayyan Anwar.

CACE uses a portable JSON contract for device snapshots and benchmark measurements. The canonical machine-readable definition is `reports/schema.json`.

## Required top-level fields

- `schema`: `cace.device-report`
- `schema_version`: `1.2`
- `generated_at`: RFC 3339 timestamp with timezone
- `platform`: platform name and observed version/architecture
- `device`: only hardware facts the current platform can legitimately observe
- `capabilities`: checked capabilities; `null` means unknown or not exposed
- `benchmarks`: measured workload, backend, duration and units
- `limitations`: platform/API and benchmark caveats
- `privacy`: `local_only=true`, `uploaded=false`

## Implementations

- **Desktop Python:** `export_device_report()` writes schema 1.2 JSON for CPU, CUDA and DirectML benchmark results.
- **Browser/PWA:** downloadable vector-add reports use the same schema. Browser-only memory is named `device_memory_gb_estimate` and is not presented as exact physical RAM. The previous `cace.compatibility-report` 1.1 exporter remains available for backwards compatibility.
- **Android:** native share includes schema 1.2 JSON and a readable text report.
- **iOS/iPadOS:** native share includes schema 1.2 JSON and a readable text report. Fields not exposed by public iOS APIs remain null or omitted.

## Cross-platform rules

1. Never invent unavailable hardware values. Use null or omit optional fields.
2. A capability not checked is unknown, not false.
3. Scores are comparable only when workload, iteration count, runtime and units match.
4. Include backend and workload details so CPU, CUDA and DirectML results are not conflated.
5. Keep reports local and user-exported. Never include serial numbers, MAC addresses, hostnames, account identifiers or filesystem paths.
6. A short benchmark is a sample, not a sustained-performance guarantee.

## Compatibility

The legacy compatibility report remains unchanged for existing consumers. New cross-platform reports should use `cace.device-report` schema 1.2. The JSON schema is a contract; CI tests check the exporter shape and privacy allowlist. Native physical-device output still requires validation on actual devices.
