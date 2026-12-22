# Copyright (c) 2026 Rayyan Anwar
"""Coverage-guided fuzz target for untrusted APK/Android manifest parsing.

Run with: python tools/fuzz_appfit.py -max_total_time=600
Atheris is an optional development dependency; it is not required by CACE.
"""
from __future__ import annotations

import os
import struct
import sys
import tempfile
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

_FUZZ_PATH: str | None = None
_INSPECT_APK = None


def TestOneInput(data: bytes) -> None:
    """Feed arbitrary bytes through the complete read-only APK inspection path."""
    if len(data) > 1024 * 1024:
        return
    if _FUZZ_PATH is None or _INSPECT_APK is None:
        raise RuntimeError("Fuzz target was not initialized")

    with open(_FUZZ_PATH, "wb") as package:
        package.write(data)

    try:
        _INSPECT_APK(_FUZZ_PATH)
    except (
        ValueError,
        OSError,
        zipfile.BadZipFile,
        zipfile.LargeZipFile,
        RuntimeError,
        EOFError,
        struct.error,
        zlib.error,
        NotImplementedError,
    ):
        # Malformed/unrecognized package data is an expected fuzz outcome.
        # Unexpected exceptions deliberately escape and fail the fuzz run.
        pass


def main() -> None:
    global _FUZZ_PATH, _INSPECT_APK
    try:
        import atheris
    except ImportError as exc:
        raise SystemExit(
            "Atheris is optional. Install it with: python -m pip install atheris"
        ) from exc

    # Import the parser under Atheris instrumentation so mutations are guided
    # by coverage inside the actual parser rather than only the harness.
    with atheris.instrument_imports():
        from core.appfit import inspect_apk

    _INSPECT_APK = inspect_apk

    with tempfile.TemporaryDirectory(prefix="cace-appfit-fuzz-") as temp_dir:
        _FUZZ_PATH = os.path.join(temp_dir, "input.apk")
        corpus = os.path.join(temp_dir, "corpus")
        os.makedirs(corpus)
        seed = os.path.join(corpus, "minimal-apk.zip")
        with zipfile.ZipFile(seed, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.writestr("AndroidManifest.xml", b'<manifest package="cace.fuzz"/>')

        # Pass the generated seed corpus explicitly. Without this positional
        # argument libFuzzer starts empty and never exercises a valid APK.
        fuzz_args = [sys.argv[0], corpus, *sys.argv[1:]]
        atheris.Setup(fuzz_args, TestOneInput, enable_python_coverage=True)
        atheris.Fuzz()


if __name__ == "__main__":
    main()
