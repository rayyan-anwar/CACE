# CACE Battery Intelligence

CACE uses a best-effort, on-demand battery snapshot. It does not run a polling service or keep a permanent background process alive.

## Android native client

The native Android client reads the sticky `ACTION_BATTERY_CHANGED` broadcast and public `BatteryManager` properties when the user opens or refreshes the device report:

- Charge level, charging/discharging/full state and external-power connection.
- Battery temperature, voltage and health state when the OS reports them.
- Instantaneous battery current and charge counter when the device exposes those properties.
- Rule-based suggestions for low charge, elevated temperature and measurable capacity wear.

The current/charge-counter values are instantaneous device telemetry, not an app-by-app battery attribution report. Charge cycles, design capacity and full-charge capacity remain unknown unless a future device-specific, supported source can provide them. Standard Android APIs do not expose these consistently, so CACE never estimates or fabricates battery wear.

## iOS native client

The native iOS client reports the battery level and charging state exposed by `UIDevice`. Public iOS APIs used by CACE do not expose battery temperature, cycle count, design capacity, full-charge capacity or detailed per-app power attribution. Those values remain unavailable.

## Desktop

The Python desktop dashboard already reports OS-provided battery percentage, plugged-in state and remaining-time estimate through psutil when supported. Battery wear, cycle count and temperature are not currently claimed by the desktop dashboard.

## Privacy and resource use

- Readings are local and read-only.
- Collection occurs on initial device snapshot or explicit refresh.
- No background polling, wake lock, special permission, network request or analytics is added.
- Unsupported sensors are displayed as unavailable.
- Health percentage/degradation is calculated only when both design and full-charge capacity are actually supplied by a supported source.
- Recommendations are advisory and do not change system power settings.

Physical Android/iOS device validation is still required; emulator and CI builds are not hardware certification.
