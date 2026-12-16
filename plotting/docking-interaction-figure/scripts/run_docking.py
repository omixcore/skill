#!/usr/bin/env python3
"""Dock one or more small molecules into a receptor and render interaction figures.

Given a receptor (PDB ID + chain + co-crystal ligand) and one or more ligand
SMILES, this runs the full pipeline: receptor prep -> 3D ligand embedding ->
AutoDock Vina docking -> affinity/contact analysis -> annotated PNG figures.

Interpreter bootstrap
---------------------
If a ``.venv`` created by ``setup.py`` exists next to this skill, this script
re-executes itself with that interpreter so dependencies resolve correctly.

Examples
--------
    python scripts/run_docking.py \
        --pdb-id 1A52 --chain A --ref-ligand EST \
        --ligand "bisphenol_A:CC(C)(c1ccc(O)cc1)c1ccc(O)cc1" \
        --out results

    python scripts/run_docking.py --config targets/er_alpha.yaml \
        --ligands-csv assets/ligands.example.csv --out results

    python scripts/run_docking.py --config targets/er_alpha.yaml --validate
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))


def _bootstrap_interpreter() -> None:
    """Re-exec inside the skill venv if present and not already there."""
    scripts = "Scripts" if os.name == "nt" else "bin"
    exe = "python.exe" if os.name == "nt" else "python"
    venv_py = SKILL_ROOT / ".venv" / scripts / exe
    env_marker = os.environ.get("DOCKING_SKILL_PY")
    if venv_py.exists() and env_marker != str(venv_py.resolve()):
        env = dict(os.environ)
        env["DOCKING_SKILL_PY"] = str(venv_py.resolve())
        os.execve(str(venv_py), [str(venv_py), str(Path(__file__).resolve()), *sys.argv[1:]], env)


_bootstrap_interpreter()

from docking_core import config as cfgmod  # noqa: E402
from docking_core import receptor as rec  # noqa: E402
from docking_core import ligands as lig  # noqa: E402
from docking_core import docking as dock  # noqa: E402
from docking_core import contacts as contacts  # noqa: E402
from docking_core import viz  # noqa: E402


def parse_ligand_specs(specs: list[str]) -> list[lig.Ligand]:
    out = []
    for spec in specs:
        if ":" not in spec:
            raise ValueError(f"Bad ligand spec {spec!r}; expected name:SMILES")
        name, smi = spec.split(":", 1)
        out.append(lig.Ligand(name.strip(), smi.strip()))
    return out


def check_dependencies(with_render: bool = False) -> list[str]:
    missing: list[str] = []
    import importlib.util

    for mod in ("rdkit", "meeko"):
        if importlib.util.find_spec(mod) is None:
            missing.append(mod)
    for exe in ("mk_prepare_ligand", "mk_prepare_receptor", "vina"):
        try:
            dock._find_exe(exe)
        except FileNotFoundError:
            missing.append(exe)
    if with_render and importlib.util.find_spec("pymol") is None:
        missing.append("pymol")
    return missing


def write_summary(outpath: Path, rows: list[dict]) -> None:
    import csv

    outpath.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with outpath.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def apply_overrides(cfg: cfgmod.TargetConfig, args) -> cfgmod.TargetConfig:
    """Command-line values take precedence over the config file."""
    overrides = {
        "pdb_id": args.pdb_id,
        "chain": args.chain,
        "ref_ligand": args.ref_ligand,
        "water_cutoff": args.water_cutoff,
        "box_padding": args.box_padding,
        "box_max": args.box_max,
        "box_center": args.box_center,
        "box_size": args.box_size,
        "exhaustiveness": args.exhaustiveness,
        "seed": args.seed,
        "cpu": args.cpu,
    }
    for key, value in overrides.items():
        if value is not None:
            setattr(cfg, key, value)
    return cfg


def validate_setup(cfg, pdb_path, clean, receptor_pdbqt, config, outdir) -> int:
    """Redock the co-crystal ligand; PASS if RMSD < 2 A and pose is not clipped."""
    vdir = outdir / "validation"
    vdir.mkdir(parents=True, exist_ok=True)
    print("[validate] redocking co-crystal ligand ...")
    if not cfg.ref_ligand:
        print("  SKIP: no ref_ligand set; cannot redock a co-crystal ligand.")
        return 0

    ref_sdf = rec.extract_reference_ligand(pdb_path, cfg.ref_ligand, cfg.chain, vdir / "reference.sdf")
    ref_pdbqt = lig.sdf_to_pdbqt(ref_sdf, vdir / "reference.pdbqt")
    out_pdbqt = vdir / "redock_out.pdbqt"
    dock.dock_one(
        receptor_pdbqt, ref_pdbqt, config, out_pdbqt,
        exhaustiveness=cfg.exhaustiveness, seed=cfg.seed,
        n_poses=cfg.n_poses, energy_range=cfg.energy_range, cpu=cfg.cpu,
    )
    poses = dock.parse_vina_output(out_pdbqt, cfg.ref_ligand)
    if not poses:
        print("  FAIL: no poses produced")
        return 1

    rmsd = rec.pose_rmsd_to_reference(ref_pdbqt, out_pdbqt)
    edge = dock.check_box_edge(out_pdbqt, config)
    ok = rmsd is not None and rmsd < 2.0 and not edge
    print(f"  redock affinity = {poses[0].affinity:.2f} kcal/mol")
    print(f"  heavy-atom RMSD = {rmsd:.2f} A" if rmsd is not None else "  RMSD unavailable")
    print(f"  at box edge     = {edge}")
    print(f"  VERDICT         = {'PASS (setup credible)' if ok else 'FAIL (review box / receptor / water)'}")

    write_summary(vdir / "validation.csv", [{
        "ref_ligand": cfg.ref_ligand,
        "affinity_kcal_mol": round(poses[0].affinity, 2),
        "rmsd_angstrom": round(rmsd, 3) if rmsd is not None else "",
        "at_box_edge": edge,
        "verdict": "PASS" if ok else "FAIL",
    }])
    return 0 if ok else 2


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser(
        description="Dock small molecules into a receptor and render interaction figures.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--config", type=Path, help="Target YAML/JSON config (optional)")
    ap.add_argument("--write-example-config", type=Path, metavar="PATH",
                    help="Write a commented example config and exit")
    ap.add_argument("--pdb-id", help="RCSB PDB ID, e.g. 1A52")
    ap.add_argument("--chain", help="Receptor chain to keep, e.g. A")
    ap.add_argument("--ref-ligand", help="Co-crystal ligand resname defining the box, e.g. EST")
    ap.add_argument("--water-cutoff", type=float)
    ap.add_argument("--box-padding", type=float)
    ap.add_argument("--box-max", type=float)
    ap.add_argument("--box-center", nargs=3, type=float, metavar=("X", "Y", "Z"))
    ap.add_argument("--box-size", nargs=3, type=float, metavar=("X", "Y", "Z"))
    ap.add_argument("--ligands-csv", type=Path, help="CSV with name,smiles columns")
    ap.add_argument("--ligand", action="append", default=[], metavar="NAME:SMILES")
    ap.add_argument("--out", type=Path, default=Path("docking_results"),
                    help="Output directory (default: ./docking_results)")
    ap.add_argument("--exhaustiveness", type=int)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--cpu", type=int)
    ap.add_argument("--validate", action="store_true",
                    help="Redock co-crystal ligand and report setup quality")
    ap.add_argument("--skip-contacts", action="store_true")
    ap.add_argument("--no-render", action="store_true",
                    help="Skip PNG figure rendering (figures are on by default)")
    ap.add_argument("--no-deps-check", action="store_true")
    args = ap.parse_args()

    if args.write_example_config:
        cfgmod.write_example(args.write_example_config)
        print(f"Wrote example config to {args.write_example_config}")
        return 0

    cfg = cfgmod.TargetConfig.from_file(args.config) if args.config else cfgmod.TargetConfig()
    cfg = apply_overrides(cfg, args)

    render = not args.no_render
    if not args.no_deps_check:
        missing = check_dependencies(with_render=render)
        if missing:
            print("Missing dependencies:", ", ".join(sorted(set(missing))))
            print("Fix: run 'python scripts/setup.py' first.")
            return 2

    outdir = args.out
    dirs = {k: outdir / k for k in ("receptor", "ligands", "docking", "interactions", "figures")}
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)

    # --- receptor -------------------------------------------------------
    pdb_path = dirs["receptor"] / f"{cfg.pdb_id}.pdb"
    if not pdb_path.exists():
        print(f"[1/5] Downloading {cfg.pdb_id} from RCSB ...")
        rec.download_pdb(cfg.pdb_id, pdb_path)
    else:
        print(f"[1/5] Reusing cached {pdb_path.name}")
    text = pdb_path.read_text(errors="replace")
    center, size = cfg.resolved_box(text)
    print(f"      box center={tuple(round(c, 2) for c in center)} size={tuple(round(s, 2) for s in size)}")
    clean = rec.clean_receptor_pdb(
        pdb_path, dirs["receptor"] / "receptor.pdb", cfg.chain,
        cfg.ref_ligand if cfg.water_cutoff > 0 else None,
        cfg.water_cutoff, ligand_chain=cfg.chain,
    )
    config = rec.write_vina_config(dirs["receptor"] / "box.txt", center, size)
    receptor_pdbqt = dock.prepare_receptor(
        clean, dirs["receptor"] / "receptor.pdbqt", center=center, size=size
    )

    if args.validate:
        return validate_setup(cfg, pdb_path, clean, receptor_pdbqt, config, outdir)

    # --- ligands --------------------------------------------------------
    if args.ligand:
        ligands = parse_ligand_specs(args.ligand)
    elif args.ligands_csv:
        ligands = lig.load_ligands(args.ligands_csv)
    else:
        print("No ligands given. Use --ligand NAME:SMILES or --ligands-csv FILE.csv")
        return 2
    print(f"[2/5] Prepared {len(ligands)} ligand(s)")

    affinity_rows: list[dict] = []
    interaction_rows: list[dict] = []

    for idx, ligand in enumerate(ligands, 1):
        tag = f"{idx:02d}_{ligand.name}"
        print(f"[3/5] {ligand.name}: embed + prepare")
        sdf = lig.write_sdf(ligand, dirs["ligands"] / f"{tag}.sdf")
        ligand_pdbqt = lig.sdf_to_pdbqt(sdf, dirs["ligands"] / f"{tag}.pdbqt")

        out_pdbqt = dirs["docking"] / f"{tag}_out.pdbqt"
        print(f"      docking (exhaustiveness={cfg.exhaustiveness}, seed={cfg.seed})")
        dock.dock_one(
            receptor_pdbqt, ligand_pdbqt, config, out_pdbqt,
            exhaustiveness=cfg.exhaustiveness, seed=cfg.seed, cpu=cfg.cpu,
            n_poses=cfg.n_poses, energy_range=cfg.energy_range,
        )
        poses = dock.parse_vina_output(out_pdbqt, ligand.name)
        edge = dock.check_box_edge(out_pdbqt, config)
        if not poses:
            print("      WARNING: no poses parsed")
            continue
        best = poses[0]
        from rdkit import Chem
        mol = Chem.MolFromSmiles(ligand.smiles)
        heavy_atoms = mol.GetNumHeavyAtoms() if mol else 0
        affinity_rows.append({
            "target": cfg.name,
            "ligand": ligand.name,
            "affinity_kcal_mol": round(best.affinity, 2),
            "ligand_efficiency": round(best.affinity / heavy_atoms, 3) if heavy_atoms else "",
            "heavy_atoms": heavy_atoms,
            "rmsd_lb": best.rmsd_lb,
            "rmsd_ub": best.rmsd_ub,
            "n_poses": len(poses),
            "at_box_edge": edge,
            "smiles": ligand.smiles,
        })
        print(f"      best affinity {best.affinity:.2f} kcal/mol; atEdge={edge}")

        if not args.skip_contacts:
            print(f"[4/5] {ligand.name}: contact analysis")
            report = contacts.analyze(ligand.name, sdf, out_pdbqt, clean)
            interaction_rows.append({"target": cfg.name, **report.as_row()})

        if render:
            print(f"[5/5] {ligand.name}: PyMOL render")
            complex_pdb = dirs["interactions"] / f"{tag}_complex.pdb"
            if not complex_pdb.exists():
                complex_pdb = contacts.merge_complex_pdb(clean, out_pdbqt, complex_pdb)
            viz.render_complex(clean, complex_pdb, dirs["figures"], ligand.name)

    write_summary(dirs["docking"] / "summary.csv", affinity_rows)
    if interaction_rows:
        write_summary(dirs["interactions"] / "interactions.csv", interaction_rows)
    print(f"\nDone. Results in {outdir.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
