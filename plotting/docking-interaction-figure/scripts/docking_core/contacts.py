"""Cross-platform protein-ligand contact analysis using RDKit + geometry.

This replaces PLIP on platforms where it cannot be compiled (e.g. Windows
without Boost). It detects the same major interaction classes from a docked
pose: hydrogen bonds, hydrophobic contacts, pi-stacking, salt bridges and
water bridges.

Inputs
------
* ligand SDF with 3D conformer and full chemistry (from RDKit embedding)
* docked ligand PDBQT (Vina output, carries the pose coordinates)
* receptor PDB (cleaned, with retained crystallographic waters)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem

HB_DONOR = {"N", "O"}
HB_ACCEPTOR = {"N", "O"}
HYDROPHOBIC_ELEMENTS = {"C", "S"}
AROMATIC_RESIDUES = {"PHE", "TYR", "TRP", "HIS"}
POS_RESIDUES = {"ARG", "LYS", "HIS"}
NEG_RESIDUES = {"ASP", "GLU"}


@dataclass
class ContactReport:
    ligand: str
    hbonds: list[str] = field(default_factory=list)
    hydrophobic: list[str] = field(default_factory=list)
    pistacking: list[str] = field(default_factory=list)
    saltbridges: list[str] = field(default_factory=list)
    waterbridges: list[str] = field(default_factory=list)

    @property
    def total(self) -> int:
        return sum(len(v) for v in (
            self.hbonds, self.hydrophobic, self.pistacking,
            self.saltbridges, self.waterbridges,
        ))

    def as_row(self) -> dict:
        return {
            "ligand": self.ligand,
            "hbonds": "; ".join(self.hbonds),
            "hydrophobic": "; ".join(self.hydrophobic),
            "pistacking": "; ".join(self.pistacking),
            "saltbridges": "; ".join(self.saltbridges),
            "waterbridges": "; ".join(self.waterbridges),
            "total_contacts": self.total,
        }


@dataclass
class Atom:
    element: str
    coord: tuple[float, float, float]
    residue: str
    resseq: str
    chain: str
    name: str = ""

    @property
    def label(self) -> str:
        return f"{self.chain}:{self.residue}{self.resseq}"


def _dist(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return math.dist(a, b)


def merge_complex_pdb(
    receptor_pdb: Path,
    ligand_pdbqt: Path,
    dest: Path,
    ligand_resname: str = "LIG",
) -> Path:
    """Assemble a receptor + docked-ligand complex PDB for PyMOL rendering."""
    lines = []
    for ln in receptor_pdb.read_text(errors="replace").splitlines():
        if ln.startswith(("ATOM  ", "HETATM")) and ln[17:20].strip() not in ("HOH", "WAT"):
            lines.append(ln)
    serial = len(lines) + 1
    for ln in ligand_pdbqt.read_text(errors="replace").splitlines():
        if not ln.startswith(("ATOM  ", "HETATM")):
            continue
        if "ENDMDL" in ln:
            break
        name = ln[12:16].strip()
        element = (ln[76:78].strip().upper() or name[0].upper()).ljust(2)
        x, y, z = ln[30:38], ln[38:46], ln[46:54]
        occupancy = ln[54:60] or "  1.00"
        bfactor = ln[60:66] or "  0.00"
        lines.append(
            f"HETATM{serial:>5} {name:<4} {ligand_resname.ljust(3)[:3]} L{1:>4}    "
            f"{x:>8}{y:>8}{z:>8}{occupancy:>6}{bfactor:>6}          {element:>2}"
        )
        serial += 1
    lines += ["TER", "END"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return dest


def _read_pdb_atoms(path: Path, include_waters: bool = False) -> list[Atom]:
    atoms = []
    for line in path.read_text(errors="replace").splitlines():
        if not line.startswith(("ATOM  ", "HETATM")):
            continue
        resname = line[17:20].strip()
        if resname in ("HOH", "WAT") and not include_waters:
            continue
        element = line[76:78].strip().upper() or line[12:16].strip()[0].upper()
        atoms.append(Atom(
            element=element,
            coord=(float(line[30:38]), float(line[38:46]), float(line[46:54])),
            residue=resname,
            resseq=line[22:26].strip(),
            chain=line[21:22],
            name=line[12:16].strip(),
        ))
    return atoms


def _read_ligand_pose(path: Path) -> list[tuple[str, tuple[float, float, float], int]]:
    """Return (element, coordinate, pdbqt_serial) for heavy atoms in pose 1.

    Stops at ENDMDL so later poses do not pollute the analysis.
    """
    out: list[tuple[str, tuple[float, float, float], int]] = []
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("ENDMDL"):
            break
        if not line.startswith(("ATOM  ", "HETATM")):
            continue
        name = line[12:16].strip()
        element = line[76:78].strip().upper() or name[0].upper()
        if element in ("H", "D"):
            continue
        serial = int(line[6:11])
        out.append((element, (float(line[30:38]), float(line[38:46]), float(line[46:54])), serial))
    return out


def _smiles_index_map(path: Path) -> dict[int, int]:
    """Parse Meeko's ``REMARK SMILES IDX``: pdbqt_serial-1 -> smiles_atom_idx."""
    mapping: dict[int, int] = {}
    for line in path.read_text(errors="replace").splitlines():
        if not line.startswith("REMARK SMILES IDX"):
            continue
        parts = line.split()[3:]
        for i in range(0, len(parts) - 1, 2):
            mapping[int(parts[i]) - 1] = int(parts[i + 1]) - 1
    return mapping


def _ligand_chemistry(sdf: Path) -> dict:
    """Extract donor/acceptor/charged centers and aromatic ring centroids.

    All indices refer to HEAVY atoms only (hydrogen removed), so they line up
    one-to-one with the heavy-atom order in Meeko's PDBQT / Vina output.
    """
    mol_h = Chem.SDMolSupplier(str(sdf), removeHs=False)[0]
    if mol_h is None:
        raise ValueError(f"Cannot read ligand SDF: {sdf}")
    Chem.SanitizeMol(mol_h)
    # Remember which heavy atoms carry an explicit H before stripping them.
    donor_symbols = {
        a.GetIdx(): a.GetSymbol()
        for a in mol_h.GetAtoms()
        if a.GetSymbol() in HB_DONOR
        and any(n.GetSymbol() == "H" for n in a.GetNeighbors())
    }
    # RemoveHs keeps heavy-atom indices stable and maps them to 0..N-1.
    mol = Chem.RemoveHs(mol_h)
    Chem.SanitizeMol(mol)

    donor_idx = []
    for a in mol.GetAtoms():
        if a.GetSymbol() in HB_DONOR and a.GetTotalNumHs() > 0:
            donor_idx.append(a.GetIdx())
    acceptor_idx = [a.GetIdx() for a in mol.GetAtoms() if a.GetSymbol() in HB_ACCEPTOR]
    pos_idx = [a.GetIdx() for a in mol.GetAtoms() if a.GetFormalCharge() > 0]
    neg_idx = [a.GetIdx() for a in mol.GetAtoms() if a.GetFormalCharge() < 0]
    ring_info = mol.GetRingInfo()
    aromatic_rings = [
        list(r) for r in ring_info.AtomRings()
        if all(mol.GetAtomWithIdx(i).GetIsAromatic() for i in r)
    ]
    return {
        "donors": donor_idx, "acceptors": acceptor_idx,
        "positive": pos_idx, "negative": neg_idx,
        "aromatic_rings": aromatic_rings, "mol": mol,
        "donor_symbols": donor_symbols,
    }


def _ring_centroid(
    ring: list[int], coord_by_idx: dict[int, tuple[float, float, float]]
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """Return (centroid, plane normal) for an aromatic ring in the docked pose."""
    pts = [list(coord_by_idx[i]) for i in ring]
    n = len(pts)
    centroid = tuple(sum(p[k] for p in pts) / n for k in range(3))
    # Newell's method for polygon normal
    nx = ny = nz = 0.0
    for i in range(n):
        x1, y1, z1 = pts[i]
        x2, y2, z2 = pts[(i + 1) % n]
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)
    norm = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return centroid, (nx / norm, ny / norm, nz / norm)


def analyze(
    ligand_name: str,
    sdf: Path,
    docked_pdbqt: Path,
    receptor_pdb: Path,
    hb_cutoff: float = 3.5,
    hydrophobic_cutoff: float = 4.0,
    pi_cutoff: float = 5.5,
) -> ContactReport:
    report = ContactReport(ligand=ligand_name)
    chem = _ligand_chemistry(sdf)
    mol = chem["mol"]
    pose = _read_ligand_pose(docked_pdbqt)
    protein = _read_pdb_atoms(receptor_pdb)
    waters = [a for a in _read_pdb_atoms(receptor_pdb, include_waters=True)
              if a.residue in ("HOH", "WAT")]

    # The docked PDBQT heavy atoms follow the same order as RDKit's heavy atoms
    # after RemoveHs (Meeko preserves input order). Map by position.
    if len(pose) != mol.GetNumAtoms():
        raise ValueError(
            f"Heavy-atom count mismatch for {ligand_name}: "
            f"pose={len(pose)}, ligand={mol.GetNumAtoms()}"
        )
    coord_by_idx = {idx: coord for idx, (_elem, coord, _serial) in enumerate(pose)}

    def ligand_coord(chem_idx: int):
        return coord_by_idx[chem_idx]

    seen_hb: set[str] = set()
    seen_hydro: set[str] = set()
    seen_salt: set[str] = set()

    for atom in protein:
        if atom.element not in ("C", "N", "O", "S", "P"):
            continue
        for idx in chem["donors"] + chem["acceptors"]:
            d = _dist(ligand_coord(idx), atom.coord)
            if 2.4 <= d <= hb_cutoff and atom.element in HB_ACCEPTOR | HB_DONOR:
                key = f"{atom.label}:{idx}"
                if key not in seen_hb:
                    seen_hb.add(key)
                    report.hbonds.append(f"{atom.label} {atom.name} ({d:.2f} Å)")

        for elem, coord, _serial in pose:
            if elem not in HYDROPHOBIC_ELEMENTS or atom.element not in HYDROPHOBIC_ELEMENTS:
                continue
            d = _dist(coord, atom.coord)
            if d <= hydrophobic_cutoff:
                key = atom.label
                if key not in seen_hydro:
                    seen_hydro.add(key)
                    report.hydrophobic.append(f"{atom.label} ({d:.2f} Å)")

        if atom.residue in POS_RESIDUES:
            for idx in chem["negative"]:
                d = _dist(ligand_coord(idx), atom.coord)
                if d <= 4.5 and atom.name in ("NH1", "NH2", "NE", "NZ"):
                    key = atom.label
                    if key not in seen_salt:
                        seen_salt.add(key)
                        report.saltbridges.append(f"{atom.label} ({d:.2f} Å)")
        if atom.residue in NEG_RESIDUES:
            for idx in chem["positive"]:
                d = _dist(ligand_coord(idx), atom.coord)
                if d <= 4.5 and atom.name in ("OE1", "OE2", "OD1", "OD2"):
                    key = atom.label
                    if key not in seen_salt:
                        seen_salt.add(key)
                        report.saltbridges.append(f"{atom.label} ({d:.2f} Å)")

    # Pi-stacking: aromatic rings in ligand vs aromatic side chains in receptor
    for ring in chem["aromatic_rings"]:
        centroid, normal = _ring_centroid(ring, coord_by_idx)
        for res in {a.label for a in protein if a.residue in AROMATIC_RESIDUES}:
            ring_atoms = [a for a in protein if a.label == res and a.name in ("CG", "CD1", "CD2", "CE1", "CE2", "CZ", "ND1", "NE2")]
            if len(ring_atoms) < 3:
                continue
            rc = tuple(sum(a.coord[k] for a in ring_atoms) / len(ring_atoms) for k in range(3))
            d = _dist(centroid, rc)
            if 3.2 <= d <= pi_cutoff:
                report.pistacking.append(f"{res} ({d:.2f} Å)")

    # Water bridges: water within H-bond range of both ligand polar atom and protein
    for water in waters:
        near_lig = any(_dist(water.coord, ligand_coord(i)) <= hb_cutoff
                       for i in chem["donors"] + chem["acceptors"])
        near_prot = any(_dist(water.coord, a.coord) <= hb_cutoff
                        for a in protein if a.element in HB_DONOR | HB_ACCEPTOR)
        if near_lig and near_prot:
            report.waterbridges.append(water.label)

    # De-duplicate while preserving order
    for attr in ("hbonds", "hydrophobic", "pistacking", "saltbridges", "waterbridges"):
        setattr(report, attr, list(dict.fromkeys(getattr(report, attr))))
    return report
