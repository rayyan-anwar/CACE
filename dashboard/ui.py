# Copyright (c) 2026 Rayyan Anwar
import json
import tempfile
import zipfile
import struct
from pathlib import Path
import streamlit as st
import plotly.express as px
import pandas as pd
import psutil
from core.hardware import detect_hardware
from monitoring.metrics import system_metrics, gpu_metrics
from benchmark.runner import run_matmul, run_vector
from ai_engine.accelerator import device_info, tensor_demo, load_safetensors_mlp, run_safetensors_demo
from reports.export import export_report, export_device_report
from core.device_intelligence import SOFTWARE_PROFILES, assess_software, compare_devices, estimate_model_memory, health_status
from reports.history import load_history, save_history
from core.workload_advisor import PROFILES as WORKLOAD_PROFILES, assess_workload
from core.upgrade_advisor import analyze_bottlenecks, device_score, upgrade_recommendations
from reports.health_pdf import build_health_pdf
from core.appfit import inspect_apk, inspect_pe, assess_requirements
from core.gamefit import assess_game
from core.modelfit import estimate_model_fit
from core.driverfit import assess_driver


MIN_BENCHMARK_AVAILABLE_BYTES = 768 * 1024 * 1024


@st.cache_data(ttl=120, show_spinner=False)
def cached_hardware_info():
    """Avoid repeating native adapter scans and optional PyTorch discovery on every rerun."""
    return detect_hardware()

st.set_page_config(page_title="CACE | Compute Analysis & Evaluation", page_icon="⚡",
                   layout="wide", initial_sidebar_state="expanded")


def main():
    st.markdown("""
    <style>
    :root { color-scheme: dark; }
    .stApp {
        background:
          radial-gradient(ellipse at 8% 0%, rgba(38,104,180,.20), transparent 34%),
          radial-gradient(ellipse at 96% 8%, rgba(22,163,160,.12), transparent 30%),
          linear-gradient(145deg,#080d18 0%,#101a2b 56%,#0b1220 100%);
        color:#e8eef8;
    }
    [data-testid="stHeader"] { background:rgba(8,13,24,.72); }
    [data-testid="stSidebar"] {
        background:linear-gradient(180deg,#0b1424 0%,#0b1220 100%);
        border-right:1px solid rgba(116,151,198,.16);
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: .48rem .65rem; border-radius:9px; transition:background .18s ease,color .18s ease;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(73,129,202,.16); }
    .block-container { max-width:1440px; padding-top:2rem; padding-bottom:3rem; }
    h1,h2,h3 { letter-spacing:-.025em; color:#f4f7fc; }
    h1 { font-weight:750; }
    .stCaption, [data-testid="stCaptionContainer"] { color:#9aacc7; }
    div[data-testid="stMetric"] {
        background:linear-gradient(145deg,rgba(24,42,68,.94),rgba(16,29,48,.94));
        border:1px solid rgba(104,143,193,.24); padding:16px 18px; border-radius:14px;
        box-shadow:0 8px 24px rgba(0,0,0,.12); min-height:112px;
    }
    [data-testid="stMetricLabel"] { color:#a9bad2; font-size:.84rem; }
    [data-testid="stMetricValue"] { color:#f3f7ff; font-weight:720; }
    .hero {
        padding:28px 30px; border:1px solid rgba(111,157,214,.28); border-radius:18px;
        background:linear-gradient(112deg,rgba(25,52,86,.96),rgba(15,29,49,.94));
        margin-bottom:22px; box-shadow:0 16px 38px rgba(0,0,0,.18);
    }
    .hero h1 { margin:0 0 .35rem 0; }
    .hero p { margin:0; font-size:1rem; }
    .creator-credit { margin: .25rem 0 1rem; padding: .7rem .8rem; border:1px solid rgba(111,157,214,.22); border-radius:10px; color:#9aacc7; font-size:.76rem; line-height:1.6; }
    .creator-credit a, .creator-byline a { color:#9bc5ff; text-decoration:none; font-weight:700; }
    .creator-credit a:hover, .creator-byline a:hover { text-decoration:underline; }
    .creator-byline { margin-top:.8rem !important; color:#9aacc7; font-size:.82rem !important; }
    .muted { color:#a5b7d1; }
    div.stButton > button {
        border-radius:10px; min-height:2.7rem; font-weight:650;
        border:1px solid rgba(112,157,214,.34); transition:transform .16s ease,box-shadow .16s ease;
    }
    div.stButton > button:hover { transform:translateY(-1px); box-shadow:0 7px 18px rgba(0,0,0,.2); }
    div.stButton > button[kind="primary"] {
        background:linear-gradient(105deg,#2563eb,#0f9eaa); color:white; border:0;
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border:1px solid rgba(104,143,193,.2); border-radius:12px; overflow:hidden;
    }
    [data-testid="stAlert"] { border-radius:12px; }
    hr { border-color:rgba(116,151,198,.18); }
    @media (max-width: 760px) {
        .block-container { padding:1rem .8rem 2rem; }
        .hero { padding:20px; }
        .hero h1 { font-size:1.7rem; }
        div[data-testid="stMetric"] { padding:12px; min-height:96px; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { transition:none !important; animation:none !important; scroll-behavior:auto !important; }
    }
    </style>
    """, unsafe_allow_html=True)
    st.sidebar.markdown("# ⚡ CACE")
    st.sidebar.caption("CPU-first compute workspace")
    st.sidebar.markdown('<div class="creator-credit">Created and maintained by<br><a href="https://rayyan-anwar.github.io/Portfolio/" target="_blank" rel="noopener noreferrer">Rayyan Anwar ↗</a></div>', unsafe_allow_html=True)
    page = st.sidebar.radio("WORKSPACE", ["Overview", "Device Health", "Workload Advisor", "AI Model Estimator", "GameFit", "ModelFit", "DriverFit", "Software Checker", "AppFit", "Device Compare", "Device Intelligence", "Benchmark History", "Benchmarks", "AI Accelerator", "Monitoring", "Diagnostics", "Settings"])
    st.sidebar.markdown("---")
    st.sidebar.caption("Local processing · No cloud uploads")
    hw = cached_hardware_info()

    if page == "Overview":
        st.markdown('<div class="hero"><h1>Compute Analysis & Evaluation</h1><p class="muted">CPU-first performance workspace · GPU acceleration is optional</p><p class="creator-byline">Created by <a href="https://rayyan-anwar.github.io/Portfolio/" target="_blank" rel="noopener noreferrer">Rayyan Anwar ↗</a></p></div>', unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Active backend", hw.backend)
        c2.metric("Logical CPU cores", hw.logical_cores)
        c3.metric("System RAM", f"{hw.ram_total_gb} GB")
        c4.metric("GPU adapters", len(hw.gpu_adapters))
        st.subheader("Hardware overview")
        left, right = st.columns(2)
        with left:
            st.markdown("**CPU**")
            st.write(hw.cpu_model)
            st.write(f"{hw.physical_cores or '—'} physical / {hw.logical_cores} logical cores")
        with right:
            st.markdown("**GPU / CUDA**")
            st.write(hw.gpu_name or "No GPU detected")
            st.caption("Evidence: " + (hw.gpu_detection_source or "No adapter source available"))
            if hw.gpu_adapters:
                st.dataframe(pd.DataFrame(hw.gpu_adapters), use_container_width=True, hide_index=True)
            st.write(f"VRAM: {hw.vram_total_mb} MB" if hw.vram_total_mb else "VRAM: unavailable")
            st.write(f"CUDA available: {'Yes' if hw.cuda_available else 'No'}")
            st.write(f"DirectML available: {'Yes' if hw.directml_available else 'No'}")
        st.info("CPU mode is fully supported. NVIDIA CUDA is optional and is not required to analyze the device or run CPU benchmarks.")
        st.subheader("Quick system snapshot")
        m = system_metrics()
        a, b = st.columns(2)
        a.metric("CPU utilization", f"{m['cpu_percent']}%")
        b.metric("RAM utilization", f"{m['ram_percent']}%")

    elif page == "Device Health":
        st.title("Device Health Center")
        metrics = system_metrics()
        health = health_status(metrics["cpu_percent"], metrics["ram_percent"])
        a, b, c = st.columns(3)
        a.metric("CPU utilization", str(metrics["cpu_percent"]) + "%")
        b.metric("RAM utilization", str(metrics["ram_percent"]) + "%")
        c.metric("Available RAM", str(round(psutil.virtual_memory().available / 1024**3, 2)) + " GB")
        for component, status in (("CPU", health["cpu"]), ("RAM", health["ram"])):
            if status == "high":
                st.error(component + " pressure: high")
            elif status == "elevated":
                st.warning(component + " pressure: elevated")
            else:
                st.success(component + " pressure: normal")
        for recommendation in health["recommendations"]:
            st.info(recommendation)
        st.subheader("Storage and battery intelligence")
        if metrics["disk_percent"] is not None:
            a, b, c = st.columns(3)
            a.metric("Disk usage", f'{metrics["disk_percent"]}%')
            b.metric("Free storage", f'{metrics["disk_free_gb"]} GB')
            c.metric("Total storage", f'{metrics["disk_total_gb"]} GB')
            if metrics["disk_percent"] >= 90:
                st.warning("Disk space is running low. Review large files before starting heavy workloads.")
        else:
            st.caption("Storage information is unavailable for the current user path.")
        if metrics["battery_available"]:
            a, b, c = st.columns(3)
            a.metric("Battery level", f'{metrics["battery_percent"]}%')
            b.metric("Power", "Plugged in" if metrics["battery_plugged"] else "On battery")
            remaining = metrics["battery_seconds_left"]
            c.metric("Estimated remaining", f'{remaining // 3600}h {(remaining % 3600) // 60}m' if remaining is not None and remaining >= 0 else "Unavailable")
        else:
            st.caption("Battery telemetry is not exposed by this device or operating system.")
        st.caption(f'System uptime: {metrics["uptime_seconds"] // 86400} days, {(metrics["uptime_seconds"] % 86400) // 3600} hours')
        st.subheader("Top memory-consuming processes")
        processes = []
        for process in psutil.process_iter(["pid", "name", "memory_percent"]):
            try:
                item = process.info
                processes.append({"PID": item["pid"], "Process": item["name"] or "Unknown", "RAM %": round(item["memory_percent"] or 0, 2)})
            except (psutil.Error, TypeError):
                continue
        if processes:
            st.dataframe(pd.DataFrame(sorted(processes, key=lambda item: item["RAM %"], reverse=True)[:5]), use_container_width=True, hide_index=True)
        else:
            st.caption("Process details are unavailable. Some operating systems restrict process inspection.")
        st.caption("CPU/RAM readings are live snapshots, not a hardware fault diagnosis. CACE only recommends actions; it never terminates processes or changes system settings automatically.")

    elif page == "Workload Advisor":
        st.title("Workload Readiness Advisor")
        workload = st.selectbox("Choose workload", list(WORKLOAD_PROFILES))
        assessment = assess_workload(workload, hw.ram_total_gb, hw.logical_cores, hw.cuda_available, hw.directml_available)
        if assessment["level"] == "good":
            st.success(assessment["status"])
        elif assessment["level"] == "caution":
            st.warning(assessment["status"])
        else:
            st.error(assessment["status"])
        a, b, c = st.columns(3)
        a.metric("System RAM", str(hw.ram_total_gb) + " GB")
        b.metric("Logical CPU cores", hw.logical_cores)
        c.metric("Minimum RAM", str(assessment["minimum_ram_gb"]) + " GB")
        st.write(assessment["notes"][0])
        st.caption(assessment["notes"][1])
        for note in assessment["notes"][2:]:
            st.info(note)

    elif page == "AI Model Estimator":
        st.title("AI Model Memory Estimator")
        st.caption("Estimate model-weight memory before downloading or loading a model.")
        parameters = st.number_input("Model parameters (billions)", min_value=0.1, max_value=2000.0, value=7.0, step=0.5)
        quantization = st.selectbox("Weight precision", [4, 8, 16, 32], index=0, format_func=lambda bits: str(bits) + "-bit")
        estimate = estimate_model_memory(parameters, quantization)
        a, b, c = st.columns(3)
        a.metric("Weights estimate", str(estimate["weights_gb"]) + " GB")
        b.metric("With 25% headroom", str(estimate["estimated_total_gb"]) + " GB")
        c.metric("Detected system RAM", str(hw.ram_total_gb) + " GB")
        if estimate["estimated_total_gb"] <= hw.ram_total_gb * 0.7:
            st.success("Estimated weights plus headroom fit within a conservative share of system RAM.")
        else:
            st.warning("This estimate exceeds the conservative system-RAM budget. Loading may fail or force heavy swapping.")
        st.info(estimate["caveat"])
        st.caption("This is not a model compatibility guarantee. KV cache, context length, runtime, OS use and GPU memory are not included.")

    elif page == "GameFit":
        st.title("GameFit | Game Requirement Checker")
        st.caption("Compare declared game requirements with detected hardware. No game is launched and FPS is not predicted.")
        with st.form("gamefit_requirements"):
            st.subheader("Enter the game's minimum requirements")
            g1, g2 = st.columns(2)
            min_ram = g1.number_input("Minimum RAM (GB)", min_value=0.0, value=8.0, step=1.0)
            min_storage = g2.number_input("Free storage required (GB)", min_value=0.0, value=20.0, step=5.0)
            min_cores = g1.number_input("Minimum logical CPU cores", min_value=0, value=4, step=1)
            min_vram = g2.number_input("Minimum GPU memory (GB)", min_value=0.0, value=0.0, step=1.0,
                                       help="Set 0 when the publisher does not state a VRAM minimum.")
            submitted = st.form_submit_button("Check game requirements")
        if submitted:
            result = assess_game(
                {"minimum_ram_gb": min_ram or None, "storage_gb": min_storage or None,
                 "minimum_logical_cores": min_cores or None,
                 "minimum_gpu_vram_gb": min_vram or None},
                {"ram_gb": hw.ram_total_gb,
                 "storage_gb": psutil.disk_usage(str(Path.home())).free / 1024**3,
                 "logical_cores": hw.logical_cores,
                 "gpu_vram_gb": hw.vram_total_mb / 1024 if hw.vram_total_mb else None,
                 "gpu_name": hw.gpu_name}
            )
            if result["status"] == "meets_declared_minimums":
                st.success("Detected values meet all entered minimums.")
            elif result["status"] == "below_minimum":
                st.warning("At least one detected value is below the entered minimum.")
            else:
                st.info("More requirement or device information is needed.")
            st.dataframe(pd.DataFrame(result["checks"]), use_container_width=True, hide_index=True)
            for note in result["notes"]:
                st.caption(note)

    elif page == "ModelFit":
        st.title("ModelFit | Local AI Model Readiness")
        st.caption("Estimate memory needs before downloading or loading a model. No model is downloaded or executed.")
        m1, m2 = st.columns(2)
        params = m1.number_input("Model parameters (billions)", min_value=0.1, max_value=2000.0, value=7.0, step=0.5)
        bits = m2.selectbox("Weight precision", [4, 8, 16, 32], index=0, format_func=lambda value: f"{value}-bit")
        context = st.number_input("Context tokens (optional KV estimate)", min_value=0, max_value=2_000_000, value=0, step=1024)
        kv_per_token = st.number_input("KV cache bytes per token (if known)", min_value=0, max_value=10_000_000, value=0, step=1024)
        available_ram = psutil.virtual_memory().available / 1024**3
        detected_vram_capacity = hw.vram_total_mb / 1024 if hw.vram_total_mb else None
        result = estimate_model_fit(params, bits, available_ram_gb=available_ram,
                                    available_vram_gb=detected_vram_capacity,
                                    context_tokens=context or None,
                                    kv_bytes_per_token=kv_per_token if context and kv_per_token else None)
        a, b, c = st.columns(3)
        a.metric("Weights", f'{result["weight_memory_gb"]} GB')
        b.metric("Planned memory", f'{result["planned_memory_gb"]} GB')
        c.metric("Available system RAM", f'{available_ram:.2f} GB')
        st.write("System RAM assessment:", result["ram_fit"])
        st.write("Detected GPU VRAM capacity assessment:", result["vram_fit"])
        if result["kv_cache_estimate_gb"] is None:
            st.caption("KV cache is not included because per-token memory was not supplied.")
        for note in result["notes"]:
            st.info(note)

    elif page == "DriverFit":
        st.title("DriverFit | Driver Metadata Check")
        st.caption("Compare a driver version you provide with a declared minimum. CACE does not download or install drivers.")
        vendor = st.selectbox("GPU vendor (enter the vendor shown by your OS)", ["Unknown", "NVIDIA", "AMD", "Intel", "Apple", "Other"])
        installed = st.text_input("Installed driver version", placeholder="Example: 31.0.15.4624")
        minimum = st.text_input("Required minimum version (optional)", placeholder="Example: 31.0.15.4000")
        expected = st.selectbox("Vendor required by software (optional)", ["Unknown", "NVIDIA", "AMD", "Intel", "Apple", "Other"])
        if st.button("Assess driver metadata"):
            result = assess_driver(installed.strip() or None, minimum.strip() or None,
                                   expected if expected != "Unknown" else None,
                                   vendor if vendor != "Unknown" else None)
            if result["status"] in ("meets_declared_minimum", "version_detected"):
                st.success(result["status"])
            elif result["status"] == "unknown":
                st.info("Driver version is unknown. Enter a version to compare.")
            else:
                st.warning(result["status"])
            st.json(result)
        st.caption("A version match is not a vendor certification or a guarantee of acceleration or stability.")

    elif page == "Software Checker":
        st.title("Software Compatibility Checker")
        selected = st.selectbox("Select software or workload", [profile.name for profile in SOFTWARE_PROFILES])
        profile = next(item for item in SOFTWARE_PROFILES if item.name == selected)
        result = assess_software(profile, hw.ram_total_gb, hw.logical_cores)
        if result["status"] == "Good starting point":
            st.success(result["status"])
        elif result["status"] == "Possible with constraints":
            st.warning(result["status"])
        else:
            st.error(result["status"])
        a, b, c = st.columns(3)
        a.metric("Detected RAM", str(hw.ram_total_gb) + " GB")
        b.metric("Recommended RAM", str(result["recommended_ram_gb"]) + " GB")
        c.metric("Logical CPU cores", hw.logical_cores)
        st.write(result["note"])
        st.caption("Rule-based guidance only. It does not install software or verify exact vendor-specific system requirements.")

    elif page == "AppFit":
        st.markdown('<div class="hero"><h1>AppFit</h1><p class="muted">Know what an app asks for before you install it.</p><p class="creator-byline">Package intelligence · Compatibility · Permission transparency</p></div>', unsafe_allow_html=True)
        st.caption("Local inspection only. CACE never executes uploaded installers or sends packages to a server.")
        inspect_tab, compare_tab = st.tabs(["Package inspector", "Device compatibility"])
        with inspect_tab:
            uploaded = st.file_uploader("Drop an Android APK or Windows EXE", type=["apk", "exe"], help="Maximum 100 MB. APK binary/text manifests and Windows PE headers are inspected locally. MSI is not supported yet.")
            if uploaded:
                suffix = Path(uploaded.name).suffix.lower()
                if uploaded.size > 100 * 1024 * 1024:
                    st.error("File exceeds the 100 MB inspection limit.")
                else:
                    try:
                        with tempfile.NamedTemporaryFile(suffix=suffix) as temp:
                            temp.write(uploaded.getbuffer())
                            temp.flush()
                            result = inspect_apk(temp.name) if suffix == ".apk" else inspect_pe(temp.name)
                        st.success("Static inspection completed")
                        a, b, d = st.columns(3)
                        a.metric("Package size", f'{result["file_size_bytes"] / 1024**2:.1f} MB')
                        b.metric("Format", "Android APK" if suffix == ".apk" else "Windows EXE")
                        d.metric("Architecture", ", ".join(result["abis"]) if suffix == ".apk" and result["abis"] else result.get("architecture", "Unknown"))
                        if suffix == ".apk":
                            st.subheader(result.get("package_name") or "Android application")
                            x, y, z = st.columns(3)
                            x.metric("Minimum Android SDK", result.get("min_sdk") or "Unknown")
                            y.metric("Target Android SDK", result.get("target_sdk") or "Unknown")
                            z.metric("Manifest", "Decoded" if result["manifest_readable"] else "Unreadable")
                            if result["permissions"]:
                                st.subheader("Permission transparency")
                                st.dataframe(pd.DataFrame([{"Permission": p, "What it may access": result.get("permission_notes", {}).get(p, "Additional permission; review publisher documentation")} for p in result["permissions"]]), use_container_width=True, hide_index=True)
                            else:
                                st.info("No permissions were parsed. This is not proof that the app requests none.")
                            if not result["manifest_readable"]:
                                st.warning("CACE could not decode this manifest. Permission and SDK details remain unknown; this is not proof that the APK has no permissions.")
                        for note in result.get("notes", []):
                            st.caption(note)
                        st.download_button("Export inspection report", json.dumps(result, indent=2), file_name=f"{Path(uploaded.name).stem}-appfit.json", mime="application/json")
                    except (ValueError, OSError, zipfile.BadZipFile, struct.error) as exc:
                        st.error(f"Package inspection failed: {exc}")
            else:
                st.info("Choose a package to inspect. Supported now: Android APK and Windows EXE.")
        with compare_tab:
            st.subheader("Will it meet the declared requirements?")
            st.caption("Use requirements from the official publisher and the target device. Leave unknown values at zero. Android SDK compatibility is based on declared APK metadata, not this PC.")
            left, middle, right = st.columns(3)
            required_ram = left.number_input("Required RAM (GB)", min_value=0.0, value=0.0, step=0.5)
            required_storage = middle.number_input("Required free storage (GB)", min_value=0.0, value=0.0, step=0.5)
            required_cores = right.number_input("Required logical CPU cores", min_value=0, value=0, step=1)
            if st.button("Check compatibility", type="primary"):
                device = {"ram_gb": round(psutil.virtual_memory().total / 1024**3, 2),
                          "storage_gb": round(psutil.disk_usage(str(Path.home())).free / 1024**3, 2),
                          "cpu_cores": psutil.cpu_count(logical=True)}
                requirements = {"ram_gb": required_ram or None, "storage_gb": required_storage or None,
                                "cpu_cores": required_cores or None}
                assessment = assess_requirements(requirements, device)
                st.metric("Compatibility with declared minimums", assessment["status"].replace("_", " ").title(),
                          f'{assessment["score"]}% of known checks passed' if assessment["score"] is not None else "No comparable data")
                st.dataframe(pd.DataFrame(assessment["checks"]), use_container_width=True, hide_index=True)
                st.caption(assessment["disclaimer"])
                st.warning("Meeting minimum requirements does not guarantee smooth performance. Real-world speed depends on software version, drivers, workload and thermal limits.")

    elif page == "Device Compare":
        st.title("Device Comparison")
        st.caption("Compare this device with another device using figures you enter.")
        a, b = st.columns(2)
        with a:
            st.subheader("This device")
            st.metric("RAM", str(hw.ram_total_gb) + " GB")
            st.metric("Logical cores", hw.logical_cores)
        with b:
            st.subheader("Other device")
            other_ram = st.number_input("Other device RAM (GB)", min_value=0.5, max_value=4096.0, value=8.0, step=0.5)
            other_cores = st.number_input("Other device logical cores", min_value=1, max_value=512, value=4)
        comparison = compare_devices(
            {"ram_gb": hw.ram_total_gb, "logical_cores": hw.logical_cores},
            {"ram_gb": other_ram, "logical_cores": other_cores},
        )
        st.write("RAM difference: " + str(comparison["ram_difference_gb"]) + " GB")
        st.write("Logical-core difference: " + str(comparison["logical_core_difference"]))
        st.info(comparison["note"])

    elif page == "Device Intelligence":
        st.title("Device Intelligence")
        st.caption("Readiness guidance, live bottleneck signals, upgrade priorities and a portable report. All analysis stays local.")
        metrics = system_metrics()
        try:
            disk_usage = psutil.disk_usage(str(Path.home()))
            disk = {"percent": disk_usage.percent, "free_gb": round(disk_usage.free / 1024**3, 2)}
        except (OSError, PermissionError):
            disk = {"percent": 0, "free_gb": None}
        score = device_score(hw.__dict__, metrics, disk)
        st.subheader("Transparent device score")
        a, b, c, d = st.columns(4)
        a.metric("Readiness index", f"{score['overall']}/100")
        b.metric("CPU capacity indicator", f"{score['cpu_capacity']}/100")
        c.metric("Memory capacity indicator", f"{score['memory_capacity']}/100")
        d.metric("GPU compute readiness", f"{score['gpu_compute_readiness']}/100")
        st.caption(score["method"] + " CPU/memory indicators use detected capacity bands; GPU score reflects confirmed compute backend availability, not graphics speed.")
        st.write({"Live CPU headroom": f"{score['live_cpu_headroom']}%", "Live memory headroom": f"{score['live_memory_headroom']}%", "System volume used": f"{score['disk_pressure']}%"})
        st.divider()
        st.subheader("Can my PC run this?")
        workload_name = st.selectbox("Choose a workload", list(WORKLOAD_PROFILES), key="device-intel-workload")
        assessment = assess_workload(workload_name, hw.ram_total_gb, hw.logical_cores, hw.cuda_available, hw.directml_available)
        if assessment["level"] == "good":
            st.success(assessment["status"])
        elif assessment["level"] == "caution":
            st.warning(assessment["status"])
        else:
            st.error(assessment["status"])
        st.write(f"Required starting point: {assessment['minimum_ram_gb']} GB RAM and {assessment['minimum_logical_cores']} logical threads. Detected: {hw.ram_total_gb} GB and {hw.logical_cores} threads.")
        for note in assessment["notes"]:
            st.write("• " + note)
        st.caption("This is a conservative rule-based estimate, not a vendor-certified compatibility check.")
        st.divider()
        st.subheader("Bottleneck analyzer")
        findings = analyze_bottlenecks(hw.__dict__, metrics, disk)
        st.dataframe(pd.DataFrame(findings), use_container_width=True, hide_index=True)
        st.divider()
        st.subheader("Smart upgrade advisor")
        upgrades = upgrade_recommendations(hw.__dict__, metrics, disk)
        st.dataframe(pd.DataFrame(upgrades), use_container_width=True, hide_index=True)
        st.caption("Check laptop/desktop upgrade limits, motherboard support, physical clearance, power and software compatibility before purchasing.")
        st.divider()
        st.subheader("Export device health report")
        st.caption("Creates a PDF from the current local hardware and utilization snapshot. No data is uploaded.")
        pdf_data = build_health_pdf(hw.__dict__, metrics, score, findings, upgrades)
        st.download_button("Download PDF health report", data=pdf_data,
                           file_name="CACE-device-health-report.pdf", mime="application/pdf",
                           type="primary")
        st.caption("Created by Rayyan Anwar · CACE")

    elif page == "Benchmark History":
        st.title("Benchmark History")
        records = load_history()
        if records:
            st.caption("Last " + str(len(records)) + " runs stored locally on this computer. Maximum 100 records.")
            rows = []
            for record in records:
                for item in record.get("results", []):
                    rows.append({"Time": record.get("timestamp"), "Type": record.get("kind"), "Backend": item.get("backend"), "GFLOPS": item.get("gflops"), "Elements/sec": item.get("elements_per_second")})
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            st.download_button("Export history JSON", data=json.dumps(records, indent=2), file_name="cace-benchmark-history.json", mime="application/json")
        else:
            st.info("No benchmark history yet. Run a matrix or vector benchmark to create a local record.")
        st.caption("History stays in the local user profile and is not uploaded.")

    elif page == "Benchmarks":
        st.title("Performance Benchmarks")
        st.caption("Measurements run locally. CPU is the default; NVIDIA CUDA and Windows DirectML are optional.")
        available_bytes = psutil.virtual_memory().available
        available_gb = available_bytes / 1024**3
        st.metric("Available system RAM", f"{available_gb:.2f} GB")
        if available_bytes < MIN_BENCHMARK_AVAILABLE_BYTES:
            st.warning("Low-memory protection is active. CACE will pause new benchmarks until at least 768 MiB of RAM is available.")
        size = st.slider("Square matrix dimension", 128, 1024, 256, 128)
        repeats = st.select_slider("Timed repetitions", options=[1, 3, 5], value=1)
        timeout_seconds = st.number_input("Benchmark time limit (seconds)", 5, 180, 45, 15)
        if st.button("▶ Run matrix benchmark", type="primary", disabled=available_bytes < MIN_BENCHMARK_AVAILABLE_BYTES):
            try:
                with st.spinner("Running isolated CPU and available CUDA workloads…"):
                    result = run_matmul(size, repeats, try_cuda=hw.cuda_available,
                                        timeout_seconds=int(timeout_seconds), try_directml=hw.directml_available)
                st.session_state["last_benchmark"] = result
                save_history("matrix", result, hw.__dict__)
            except (TimeoutError, MemoryError, ValueError) as exc:
                st.session_state.pop("last_benchmark", None)
                st.error(str(exc))
        result = st.session_state.get("last_benchmark")
        if result:
            df = pd.DataFrame(result["results"])
            st.dataframe(df, use_container_width=True, hide_index=True)
            fig = px.bar(df, x="backend", y="gflops", title="Measured matrix throughput (GFLOPS)")
            st.plotly_chart(fig, use_container_width=True)
            if result.get("cuda_error"):
                st.warning("CUDA not benchmarked: " + result["cuda_error"])
            if result.get("directml_error"):
                st.warning("DirectML not benchmarked: " + result["directml_error"])
            if st.button("Export benchmark report"):
                p = export_device_report(result, hardware=hw.__dict__, benchmark_name="matrix")
                st.success(f"Saved locally: {p}")
        st.divider()
        st.subheader("Vector processing")
        st.caption("CPU and CUDA results use the same element count and timed repetition count.")
        vsize = st.select_slider("Vector elements", options=[100_000, 250_000, 500_000, 1_000_000], value=100_000)
        if st.button("Run vector benchmark", disabled=psutil.virtual_memory().available < MIN_BENCHMARK_AVAILABLE_BYTES):
            try:
                with st.spinner("Running isolated CPU and available CUDA vector workloads…"):
                    vr = run_vector(vsize, repeats, try_cuda=hw.cuda_available,
                                    timeout_seconds=int(timeout_seconds), try_directml=hw.directml_available)
                st.session_state["last_vector"] = vr
                save_history("vector", vr, hw.__dict__)
            except (TimeoutError, MemoryError, ValueError) as exc:
                st.session_state.pop("last_vector", None)
                st.error(str(exc))
        vector_result = st.session_state.get("last_vector")
        if vector_result:
            st.dataframe(pd.DataFrame(vector_result["results"]), use_container_width=True, hide_index=True)
            if vector_result.get("cuda_error"):
                st.warning("CUDA vector benchmark unavailable: " + vector_result["cuda_error"])
            if vector_result.get("directml_error"):
                st.warning("DirectML vector benchmark unavailable: " + vector_result["directml_error"])
        st.caption("CPU, optional CUDA and DirectML workloads run in separate worker processes. If a workload exceeds the selected time limit, CACE terminates that worker.")

    elif page == "AI Accelerator":
        st.title("AI Accelerator")
        info = device_info()
        st.metric("PyTorch device", info.get("device", "Unavailable"))
        st.caption(f"PyTorch: {info.get('torch_version', 'not installed')}")
        st.metric("GPU compute backend", info.get("backend", "CPU"))
        st.write("Runs a randomly initialized local neural-network inference demonstration. It does not download a model.")
        batch = st.number_input("Batch size", 1, 2048, 128, step=128)
        width = st.number_input("Input width", 8, 2048, 256, step=8)
        if st.button("Run inference demo", type="primary", disabled=psutil.virtual_memory().available < MIN_BENCHMARK_AVAILABLE_BYTES):
            try:
                with st.spinner("Executing tensor inference…"):
                    st.json(tensor_demo(int(batch), int(width)))
            except Exception as exc:
                st.error(str(exc))
        st.divider()
        st.subheader("Load a trusted local model")
        st.caption("Only CACE MLP v1 .safetensors weights are accepted. Pickle-based .pt/.pth files are deliberately rejected.")
        uploaded = st.file_uploader("Choose .safetensors weights", type=["safetensors"], key="safe-model-upload")
        if uploaded is not None and st.button("Load safe model", key="load-safe-model"):
            try:
                model, metadata = load_safetensors_mlp(uploaded.getvalue())
                st.session_state["cace_safe_model"] = model
                st.session_state["cace_safe_model_metadata"] = metadata
                st.success("Safe model loaded into local memory.")
            except Exception as exc:
                st.session_state.pop("cace_safe_model", None)
                st.session_state.pop("cace_safe_model_metadata", None)
                st.error(str(exc))
        metadata = st.session_state.get("cace_safe_model_metadata")
        if metadata:
            st.json(metadata)
            model_batch = st.number_input("Inference batch", 1, 4096, 1, key="safe-model-batch")
            if st.button("Run loaded model", key="run-safe-model",
                          disabled=psutil.virtual_memory().available < MIN_BENCHMARK_AVAILABLE_BYTES):
                try:
                    st.json(run_safetensors_demo(st.session_state["cace_safe_model"],
                                                 metadata["input_width"], int(model_batch)))
                except Exception as exc:
                    st.error(str(exc))
            if psutil.virtual_memory().available < MIN_BENCHMARK_AVAILABLE_BYTES:
                st.warning("Low-memory protection is active. Loaded-model inference is paused until at least 768 MiB of RAM is available.")
            if st.button("Unload model from memory", key="unload-safe-model"):
                st.session_state.pop("cace_safe_model", None)
                st.session_state.pop("cace_safe_model_metadata", None)
                st.rerun()

    elif page == "Monitoring":
        st.title("System Monitoring")
        m = system_metrics()
        g = gpu_metrics()
        a, b, c, d = st.columns(4)
        a.metric("CPU", f"{m['cpu_percent']}%")
        b.metric("RAM", f"{m['ram_percent']}%")
        c.metric("Disk", f"{m['disk_percent']}%" if m["disk_percent"] is not None else "Unavailable")
        d.metric("Uptime", f'{m["uptime_seconds"] // 86400}d {(m["uptime_seconds"] % 86400) // 3600}h')
        if m["battery_available"]:
            st.metric("Battery", f'{m["battery_percent"]}% · {"Plugged in" if m["battery_plugged"] else "On battery"}')
        if "cace_live_samples" not in st.session_state:
            st.session_state.cace_live_samples = []
        if st.button("Capture monitoring sample"):
            st.session_state.cace_live_samples.append({
                "Sample": len(st.session_state.cace_live_samples) + 1,
                "CPU %": m["cpu_percent"],
                "RAM %": m["ram_percent"],
                "Disk %": m["disk_percent"],
            })
            st.session_state.cace_live_samples = st.session_state.cace_live_samples[-60:]
        if st.session_state.cace_live_samples:
            st.subheader("Local monitoring session")
            st.line_chart(pd.DataFrame(st.session_state.cace_live_samples).set_index("Sample"))
            st.caption("Samples stay in this Streamlit session and are not uploaded or saved to disk.")
        if g["available"]:
            x, y, z = st.columns(3)
            x.metric("GPU utilization", f"{g['gpu_percent']}%")
            y.metric("GPU temperature", f"{g['temperature_c']} °C" if g["temperature_c"] is not None else "Unavailable")
            z.metric("VRAM", f"{g['memory_used_mb']} / {g['memory_total_mb']} MB" if g["memory_used_mb"] is not None and g["memory_total_mb"] is not None else "Unavailable")
            st.metric("GPU power", f"{g['power_w']} W" if g["power_w"] is not None else "Unavailable")
            st.caption("Telemetry source: " + g.get("source", "Unknown"))
            if g.get("metric_scope") == "peak 3D engine":
                st.caption("Windows reports the busiest 3D engine counter, not total adapter utilization. Temperature, VRAM and power sensors are unavailable through this fallback.")
        else:
            st.info("NVIDIA telemetry uses NVML. Windows can provide best-effort peak 3D-engine utilization for other adapters; AMD/Intel temperature, VRAM and power sensors remain unavailable. CPU and RAM monitoring remain available.")
        st.caption("Snapshot refreshes when the page reruns. Use the browser refresh or Streamlit rerun control for another sample.")

    elif page == "Diagnostics":
        st.title("System Diagnostics")
        st.json(hw.__dict__)
        st.subheader("Optional GPU compute backends")
        st.write({"CUDA": hw.cuda_available, "DirectML": hw.directml_available, "Selected inference backend": device_info().get("backend", "CPU")})
        st.subheader("Optional NVIDIA CUDA kernel support")
        try:
            from cuda_engine.custom_kernels import numba_cuda_status
            st.json(numba_cuda_status())
        except Exception as exc:
            st.write(f"Numba CUDA status unavailable: {exc}")
        st.subheader("System notes")
        for note in hw.notes:
            st.write("• " + note)
        if not hw.notes:
            st.success("No hardware detection warnings reported.")

    else:
        st.title("Settings")
        st.write("CACE MVP uses conservative workload limits and does not change drivers, clocks, power limits, or system settings.")
        st.write("Dashboard hardware discovery is cached for 120 seconds to avoid repeating native scans and optional PyTorch checks on every interaction.")
        st.write("New benchmarks and inference demos pause when available system RAM falls below 768 MiB.")
        st.write("Benchmark matrix limit: 4096 × 4096")
        st.write("Vector limit: 10,000,000 elements")
        st.write("Data retention: benchmark exports are saved locally only.")
        st.write("NVIDIA GPU and CUDA are not required. CACE runs CPU benchmarks without them. Windows DirectML can optionally accelerate AI inference and isolated matrix/vector benchmarks on compatible adapters. AMD/Intel/Apple inventory alone is not proof of compute support.")

    st.markdown('<div style="margin-top:2.5rem;padding:1rem 0;border-top:1px solid rgba(116,151,198,.18);color:#9aacc7;font-size:.8rem;text-align:center">CACE · Created and maintained by <a href="https://rayyan-anwar.github.io/Portfolio/" target="_blank" rel="noopener noreferrer" style="color:#9bc5ff;font-weight:700;text-decoration:none">Rayyan Anwar</a> · <a href="https://github.com/rayyan-anwar/CACE" target="_blank" rel="noopener noreferrer" style="color:#9bc5ff;text-decoration:none">Open source project</a></div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
