"""Target-agnostic configuration loader.

A target config is a small YAML (or JSON) file describing everything that is
specific to a protein target: which PDB entry to use, which chain to keep,
which co-crystal ligand defines the box, and how much water to retain.

Nothing in this module knows about any particular protein.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any


@dataclass
class TargetConfig:
    """All target-specific settings in one place."""

    # -- required / identity --------------------------------------------
    name: str = "target"
    pdb_id: str = "1A52"
    chain: str = "A"

    # -- pocket definition ----------------------------------------------
    # Either give ref_ligand (co-crystal ligand defines the box) or give
    # box_center + box_size explicitly. Explicit box wins when present.
    ref_ligand: str | None = "EST"
    box_center: tuple[float, float, float] | None = None
    box_size: tuple[float, float, float] | None = None
    box_padding: float = 5.0
    box_max: float = 30.0

    # -- receptor cleanup ------------------------------------------------
    water_cutoff: float = 4.0  # 0 disables water retention entirely

    # -- docking engine --------------------------------------------------
    exhaustiveness: int = 32
    seed: int = 42
    cpu: int | None = None
    n_poses: int = 9
    energy_range: float = 4.0

    # -- interpretation --------------------------------------------------
    notes: str = ""
    positive_control: str | None = None  # SMILES of a known binder for --validate
    reference_contacts: list[str] = field(default_factory=list)  # expected key residues

    @classmethod
    def from_file(cls, path: Path) -> "TargetConfig":
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Target config not found: {path}")
        raw = path.read_text(encoding="utf-8")
        if path.suffix.lower() == ".json":
            data: dict[str, Any] = json.loads(raw)
        else:
            try:
                import yaml
            except ImportError as exc:
                raise RuntimeError(
                    "YAML configs need PyYAML. Install it or use a .json config."
                ) from exc
            data = yaml.safe_load(raw) or {}
        if not isinstance(data, dict):
            raise ValueError(f"Config must be a mapping: {path}")
        known = {f.name for f in fields(cls)}
        unknown = sorted(set(data) - known)
        if unknown:
            raise ValueError(f"Unknown config keys in {path}: {', '.join(unknown)}")
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TargetConfig":
        values = dict(data)
        for key in ("box_center", "box_size"):
            if key in values and values[key] is not None:
                values[key] = tuple(float(v) for v in values[key])
        return cls(**values)

    def resolved_box(
        self, pdb_text: str
    ) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
        """Return explicit box if given, else derive it from the co-crystal ligand."""
        from . import receptor as rec

        if self.box_center and self.box_size:
            return self.box_center, self.box_size
        if not self.ref_ligand:
            raise ValueError(
                "No box: set box_center + box_size, or provide ref_ligand."
            )
        return rec.ligand_box(
            pdb_text,
            self.ref_ligand,
            self.box_padding,
            self.box_max,
            chain=self.chain,
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


EXAMPLE_CONFIG: dict[str, Any] = {
    "name": "my_target",
    "pdb_id": "1ABC",
    "chain": "A",
    "ref_ligand": "LIG",
    "water_cutoff": 4.0,
    "box_padding": 5.0,
    "box_max": 30.0,
    "exhaustiveness": 32,
    "seed": 42,
    "notes": "Describe why this structure/chain/conformer was chosen.",
    "positive_control": "SMILES of a known binder for --validate",
    "reference_contacts": ["ASP123", "GLU456"],
}


def write_example(dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        import yaml

        dest.write_text(
            yaml.safe_dump(EXAMPLE_CONFIG, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
    except ImportError:
        dest.write_text(json.dumps(EXAMPLE_CONFIG, indent=2), encoding="utf-8")
    return dest
