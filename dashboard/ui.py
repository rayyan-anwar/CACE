# Copyright (c) 2026 Rayyan Anwar
import json
from pathlib import Path
import streamlit as st
import plotly.express as px
import pandas as pd
import psutil
from core.hardware import detect_hardware
from monitoring.metrics import system_metrics, gpu_metrics
from benchmark.runner import run_matmul, run_vector
from ai_engine.accelerator import device_info, tensor_demo, load_safetensors_mlp, run_safetensors_demo
from reports.export import export_report
from reports.health_pdf import build_health_pdf
from core.device_intelligence import (SOFTWARE_PROFILES, assess_software, compare_devices, estimate_model_memory, health_status, assess_bottlenecks, device_score, upgrade_advice)
from reports.history import load_history, save_history
from core.workload_advisor import PROFILES as WORKLOAD_PROFILES, assess_workload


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
    page = st.sidebar.radio("WORKSPACE", ["Overview", "Device Health", "Can My PC Run This?", "Bottleneck Analyzer", "Smart Upgrade Advisor", "Device Score", "Health Report (PDF)", "Workload Advisor", "AI Model Estimator", "Software Checker", "Device Compare", "Benchmark History", "Benchmarks", "AI Accelerator", "Monitoring", "Diagnostics", "Settings"])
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
        st.subheader("Storage snapshot")
        try:
            disk = psutil.disk_usage(str(Path.home()))
            a, b = st.columns(2)
            a.metric("Free disk space", str(round(disk.free / 1024**3, 2)) + " GB")
            b.metric("Disk usage", str(disk.percent) + "%")
            if disk.percent >= 90:
                st.warning("Disk space is running low. Review large files before starting heavy workloads.")
        except (OSError, PermissionError):
            st.caption("Storage information is unavailable for the current user path.")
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

    elif page == "Can My PC Run This?":
        st.title("Can My PC Run This?")
        st.caption("A transparent first-pass check using detected RAM, CPU threads and available compute backend.")
        choices = list(WORKLOAD_PROFILES) + [profile.name for profile in SOFTWARE_PROFILES]
        selected = st.selectbox("Choose software or workload", choices)
        if selected in WORKLOAD_PROFILES:
            result = assess_workload(selected, hw.ram_total_gb, hw.logical_cores, hw.cuda_available, hw.directml_available)
            status, notes = result["status"], result["notes"]
            minimum = result["minimum_ram_gb"]
        else:
            profile = next(item for item in SOFTWARE_PROFILES if item.name == selected)
            result = assess_software(profile, hw.ram_total_gb, hw.logical_cores)
            status, notes, minimum = result["status"], [result["note"]], result["minimum_ram_gb"]
        if status == "Good starting point": st.success(status)
        elif status == "Possible with constraints": st.warning(status)
        else: st.error(status)
        a, b, c = st.columns(3)
        a.metric("Detected RAM", f"{hw.ram_total_gb} GB")
        b.metric("Logical CPU threads", hw.logical_cores)
        c.metric("Minimum RAM guideline", f"{minimum} GB")
        for note in notes: st.write(note)
        st.caption("Heuristic screening only. Check the software vendor's current requirements before installing or purchasing. This does not test the software itself.")

    elif page == "Bottleneck Analyzer":
        st.title("Bottleneck Analyzer")
        st.caption("Current resource-pressure snapshot. Re-run while the slow workload is active for useful context.")
        metrics = system_metrics()
        disk = psutil.disk_usage(str(Path.home()))
        gpu = gpu_metrics()
        gpu_load = gpu.get("gpu_percent") if gpu.get("available") else None
        result = assess_bottlenecks(metrics["cpu_percent"], metrics["ram_percent"], disk.percent, gpu_load)
        st.subheader("Primary constraint")
        st.metric("Highest reported pressure", result["primary_constraint"])
        st.dataframe(pd.DataFrame(result["readings"]), use_container_width=True, hide_index=True)
        for note in result["recommendations"]: st.warning(note)
        st.info(result["caveat"])
        if gpu_load is None: st.caption("GPU utilization is omitted because no reliable telemetry source is available.")

    elif page == "Smart Upgrade Advisor":
        st.title("Smart Upgrade Advisor")
        st.caption("Prioritized guidance based on detected capacity. No product or price claims.")
        workload = st.selectbox("Primary workload", ["general", "AI", "3D", "video"])
        free_disk = psutil.disk_usage(str(Path.home())).free / 1024**3
        advice = upgrade_advice(hw.ram_total_gb, hw.logical_cores, hw.physical_cores, free_disk, workload,
                                hw.vram_total_mb / 1024 if hw.vram_total_mb else None)
        for item in advice:
            with st.container(border=True):
                st.markdown(f"**{item['priority']} · {item['upgrade']}**")
                st.write(item["suggestion"])
                st.caption(item["reason"])
        st.caption("Before buying, confirm motherboard, laptop upgrade limits, PSU, physical clearance and exact workload requirements. Upgradeability is not inferred.")

    elif page == "Device Score":
        st.title("Transparent Device Score")
        metrics = system_metrics()
        score = device_score(hw.ram_total_gb, hw.logical_cores, hw.physical_cores,
                             hw.vram_total_mb / 1024 if hw.vram_total_mb else None,
                             metrics["cpu_percent"], metrics["ram_percent"])
        a, b, c, d = st.columns(4)
        a.metric("Overall readiness", f'{score["overall_readiness"]}/100')
        b.metric("CPU capability", f'{score["cpu_capability"]}/100')
        c.metric("Memory capacity", f'{score["memory_capacity"]}/100')
        d.metric("Graphics memory", f'{score["graphics_memory"]}/100' if score["graphics_memory"] is not None else "Not scored")
        if score["current_headroom"] is not None: st.metric("Current headroom snapshot", f'{score["current_headroom"]}/100')
        st.info(score["method"])
        st.warning("This is a capacity indicator, not a measured benchmark, gaming FPS estimate or universal device ranking. Graphics score is omitted when dedicated VRAM is not reported.")

    elif page == "Health Report (PDF)":
        st.title("Download Device Health Report")
        metrics = system_metrics()
        disk = psutil.disk_usage(str(Path.home()))
        live = {"cpu_percent": metrics["cpu_percent"], "ram_percent": metrics["ram_percent"], "free_disk_gb": round(disk.free / 1024**3, 2)}
        gpu = gpu_metrics()
        bottlenecks = assess_bottlenecks(live["cpu_percent"], live["ram_percent"], disk.percent,
                                         gpu.get("gpu_percent") if gpu.get("available") else None)
        score = device_score(hw.ram_total_gb, hw.logical_cores, hw.physical_cores,
                             hw.vram_total_mb / 1024 if hw.vram_total_mb else None,
                             live["cpu_percent"], live["ram_percent"])
        upgrades = upgrade_advice(hw.ram_total_gb, hw.logical_cores, hw.physical_cores,
                                  live["free_disk_gb"], "general", hw.vram_total_mb / 1024 if hw.vram_total_mb else None)
        st.write("The PDF is generated locally. Review it before sharing; hardware details may identify your device.")
        report = build_health_pdf(hw.__dict__, live, score, bottlenecks, upgrades)
        st.download_button("Download PDF health report", report, file_name="CACE-device-health-report.pdf", mime="application/pdf", type="primary")
        st.caption("Created by Rayyan Anwar · CACE · No report is uploaded automatically.")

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
                p = export_report(result, hardware=hw.__dict__)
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
        a, b, c = st.columns(3)
        a.metric("CPU", f"{m['cpu_percent']}%")
        b.metric("RAM", f"{m['ram_percent']}%")
        c.metric("RAM used", f"{m['ram_used_gb']} / {m['ram_total_gb']} GB")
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
