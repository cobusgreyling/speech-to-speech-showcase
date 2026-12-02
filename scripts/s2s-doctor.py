#!/usr/bin/env python3
"""Read-only clinic for a Hugging Face speech-to-speech setup.

The script never installs packages, never downloads weights, and never opens
the microphone. It prints what this interpreter can see and points at a
heading in SELF-HELP.md.

Exit codes:
  0  nothing to fix
  1  warnings only
  2  at least one blocker

Examples:
  python3 scripts/s2s-doctor.py
  python3 scripts/s2s-doctor.py --paste
  python3 scripts/s2s-doctor.py --json
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
from pathlib import Path


GUIDE = "SELF-HELP.md"
MIN_PYTHON = (3, 11)
MAX_PYTHON_EXCLUSIVE = (3, 15)
GIB = 1024**3


class Finding:
    def __init__(self, level: str, code: str, message: str, anchor: str = "") -> None:
        self.level = level  # ok, warn, stop
        self.code = code
        self.message = message
        self.anchor = anchor

    def to_json(self) -> dict:
        return {
            "level": self.level,
            "code": self.code,
            "message": self.message,
            "anchor": self.anchor,
        }


def shorten(text: str) -> str:
    home = str(Path.home())
    return text.replace(home, "~")


def run_capture(argv: list[str], timeout: float = 3) -> str | None:
    try:
        completed = subprocess.run(
            argv,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if completed.returncode != 0:
        return None
    return completed.stdout.strip()


def memory_bytes() -> int | None:
    system = sys.platform
    if system == "darwin":
        raw = run_capture(["sysctl", "-n", "hw.memsize"])
        if raw and raw.isdigit():
            return int(raw)
        return None
    if system.startswith("linux"):
        try:
            for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
                if line.startswith("MemTotal:"):
                    return int(line.split()[1]) * 1024
        except OSError:
            return None
    return None


def cpu_brand() -> str:
    if sys.platform == "darwin":
        brand = run_capture(["sysctl", "-n", "machdep.cpu.brand_string"])
        if brand:
            return brand
    return platform.processor() or platform.machine()


def huggingface_home() -> Path:
    if os.environ.get("HF_HOME"):
        return Path(os.environ["HF_HOME"]).expanduser()
    return Path.home() / ".cache" / "huggingface"


def port_open(host: str, port: int) -> bool:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(0.4)
    try:
        sock.connect((host, port))
    except OSError:
        return False
    finally:
        sock.close()
    return True


def package_version() -> str | None:
    try:
        from importlib.metadata import PackageNotFoundError, version
    except ImportError:  # pragma: no cover - py3.7 and older
        return None
    try:
        return version("speech-to-speech")
    except PackageNotFoundError:
        return None


def nvidia_summary() -> str | None:
    if shutil.which("nvidia-smi") is None:
        return None
    raw = run_capture(
        [
            "nvidia-smi",
            "--query-gpu=name,memory.total",
            "--format=csv,noheader",
        ]
    )
    return raw or None


def check_python(findings: list[Finding]) -> None:
    vi = sys.version_info
    impl = platform.python_implementation()
    shown = f"{impl} {vi.major}.{vi.minor}.{vi.micro}"
    if impl != "CPython":
        findings.append(
            Finding(
                "warn",
                "python-impl",
                f"{shown}. Upstream tests CPython. Wheels may be missing for this runtime.",
                "python-cannot-run-the-package",
            )
        )
    if vi < MIN_PYTHON:
        findings.append(
            Finding(
                "stop",
                "python-old",
                f"{shown} is below 3.11. Create the virtual environment with Python 3.11.",
                "python-cannot-run-the-package",
            )
        )
        return
    if vi >= MAX_PYTHON_EXCLUSIVE:
        findings.append(
            Finding(
                "stop",
                "python-new",
                f"{shown} is newer than the supported range (3.11–3.14). ONNX Runtime wheels are the usual blocker.",
                "python-cannot-run-the-package",
            )
        )
        return
    findings.append(Finding("ok", "python", f"{shown} is inside the supported range."))
    if sys.platform == "darwin" and vi >= (3, 13):
        findings.append(
            Finding(
                "warn",
                "kokoro-python",
                "Kokoro on macOS needs Python 3.11 or 3.12. The default Qwen3-TTS voice does not.",
                "python-cannot-run-the-package",
            )
        )


def check_machine(findings: list[Finding]) -> None:
    machine = platform.machine()
    ram = memory_bytes()
    ram_text = f"{ram / GIB:.1f} GB" if ram else "unknown RAM"
    findings.append(
        Finding(
            "ok",
            "machine",
            f"{sys.platform} {machine}, {ram_text}, {cpu_brand()}",
        )
    )
    apple = sys.platform == "darwin" and machine in {"arm64", "aarch64"}
    if apple:
        if ram is not None and ram < 15 * GIB:
            findings.append(
                Finding(
                    "warn",
                    "mac-memory",
                    "Apple Silicon with under 16 GB. The default 4-bit 4B model is the one to keep; larger models will swap.",
                    "replies-are-slow",
                )
            )
        else:
            findings.append(
                Finding(
                    "ok",
                    "mac-path",
                    "Apple Silicon uses the MLX build of Qwen3.5-4B. Plan on about 16 GB of unified memory.",
                )
            )
    elif sys.platform == "darwin":
        findings.append(
            Finding(
                "warn",
                "intel-mac",
                "Intel Macs take the Transformers CPU path. Replies will be slow.",
                "replies-are-slow",
            )
        )

    gpu = nvidia_summary()
    if gpu:
        findings.append(Finding("ok", "nvidia", "NVIDIA GPU: " + gpu.replace("\n", "; ")))
        findings.append(
            Finding(
                "warn",
                "cuda-wheel",
                "The default Linux Qwen3-TTS wheel targets CUDA 12.8 and a recent glibc. A driver mismatch fails when the voice loads, not during pip.",
                "tts-or-cuda-wheel-failed",
            )
        )
    elif sys.platform.startswith("linux"):
        findings.append(
            Finding(
                "warn",
                "cpu-linux",
                "No nvidia-smi on PATH. The language model will run on CPU unless another accelerator is visible to PyTorch.",
                "replies-are-slow",
            )
        )
        check_linux_audio(findings)
    elif sys.platform.startswith("win"):
        findings.append(
            Finding(
                "warn",
                "windows-ci",
                "Windows is outside the upstream compatibility matrix. Activate with .venv\\Scripts\\Activate.ps1.",
                "installation-failed",
            )
        )


def check_linux_audio(findings: list[Finding]) -> None:
    listed = run_capture(["ldconfig", "-p"], timeout=4)
    if listed is None:
        return
    missing = [
        name
        for name in ("libportaudio.so.2", "libsndfile.so.1")
        if name not in listed
    ]
    if missing:
        findings.append(
            Finding(
                "stop",
                "linux-audio-libs",
                "Missing " + ", ".join(missing) + ". Install them with: sudo apt-get install libportaudio2 libsndfile1",
                "installation-failed",
            )
        )
    else:
        findings.append(Finding("ok", "linux-audio-libs", "libportaudio and libsndfile are visible to ldconfig."))


def check_environment(findings: list[Finding]) -> None:
    in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    if in_venv:
        findings.append(Finding("ok", "venv", "This interpreter is inside a virtual environment (" + shorten(sys.prefix) + ")."))
    else:
        findings.append(
            Finding(
                "warn",
                "no-venv",
                "This interpreter is not a virtual environment. Install speech-to-speech into a venv created with Python 3.11.",
                "the-command-is-not-found",
            )
        )

    binary = shutil.which("speech-to-speech")
    installed = package_version()
    if installed and binary:
        findings.append(
            Finding(
                "ok",
                "installed",
                f"speech-to-speech {installed} is importable here, and the console script is {shorten(binary)}.",
            )
        )
    elif installed and not binary:
        findings.append(
            Finding(
                "warn",
                "no-script",
                f"speech-to-speech {installed} is installed in this interpreter, but the console script is not on PATH. Activate the virtual environment.",
                "the-command-is-not-found",
            )
        )
    elif binary and not installed:
        findings.append(
            Finding(
                "warn",
                "other-interpreter",
                "A speech-to-speech script is on PATH (" + shorten(binary) + ") but this interpreter does not have the package. Activate the environment you installed into.",
                "the-command-is-not-found",
            )
        )
    else:
        findings.append(
            Finding(
                "warn",
                "not-installed",
                "speech-to-speech is not installed in this interpreter. Follow QUICKSTART.md once Python is 3.11 or newer.",
                "the-command-is-not-found",
            )
        )

    offline = os.environ.get("HF_HUB_OFFLINE", "")
    cache = huggingface_home()
    cache_exists = cache.exists()
    if offline == "1" and not cache_exists:
        findings.append(
            Finding(
                "stop",
                "offline-empty",
                "HF_HUB_OFFLINE=1 and the Hugging Face cache does not exist yet. Run once without that variable.",
                "offline-mode-fails",
            )
        )
    elif offline == "1":
        findings.append(
            Finding(
                "warn",
                "offline",
                "HF_HUB_OFFLINE=1. Only configurations you have already downloaded can start. Cache: " + shorten(str(cache)),
                "offline-mode-fails",
            )
        )
    else:
        findings.append(Finding("ok", "online", "HF_HUB_OFFLINE is unset. The first launch can download weights."))

    for key in ("HF_TOKEN", "OPENAI_API_KEY", "OPENROUTER_API_KEY"):
        if os.environ.get(key):
            findings.append(Finding("ok", "secret-present", key + " is set. The value is not shown."))

    try:
        free = shutil.disk_usage(Path.home()).free
    except OSError:
        free = None
    if free is not None and free < 10 * GIB:
        findings.append(
            Finding(
                "warn",
                "disk",
                f"About {free / GIB:.1f} GB free under the home directory. The default weights need more room than a tight disk allows.",
                "still-loading",
            )
        )
    elif free is not None:
        findings.append(Finding("ok", "disk", f"About {free / GIB:.0f} GB free under the home directory."))

    if port_open("127.0.0.1", 8765):
        findings.append(
            Finding(
                "warn",
                "port-busy",
                "Something is already accepting TCP connections on 127.0.0.1:8765. A new server cannot bind that port.",
                "the-port-is-taken",
            )
        )
    else:
        findings.append(Finding("ok", "port-free", "Port 8765 on 127.0.0.1 is free."))

    if sys.platform == "darwin":
        findings.append(
            Finding(
                "ok",
                "mic-permission",
                "macOS microphone permission is invisible to this script. Allow the terminal app under System Settings → Privacy & Security → Microphone if a ready session hears nothing.",
            )
        )


def render_text(findings: list[Finding]) -> str:
    lines = [
        "speech-to-speech doctor",
        f"interpreter: {shorten(sys.executable)}",
        f"guide: {GUIDE}",
        "",
    ]
    labels = {"ok": " ok ", "warn": "warn", "stop": "stop"}
    for item in findings:
        lines.append(f"[{labels.get(item.level, item.level)}] {item.message}")
        if item.anchor and item.level != "ok":
            lines.append(f"       {GUIDE}#{item.anchor}")
    stops = sum(1 for item in findings if item.level == "stop")
    warns = sum(1 for item in findings if item.level == "warn")
    lines.append("")
    lines.append(f"{stops} blocker(s), {warns} warning(s)")
    if stops:
        lines.append("Fix the blockers, then run the doctor again.")
    elif warns:
        lines.append("Warnings are worth reading. The quick start can still be the next step.")
    else:
        lines.append("Nothing blocking. Continue with QUICKSTART.md.")
    return "\n".join(lines)


def exit_code(findings: list[Finding]) -> int:
    if any(item.level == "stop" for item in findings):
        return 2
    if any(item.level == "warn" for item in findings):
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only speech-to-speech environment clinic.")
    parser.add_argument("--json", action="store_true", help="Print findings as JSON.")
    parser.add_argument(
        "--paste",
        action="store_true",
        help="Print a redacted report inside a Markdown fence.",
    )
    args = parser.parse_args(argv)

    findings: list[Finding] = []
    check_python(findings)
    check_machine(findings)
    check_environment(findings)
    code = exit_code(findings)

    if args.json:
        json.dump(
            {
                "exit_code": code,
                "interpreter": shorten(sys.executable),
                "findings": [item.to_json() for item in findings],
            },
            sys.stdout,
            indent=2,
        )
        sys.stdout.write("\n")
        return code

    text = render_text(findings)
    if args.paste:
        print("```text")
        print(text)
        print("```")
        print()
        print("Home paths are shortened. Token values are omitted. Remove transcripts before you post this.")
        return code

    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
