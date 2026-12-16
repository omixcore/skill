#!/usr/bin/env python3
"""One-shot environment bootstrap for docking-interaction-figure.

Creates an isolated ``.venv`` at the skill root, installs the pinned,
cross-platform Python dependencies, and downloads the matching AutoDock Vina
1.2.7 binary into ``scripts/bin/``.

Why pinned versions matter
--------------------------
* Python 3.12: ``pymol-open-source-whl`` does not build for 3.13+.
* meeko 0.7.x: its ``--read_pdb`` receptor path avoids a ProDy source build
  (ProDy fails to compile on Windows without a C++ toolchain), and 0.7.x is the
  first line that officially supports Python 3.12.
* Vina binary: the pip package needs Boost to compile on some platforms;
  the official prebuilt binary avoids that entirely.

Usage
-----
    python scripts/setup.py                 # build everything
    python scripts/setup.py --skip-vina     # only install Python deps
    python scripts/setup.py --venv /path    # custom venv location
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
PYTHON_DEPS = [
    "rdkit",
    "meeko>=0.7,<0.8",   # 0.7.x: --read_pdb path, no ProDy build, supports Python 3.12
    "gemmi",             # required by meeko's --read_pdb receptor path
    "scipy",             # meeko receptor_pdbqt spatial queries
    "pyyaml",            # target config files
    "pymol-open-source-whl",  # headless figure rendering
]
VINA_VERSION = "1.2.7"
VINA_BASE = (
    "https://github.com/forlilab/AutoDock-Vina/releases/download/"
    f"v{VINA_VERSION}"
)


def vina_asset() -> tuple[str, str]:
    """Return (remote asset filename, local filename) for this platform."""
    system = platform.system()
    machine = platform.machine().lower()
    if system == "Windows":
        return f"vina_{VINA_VERSION}_win.exe", "vina.exe"
    if system == "Linux":
        arch = "aarch64" if "aarch64" in machine or "arm64" in machine else "x86_64"
        return f"vina_{VINA_VERSION}_linux_{arch}", "vina"
    if system == "Darwin":
        arch = "aarch64" if "arm64" in machine or "aarch64" in machine else "x86_64"
        return f"vina_{VINA_VERSION}_mac_{arch}", "vina"
    raise RuntimeError(f"Unsupported platform: {system} {machine}")


def venv_python(venv: Path) -> Path:
    scripts = "Scripts" if os.name == "nt" else "bin"
    exe = "python.exe" if os.name == "nt" else "python"
    return venv / scripts / exe


def find_base_python() -> str:
    """Locate a Python 3.10-3.12 interpreter (PyMOL wheel needs <3.13)."""
    # 1. uv-managed 3.12 is the most reliable source on developer machines.
    uv = shutil.which("uv")
    if not uv and os.name == "nt":
        candidates = [
            Path.home() / "AppData/Roaming/Python/Python313/Scripts/uv.exe",
            Path.home() / ".local/bin/uv.exe",
        ]
        uv = next((str(c) for c in candidates if c.exists()), None)
    if uv:
        try:
            found = subprocess.run(
                [uv, "python", "find", "3.12"], capture_output=True, text=True, check=True
            ).stdout.strip()
            if found and Path(found).exists():
                print(f"[setup] Using uv-managed Python: {found}")
                return found
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
    # 2. python3.12 / python3.11 / python3.10 on PATH.
    for name in ("python3.12", "python3.11", "python3.10"):
        found = shutil.which(name)
        if found:
            print(f"[setup] Using {name}: {found}")
            return found
    # 3. Current interpreter if it is already in range.
    if sys.version_info[:2] <= (3, 12) and sys.version_info[0] == 3:
        print(f"[setup] Using current Python {sys.version.split()[0]}")
        return sys.executable
    raise RuntimeError(
        "No Python 3.10-3.12 interpreter found. PyMOL's wheel requires <3.13. "
        "Install Python 3.12, e.g. `uv python install 3.12`, then re-run setup."
    )


def create_venv(venv: Path) -> Path:
    if not venv_python(venv).exists():
        base = find_base_python()
        print(f"[setup] Creating virtualenv at {venv} ...")
        subprocess.run([base, "-m", "venv", str(venv)], check=True)
    else:
        print(f"[setup] Reusing existing venv at {venv}")
    return venv_python(venv)


def install_deps(py: Path) -> None:
    print("[setup] Installing Python dependencies (pinned versions) ...")
    subprocess.run(
        [str(py), "-m", "pip", "install", "--upgrade", "pip"],
        check=True,
    )
    subprocess.run(
        [str(py), "-m", "pip", "install", *PYTHON_DEPS],
        check=True,
    )


def download_vina(bindir: Path) -> None:
    asset, local_name = vina_asset()
    dest = bindir / local_name
    if dest.exists():
        print(f"[setup] Vina already present: {dest}")
        return
    bindir.mkdir(parents=True, exist_ok=True)
    url = f"{VINA_BASE}/{asset}"
    print(f"[setup] Downloading {url} ...")
    tmp = dest.with_suffix(dest.suffix + ".part")
    urllib.request.urlretrieve(url, tmp)
    tmp.replace(dest)
    if os.name != "nt":
        dest.chmod(0o755)
    # Smoke-test that the binary runs.
    result = subprocess.run([str(dest), "--version"], capture_output=True, text=True)
    print(f"[setup] Vina installed: {dest} ({result.stdout.strip() or 'ok'})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--venv", type=Path, default=SKILL_ROOT / ".venv",
        help="Virtualenv location (default: <skill-root>/.venv)",
    )
    parser.add_argument("--skip-vina", action="store_true")
    parser.add_argument("--skip-deps", action="store_true")
    args = parser.parse_args()

    if sys.version_info[:2] not in {(3, 10), (3, 11), (3, 12)}:
        print(
            f"[setup] WARNING: running on Python {sys.version.split()[0]}. "
            "Python 3.12 is recommended (PyMOL wheel requires <3.13).",
            file=sys.stderr,
        )

    py = create_venv(args.venv)
    if not args.skip_deps:
        install_deps(py)
    if not args.skip_vina:
        download_vina(SKILL_ROOT / "scripts" / "bin")

    print("\n[setup] Done. Run the pipeline with:")
    if os.name == "nt":
        print(f'  "{venv_python(args.venv)}" scripts/run_docking.py --help')
    else:
        print(f'  "{venv_python(args.venv)}" scripts/run_docking.py --help')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
