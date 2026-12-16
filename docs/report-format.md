# CACE report format (schema 1.2)

CACE uses a versioned JSON report contract for portable device and benchmark results.
The machine-readable contract is `reports/schema.json`.

## Required top-level fields

- `schema`: `cace.device-report`
- `schema_version`: `1.2`
- `generated_at`: UTC RFC 3339 timestamp
- `platform`: platform name, version and architecture where available
- `device`: only fields that the platform can legitimately observe
- `capabilities`: explicit support flags; use `null` when unknown or unavailable
- `benchmarks`: measurements with a status, backend, duration and units
- `limitations`: platform/API restrictions and benchmark caveats
- `privacy`: local-only export declaration; `uploaded` must remain false

## Cross-platform rules

1. Never invent unavailable hardware values. Use `null` or omit optional fields.
2. A capability that was not checked is unknown, not false.
3. Benchmark scores are comparable only when workload, iteration count, runtime and measurement units match.
4. Include backend and workload details so CPU, CUDA and DirectML results are not conflated.
5. Keep reports local and user-exported. No background upload, account identifier, serial number, MAC address or filesystem path.
6. A short benchmark is a sample, not a sustained-performance guarantee.

## Current implementation status

The desktop Python exporter retains its compatibility-report envelope and redaction allowlist. The schema file defines the target portable contract for future native JSON exports. Android and iOS currently share human-readable text reports; their native clients do not yet emit schema 1.2 JSON. Do not claim native report parity until their serializers and tests are implemented.
