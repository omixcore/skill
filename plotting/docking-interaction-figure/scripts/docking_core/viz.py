"""Step 5: headless PyMOL rendering of the docked complex with contact annotations."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PYMOL_HEADER = """\
# /// script
# requires-python = ">=3.10, <3.13"
# dependencies = ["pymol-open-source-whl"]
# ///
import os
os.environ["PYOPENGL_PLATFORM"] = "osmesa"
import pymol
pymol.pymol_argv = ["pymol", "-cq"]
pymol.finish_launching()
from pymol import cmd, util
"""

RENDER_BODY = """\
cmd.load(r"{complex}", "cmplx")
cmd.remove("solvent")

cmd.select("ligand", "cmplx and resn {ligand_resname}")
cmd.select("prot", "cmplx and polymer")
cmd.show("cartoon", "prot")
cmd.color("gray80", "prot")
cmd.set("cartoon_transparency", 0.65, "prot")

# Only a tight pocket shell is shown as sticks; the rest stays a quiet cartoon.
# Keep pocket carbons a light grey so the magenta ligand stays the visual focus.
# Element colours are set explicitly (not via util.cbag) because cbag's carbon
# handling differs across PyMOL builds and can repaint the ligand carbon green.
cmd.select("pocket", "byres (prot within 4.0 of ligand)")
cmd.show("sticks", "pocket")
cmd.color("gray80", "pocket and elem C")
cmd.color("blue", "pocket and elem N")
cmd.color("red", "pocket and elem O")
cmd.color("yellow", "pocket and elem S")

# Ligand stands out: thick sticks, magenta everywhere, then heteroatoms.
# Paint the whole ligand first so no atom keeps PyMOL's default ligand-green;
# ``elem`` is the portable PyMOL selector (``element`` is not recognised in
# some open-source builds).
cmd.show("sticks", "ligand")
cmd.set("stick_radius", 0.3, "ligand")
cmd.color("magenta", "ligand")
cmd.color("blue", "ligand and elem N")
cmd.color("red", "ligand and elem O")
cmd.color("yellow", "ligand and elem S")
cmd.color("white", "ligand and elem H")

cmd.distance("polar", "ligand", "pocket", cutoff=3.5, mode=2)
cmd.set("dash_color", "yellow")
cmd.set("dash_gap", 0.35)
cmd.set("dash_radius", 0.09)
cmd.show("labels", "polar")
cmd.set("label_size", 11)

cmd.hide("cartoon", "ligand")
cmd.orient("ligand")
cmd.zoom("ligand", buffer=5.0)
cmd.set("ray_opaque_background", 1)
cmd.bg_color("white")
cmd.png(r"{png}", width=1400, height=1000, dpi=150)
cmd.save(r"{session}")
cmd.quit()
"""


def render_complex(
    receptor_pdb: Path,
    complex_pdb: Path,
    outdir: Path,
    ligand_name: str,
    ligand_resname: str = "LIG",
    use_uv: bool = False,
) -> tuple[Path, Path]:
    """Render a ligand-centred interaction figure and a .pse session."""
    outdir = outdir.resolve()
    receptor_pdb = receptor_pdb.resolve()
    complex_pdb = complex_pdb.resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    png = outdir / f"{ligand_name}_interactions.png"
    session = outdir / f"{ligand_name}.pse"
    script = outdir / f"render_{ligand_name}.py"
    body = RENDER_BODY.format(
        receptor=str(receptor_pdb).replace("\\", "/"),
        complex=str(complex_pdb).replace("\\", "/"),
        ligand_resname=ligand_resname,
        png=str(png).replace("\\", "/"),
        session=str(session).replace("\\", "/"),
    )
    script.write_text(PYMOL_HEADER + "\n" + body, encoding="utf-8")

    if use_uv:
        cmd = ["uv", "run", str(script)]
    else:
        cmd = [sys.executable, str(script)]
    project_root = Path(__file__).resolve().parent.parent
    subprocess.run(cmd, check=True, cwd=str(project_root), capture_output=True, text=True)
    return png, session
