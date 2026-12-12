#!/usr/bin/env bash
# Copyright (c) 2026 Rayyan Anwar
set -Eeuo pipefail
cd "$(dirname "$0")"
echo "CACE — Compute Analysis & Evaluation"
echo "CPU-first local dashboard; NVIDIA GPU is optional."
PYTHON=""
for candidate in python3.12 python3.11 python3; do
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; raise SystemExit(sys.version_info[:2] not in ((3,11),(3,12)))' 2>/dev/null; then
    PYTHON="$(command -v "$candidate")"
    break
  fi
done
if [[ -z "$PYTHON" ]]; then
  echo "Python 3.11 or 3.12 is required. Install it, then rerun this script." >&2
  exit 1
fi
if [[ ! -x .venv/bin/python ]]; then
  "$PYTHON" -m venv .venv
fi
VENV_PY="$PWD/.venv/bin/python"
"$VENV_PY" -c 'import sys; raise SystemExit(sys.version_info[:2] not in ((3,11),(3,12)))' || {
  echo "The existing .venv uses an unsupported Python version. Remove .venv and retry." >&2
  exit 1
}
if ! "$VENV_PY" -c 'import streamlit, psutil, numpy, pandas, plotly' >/dev/null 2>&1; then
  "$VENV_PY" -m pip install --upgrade pip
  "$VENV_PY" -m pip install -r requirements-cpu.txt
fi
exec "$VENV_PY" -m streamlit run app.py --server.headless true
