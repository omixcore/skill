"""Step 2: turn SMILES into docking-ready 3D PDBQT ligands via RDKit + Meeko."""

from __future__ import annotations

import csv
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

BUILTIN_POLLUTANTS = {
    "bisphenol_A": "CC(C)(c1ccc(O)cc1)c1ccc(O)cc1",
    "bisphenol_S": "O=S(=O)(c1ccc(O)cc1)c1ccc(O)cc1",
    "4_nonylphenol": "CCCCCCCCC(c1ccc(O)cc1)",
    "estradiol": "C[C@]12CC[C@@H]3c4ccc(O)cc4CC[C@H]3[C@@H]1CC[C@@H]2O",  # positive control
    "genistein": "O=c1c(O)c(-c2ccc(O)cc2)oc2cc(O)cc(O)c12",
}


@dataclass
class Ligand:
    name: str
    smiles: str


def load_ligands(csv_path: Path | None) -> list[Ligand]:
    """Read name,smiles rows; fall back to a small built-in EDC panel."""
    if csv_path is None:
        return [Ligand(name, smi) for name, smi in BUILTIN_POLLUTANTS.items()]
    with csv_path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fields = {f.lower(): f for f in (reader.fieldnames or [])}
        name_key = fields.get("name", "name")
        smi_key = fields.get("smiles", "smiles")
        ligands = []
        for row in reader:
            name = (row.get(name_key) or "").strip()
            smi = (row.get(smi_key) or "").strip()
            if name and smi:
                ligands.append(Ligand(name, smi))
    if not ligands:
        raise ValueError(f"No ligands parsed from {csv_path}")
    return ligands


def write_sdf(ligand: Ligand, dest: Path, max_attempts: int = 10) -> Path:
    """Embed a 3D conformer and write SDF. Uses ETKDGv3, no external tools."""
    from rdkit import Chem
    from rdkit.Chem import AllChem

    mol = Chem.MolFromSmiles(ligand.smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES for {ligand.name}: {ligand.smiles}")
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = 0xF00D
    params.useRandomCoords = True
    cid = AllChem.EmbedMolecule(mol, params)
    if cid < 0:
        for attempt in range(max_attempts):
            params.randomSeed = 1000 + attempt
            cid = AllChem.EmbedMolecule(mol, params)
            if cid >= 0:
                break
    if cid < 0:
        raise RuntimeError(f"Could not embed 3D conformer for {ligand.name}")
    AllChem.MMFFOptimizeMolecule(mol, maxIters=500)
    mol.SetProp("_Name", ligand.name)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Chem.SDWriter(str(dest)) as writer:
        writer.write(mol)
    return dest


def sdf_to_pdbqt(sdf: Path, pdbqt: Path) -> Path:
    """Call Meeko's mk_prepare_ligand.py. pH/tautomer decisions are the user's."""
    from .docking import _find_exe

    exe = _find_exe("mk_prepare_ligand")
    pdbqt.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(exe), "-i", str(sdf), "-o", str(pdbqt)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return pdbqt
