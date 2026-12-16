"""Step 3: run AutoDock Vina and parse affinities with the sanity checks that matter."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Pose:
    ligand: str
    rank: int
    affinity: float
    rmsd_lb: float
    rmsd_ub: float

    @property
    def ligand_efficiency(self, heavy_atoms: int) -> float:
        return self.affinity / max(heavy_atoms, 1)


import os
import sys


def _find_exe(name: str) -> Path:
    """Resolve a bundled binary or console script across Windows/POSIX.

    Search order: project ``bin/`` (bundled Vina), the active interpreter's
    script directory (Meeko console scripts), then PATH. Both ``.exe`` and
    extensionless names are tried so the same code works on every platform.
    """
    import shutil

    exe_names = [name]
    if os.name == "nt":
        exe_names.insert(0, f"{name}.exe")
    search_dirs = [
        Path(__file__).resolve().parent.parent / "bin",
        Path(sys.executable).parent,
    ]
    for directory in search_dirs:
        for candidate_name in exe_names:
            candidate = directory / candidate_name
            if candidate.exists():
                return candidate
    found = shutil.which(name)
    if found:
        return Path(found)
    raise FileNotFoundError(
        f"{name!r} not found. Run the setup script for this platform first "
        "(see README.md / SKILL.md)."
    )


def prepare_receptor(
    receptor_pdb: Path,
    out_pdbqt: Path,
    center: tuple[float, float, float] | None = None,
    size: tuple[float, float, float] | None = None,
) -> Path:
    """Meeko receptor preparation (adds hydrogens, assigns charges)."""
    exe = _find_exe("mk_prepare_receptor")
    out_pdbqt.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(exe), "--read_pdb", str(receptor_pdb), "-o", str(out_pdbqt.with_suffix("")),
        "-p", "-a", "--default_altloc", "A",
    ]
    if center and size:
        cmd += [
            "--box_center", *(str(c) for c in center),
            "--box_size", *(str(s) for s in size),
            "-v",
        ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return out_pdbqt


def dock_one(
    receptor_pdbqt: Path,
    ligand_pdbqt: Path,
    config: Path,
    out_pdbqt: Path,
    exhaustiveness: int = 32,
    seed: int = 42,
    n_poses: int = 9,
    energy_range: float = 4.0,
    cpu: int | None = None,
) -> Path:
    """Run one Vina docking job. CPU-only; deterministic with a fixed seed."""
    exe = _find_exe("vina")
    out_pdbqt.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(exe),
        "--receptor", str(receptor_pdbqt),
        "--ligand", str(ligand_pdbqt),
        "--config", str(config),
        "--exhaustiveness", str(exhaustiveness),
        "--seed", str(seed),
        "--num_modes", str(n_poses),
        "--energy_range", str(energy_range),
        "--out", str(out_pdbqt),
    ]
    if cpu:
        cmd += ["--cpu", str(cpu)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return out_pdbqt


def parse_vina_output(out_pdbqt: Path, ligand_name: str) -> list[Pose]:
    """Parse REMARK VINA RESULT lines from a Vina output file."""
    if not out_pdbqt.exists():
        return []
    poses: list[Pose] = []
    rank = 0
    for line in out_pdbqt.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"REMARK VINA RESULT:\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)", line)
        if m:
            rank += 1
            poses.append(
                Pose(
                    ligand=ligand_name,
                    rank=rank,
                    affinity=float(m.group(1)),
                    rmsd_lb=float(m.group(2)),
                    rmsd_ub=float(m.group(3)),
                )
            )
    return poses


def check_box_edge(out_pdbqt: Path, config: Path, tolerance: float = 1.0) -> bool:
    """Flag poses whose atoms sit within ``tolerance`` Å of any box wall.

    A pose clipped by the box has an invalid score — it must be re-docked
    with a larger box. This mirrors the atEdge check in the K-Dense skill.
    """
    cfg: dict[str, float] = {}
    for line in config.read_text().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            cfg[k.strip()] = float(v)
    needed = ("center_x", "center_y", "center_z", "size_x", "size_y", "size_z")
    if not all(k in cfg for k in needed):
        return False
    lows = [cfg[f"center_{a}"] - cfg[f"size_{a}"] / 2 for a in "xyz"]
    highs = [cfg[f"center_{a}"] + cfg[f"size_{a}"] / 2 for a in "xyz"]
    for line in out_pdbqt.read_text().splitlines():
        if not line.startswith(("ATOM", "HETATM")):
            continue
        try:
            coord = [float(line[30 + i * 8 : 38 + i * 8]) for i in range(3)]
        except ValueError:
            continue
        if any(c <= lo + tolerance or c >= hi - tolerance for c, lo, hi in zip(coord, lows, highs)):
            return True
    return False
