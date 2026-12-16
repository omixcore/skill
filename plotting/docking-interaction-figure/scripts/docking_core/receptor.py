"""Step 1: download a structure from RCSB and build a clean receptor PDBQT.

Design notes
------------
* Crystallographic waters within a configurable radius of the co-crystal
  ligand are retained by default. Many binding sites rely on water-mediated
  hydrogen bonds that a dry receptor cannot reproduce. Set water_cutoff=0
  to disable this entirely.
* The box is derived from the co-crystal ligand by default, which is far
  more reliable than blind docking. An explicit box can be supplied instead.
* Alternate locations other than A are dropped and remaining altlocs are
  normalised to blank, so Meeko's template matching sees one conformer.
"""

from __future__ import annotations

import re
import urllib.request
from pathlib import Path

RCSB_PDB_URL = "https://files.rcsb.org/download/{pdb_id}.pdb"


def download_pdb(pdb_id: str, dest: Path) -> Path:
    """Download a PDB entry from RCSB. No API key needed."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    url = RCSB_PDB_URL.format(pdb_id=pdb_id.strip().upper())
    with urllib.request.urlopen(url, timeout=60) as response:
        payload = response.read()
    dest.write_bytes(payload)
    return dest


def _atom_lines(pdb_text: str) -> list[str]:
    return [ln for ln in pdb_text.splitlines() if ln.startswith(("ATOM  ", "HETATM"))]


def _coord(line: str) -> tuple[float, float, float]:
    return float(line[30:38]), float(line[38:46]), float(line[46:54])


def find_het_ligands(pdb_text: str, exclude: set[str] | None = None) -> dict[str, list[str]]:
    """Group HETATM records by residue name, excluding waters/ions/buffers."""
    exclude = exclude or set()
    skip = {"HOH", "WAT", "NA", "K", "CL", "MG", "CA", "ZN", "SO4", "PO4", "GOL", "EDO", "ACT", "DMS"}
    skip |= exclude
    groups: dict[str, list[str]] = {}
    for ln in pdb_text.splitlines():
        if not ln.startswith("HETATM"):
            continue
        resname = ln[17:20].strip()
        if resname in skip:
            continue
        groups.setdefault(resname, []).append(ln)
    return groups


def ligand_box(
    pdb_text: str,
    resname: str,
    padding: float = 5.0,
    max_size: float = 30.0,
    chain: str | None = None,
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """Return (center, size) from the heavy atoms of a co-crystal ligand.

    ``chain`` should be set when the asymmetric unit contains the same
    ligand in multiple chains, otherwise the box spans both sites.
    """
    groups = find_het_ligands(pdb_text)
    if resname not in groups:
        raise KeyError(
            f"Ligand {resname!r} not found. Available HET groups: "
            + ", ".join(sorted(groups))
        )
    selected = groups[resname]
    if chain:
        by_chain = [ln for ln in selected if ln[21:22] == chain]
        if by_chain:
            selected = by_chain
    coords = [_coord(ln) for ln in selected if ln[76:78].strip() not in ("H", "D")]
    if not coords:
        raise ValueError(f"No heavy atoms for ligand {resname}")
    lows = [min(c[i] for c in coords) for i in range(3)]
    highs = [max(c[i] for c in coords) for i in range(3)]
    center = tuple((lo + hi) / 2 for lo, hi in zip(lows, highs))
    size = tuple(min((hi - lo) + 2 * padding, max_size) for lo, hi in zip(lows, highs))
    return center, size  # type: ignore[return-value]


def clean_receptor_pdb(
    src: Path,
    dest: Path,
    chain: str,
    keep_waters_near: str | None,
    water_cutoff: float,
    ligand_chain: str | None = None,
) -> Path:
    """Strip het groups, optionally retain binding-site waters, keep one chain.

    Hydrogens are added later by Meeko's mk_prepare_receptor.py (``-H``), so
    we deliberately do not try to place them here.
    """
    text = src.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    het_lines = [ln for ln in lines if ln.startswith("HETATM")]
    retained_waters: list[str] = []
    if keep_waters_near:
        groups = find_het_ligands(text)
        if keep_waters_near not in groups:
            raise KeyError(f"Cannot find reference ligand {keep_waters_near!r} to place waters")
        refs = groups[keep_waters_near]
        if ligand_chain:
            by_chain = [ln for ln in refs if ln[21:22] == ligand_chain]
            if by_chain:
                refs = by_chain
        ref_coords = [_coord(ln) for ln in refs]
        for ln in het_lines:
            if ln[17:20].strip() not in ("HOH", "WAT"):
                continue
            w = _coord(ln)
            if any(
                sum((w[i] - r[i]) ** 2 for i in range(3)) ** 0.5 <= water_cutoff
                for r in ref_coords
            ):
                retained_waters.append(ln)

    kept: list[str] = []
    for ln in lines:
        if ln.startswith("ATOM  ") and ln[21:22] == chain:
            # Drop alternate conformations other than A / blank; Meeko's
            # template matching rejects residues with unresolved altlocs.
            altloc = ln[16:17].strip()
            if altloc and altloc != "A":
                continue
            # Normalise altloc to blank so Meeko sees one conformer only.
            kept.append(ln[:16] + " " + ln[17:])
        elif ln in retained_waters:
            kept.append(ln)
        elif ln.startswith(("TER", "END")):
            kept.append(ln)

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(kept) + "\n", encoding="utf-8")
    return dest


def write_vina_config(
    dest: Path,
    center: tuple[float, float, float],
    size: tuple[float, float, float],
) -> Path:
    """Write a Vina-style config file that also serves as the box audit trail."""
    lines = [
        f"center_x = {center[0]:.3f}",
        f"center_y = {center[1]:.3f}",
        f"center_z = {center[2]:.3f}",
        f"size_x = {size[0]:.3f}",
        f"size_y = {size[1]:.3f}",
        f"size_z = {size[2]:.3f}",
    ]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return dest


def extract_reference_ligand(
    pdb_path: Path,
    resname: str,
    chain: str,
    dest: Path,
) -> Path:
    """Write the co-crystal ligand as an SDF for redocking validation.

    Bonds are inferred from interatomic distances (PDB HETATM records do not
    reliably carry bond orders), then sanitised by RDKit. The 3D coordinates
    are preserved so they can serve as the redock RMSD reference.
    """
    from rdkit import Chem
    from rdkit.Chem import rdDetermineBonds
    from rdkit.Geometry import Point3D

    text = pdb_path.read_text(encoding="utf-8", errors="replace")
    atoms: list[tuple[str, tuple[float, float, float]]] = []
    for ln in text.splitlines():
        if not ln.startswith("HETATM"):
            continue
        if ln[17:20].strip() != resname:
            continue
        if chain and ln[21:22] != chain:
            continue
        elem = (ln[76:78].strip() or ln[12:16].strip()).upper()
        elem = "".join(c for c in elem if c.isalpha())[:2]
        if elem in ("H", "D") or not elem:
            continue
        atoms.append((elem.capitalize(), _coord(ln)))

    if len(atoms) < 2:
        raise ValueError(
            f"Reference ligand {resname!r} in chain {chain!r} has too few atoms "
            "to extract; check --ref-ligand and --chain."
        )

    mol = Chem.RWMol()
    for elem, _ in atoms:
        mol.AddAtom(Chem.Atom(elem))
    conf = Chem.Conformer(len(atoms))
    conf.Set3D(True)
    for i, (_, coord) in enumerate(atoms):
        conf.SetAtomPosition(i, Point3D(*coord))
    mol.AddConformer(conf, assignId=True)
    for i in range(len(atoms)):
        for j in range(i + 1, len(atoms)):
            d = _dist(atoms[i][1], atoms[j][1])
            if 1.1 < d < 1.95:
                mol.AddBond(i, j, Chem.BondType.SINGLE)

    out = mol.GetMol()
    try:
        Chem.SanitizeMol(out)
    except Exception:
        # Distance-inferred bond orders can be imperfect; perceive from 3D.
        try:
            rdDetermineBonds.DetermineBondOrders(out, charge=0)
        except Exception:
            pass
    # Meeko requires explicit hydrogens; generate them onto the 3D conformer.
    out = Chem.AddHs(out, addCoords=True)
    out.SetProp("_Name", f"{resname}_reference")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Chem.SDWriter(str(dest)) as writer:
        writer.write(out)
    return dest


def _dist(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return sum((a[i] - b[i]) ** 2 for i in range(3)) ** 0.5


def pose_rmsd_to_reference(reference_pdbqt: Path, docked_pdbqt: Path) -> float | None:
    """Heavy-atom RMSD of the top docked pose vs the crystallographic pose.

    Both PDBQT files are generated by Meeko from the *same* SDF, so their
    atom ordering is identical and atom i corresponds to atom i. The first
    model of the docked file is used; the reference file holds one model.
    Returns None when atom counts differ or parsing fails.
    """

    def heavy_coords(path: Path, first_model_only: bool) -> list[tuple[float, float, float]]:
        coords: list[tuple[float, float, float]] = []
        for line in path.read_text(errors="replace").splitlines():
            if line.startswith("ENDMDL"):
                if first_model_only:
                    break
                continue
            if not line.startswith(("ATOM  ", "HETATM")):
                continue
            elem = (line[76:78].strip() or line[12:16].strip()).upper()
            if elem in ("H", "D"):
                continue
            coords.append(_coord(line))
        return coords

    ref_xyz = heavy_coords(reference_pdbqt, first_model_only=False)
    pose_xyz = heavy_coords(docked_pdbqt, first_model_only=True)
    if not ref_xyz or len(pose_xyz) != len(ref_xyz):
        return None
    sq = sum(
        sum((pose_xyz[i][k] - ref_xyz[i][k]) ** 2 for k in range(3))
        for i in range(len(ref_xyz))
    )
    return (sq / len(ref_xyz)) ** 0.5
