# Copyright (c) 2026 Rayyan Anwar
import streamlit as st
import plotly.express as px
import pandas as pd
import psutil
from core.hardware import detect_hardware
from monitoring.metrics import system_metrics, gpu_metrics
from benchmark.runner import run_matmul, run_vector
from ai_engine.accelerator import device_info, tensor_demo, load_safetensors_mlp, run_safetensors_demo
from reports.export import export_report
from core.workload_advisor import PROFILES, assess_workload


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
    page = st.sidebar.radio("WORKSPACE", ["Overview", "Workload Advisor", "Benchmarks", "AI Accelerator",
                                           "Monitoring", "Diagnostics", "Settings"])
    st.sidebar.markdown("---")
    st.sidebar.caption("Local processing · No cloud uploads")
    hw = cached_hardware_info()

    if page == "Overview":
        st.markdown('<div class="hero"><h1>Compute Analysis & Evaluation</h1><p class="muted">CPU-first performance workspace · GPU acceleration is optional</p></div>', unsafe_allow_html=True)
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
        st.info("CPU mode is fully supported. NVIDIA CUDA is optional and is not required to analyze the device or run CPU benchmarks.")
        st.subheader("Quick system snapshot")
        m = system_metrics()
        a, b = st.columns(2)
        a.metric("CPU utilization", f"{m['cpu_percent']}%")
        b.metric("RAM utilization", f"{m['ram_percent']}%")

    elif page == "Workload Advisor":
        st.title("Workload Readiness Advisor")
        st.caption("Estimate which common workloads suit this device. Results are conservative guidance, not a benchmark or compatibility guarantee.")
        workload = st.selectbox("Choose a workload", list(PROFILES))
        assessment = assess_workload(workload, hw.ram_total_gb, hw.logical_cores, hw.cuda_available)
        if assessment["level"] == "good":
            st.success(assessment["status"])
        elif assessment["level"] == "caution":
            st.warning(assessment["status"])
        else:
            st.error(assessment["status"])
        a, b, c = st.columns(3)
        a.metric("Detected RAM", str(assessment["detected_ram_gb"]) + " GB")
        b.metric("Logical CPU cores", assessment["logical_cores"])
        c.metric("Minimum RAM guidance", str(assessment["minimum_ram_gb"]) + " GB")
        st.subheader("What this estimate means")
        st.write(assessment["notes"][0])
        st.caption(assessment["notes"][1])
        st.write("Recommended RAM: " + str(assessment["recommended_ram_gb"]) + " GB")
        st.write("Minimum logical cores used by this estimate: " + str(assessment["minimum_logical_cores"]))
        for note in assessment["notes"][2:]:
            st.info(note)
        st.caption("CACE does not install software, download models, change system settings or claim GPU acceleration based only on adapter detection.")

    elif page == "Benchmarks":
        st.title("Performance Benchmarks")
        st.caption("Measurements run locally. CPU is the default backend; NVIDIA CUDA is optional.")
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
                                        timeout_seconds=int(timeout_seconds))
                st.session_state["last_benchmark"] = result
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
                                    timeout_seconds=int(timeout_seconds))
                st.session_state["last_vector"] = vr
            except (TimeoutError, MemoryError, ValueError) as exc:
                st.session_state.pop("last_vector", None)
                st.error(str(exc))
        vector_result = st.session_state.get("last_vector")
        if vector_result:
            st.dataframe(pd.DataFrame(vector_result["results"]), use_container_width=True, hide_index=True)
            if vector_result.get("cuda_error"):
                st.warning("CUDA vector benchmark unavailable: " + vector_result["cuda_error"])
        st.caption("CPU and optional CUDA workloads run in separate worker processes. If a workload exceeds the selected time limit, CACE terminates that worker.")

    elif page == "AI Accelerator":
        st.title("AI Accelerator")
        info = device_info()
        st.metric("PyTorch device", info.get("device", "Unavailable"))
        st.caption(f"PyTorch: {info.get('torch_version', 'not installed')}")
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
            z.metric("VRAM", f"{g['memory_used_mb']} / {g['memory_total_mb']} MB")
            st.metric("GPU power", f"{g['power_w']} W" if g["power_w"] is not None else "Unavailable")
        else:
            st.info("GPU telemetry is optional and currently supports NVIDIA NVML only. CPU and RAM monitoring remain available without an NVIDIA GPU.")
        st.caption("Snapshot refreshes when the page reruns. Use the browser refresh or Streamlit rerun control for another sample.")

    elif page == "Diagnostics":
        st.title("System Diagnostics")
        st.json(hw.__dict__)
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
        st.write("NVIDIA GPU and CUDA are not required. CACE runs CPU benchmarks without them. AMD/Intel/Apple adapters are inventoried where the OS exposes them; native GPU compute is not claimed unless a supported backend is available.")


if __name__ == "__main__":
    main()
