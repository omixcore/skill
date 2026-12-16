# docking-interaction-figure

> One command from SMILES to docking poses and an annotated interaction figure.

An [Agent Skill](https://agentskills.io/) that docks one or a set of small molecules into a protein receptor and renders publication-style ligand–receptor interaction figures. Give it a receptor (PDB ID + chain + co-crystal ligand) and one or more ligand SMILES; it handles receptor prep, 3D ligand embedding, AutoDock Vina docking, contact analysis, and headless PyMOL rendering.

Built for people who want to ask "can this molecule fit this pocket, and what does it touch?" — environmental toxicologists, pharmacologists, and computational chemists.

## What it does

- Downloads a holo structure from RCSB and prepares a clean receptor (one chain, sensible waters, normalized altlocs).
- Embeds each SMILES into 3D and converts to docking-ready PDBQT via Meeko.
- Runs AutoDock Vina (CPU-only, fixed seed, reproducible) and parses affinities + quality flags.
- Detects hydrogen bonds, hydrophobic contacts, π-stacking, salt bridges, and water bridges with a portable RDKit-based analyzer — no PLIP/Boost compilation required.
- Renders an annotated PNG (polar contacts + distances, ligand-centred) and saves an editable `.pse` PyMOL session.

## Install as a skill

```bash
npx skills add Dr-Yuxing/docking-interaction-figure
```

Or clone into your skills directory:

```bash
git clone https://github.com/Dr-Yuxing/docking-interaction-figure.git \
  ~/.workbuddy/skills/docking-interaction-figure
```

Then ask your agent: *"Dock bisphenol A into ERα (1A52, chain A, ligand EST) and show me the interactions."*

## Run directly

One-time environment setup (internet required, ~2–3 min):

```bash
python scripts/setup.py
```

This creates an isolated `.venv/` with pinned Python dependencies and downloads the correct AutoDock Vina 1.2.7 binary for your OS (Windows / Linux / macOS, x86_64 or ARM).

Dock a single molecule:

```bash
python scripts/run_docking.py \
  --pdb-id 1A52 --chain A --ref-ligand EST \
  --ligand "bisphenol_A:CC(C)(c1ccc(O)cc1)c1ccc(O)cc1" \
  --out results
```

Dock a set of molecules from CSV:

```bash
python scripts/run_docking.py --config targets/er_alpha.yaml \
  --ligands-csv assets/ligands.example.csv --out results
```

Validate a new target before trusting it (redock the co-crystal ligand):

```bash
python scripts/run_docking.py --config targets/er_alpha.yaml --validate
```

## Outputs

```
results/
├── receptor/       downloaded PDB, cleaned receptor, box.txt, receptor.pdbqt
├── ligands/        per-ligand SDF + PDBQT
├── docking/        Vina outputs + summary.csv (affinity, LE, RMSD, atEdge)
├── interactions/   interactions.csv + complex PDBs
├── figures/        <name>_interactions.png + editable .pse sessions
└── validation/     redock result (only with --validate)
```

`summary.csv` columns: target, ligand, affinity_kcal_mol, ligand_efficiency, heavy_atoms, rmsd_lb, rmsd_ub, n_poses, at_box_edge, smiles.

## Requirements

- Python 3.10–3.12 (3.12 recommended; the PyMOL wheel requires <3.13).
- Internet access on first run (RCSB download + pip + Vina binary).
- No GPU, no API keys, no commercial software.

`setup.py` installs `meeko>=0.7,<0.8` with `gemmi` and `scipy`, and uses Meeko's `--read_pdb` receptor path to avoid a ProDy source build; Vina is installed as a prebuilt binary to avoid a Boost compile. This is what makes the skill work on a clean Windows machine with Python 3.12.

## Important caveats

- **Pick the right conformation.** Agonist vs antagonist (nuclear receptors), active vs inactive (kinases) — the wrong holo structure answers the wrong question.
- **Keep key waters.** A dry receptor loses water-mediated hydrogen bonds that Vina cannot recreate.
- **Scores are hypotheses, not measurements.** Vina error is ~2–3 kcal/mol; do not rank weak binders on small differences or compare scores across targets.
- **Docking is not an activity assay.** It cannot establish agonist/antagonist behaviour. Confirm experimentally.

See `references/workflow.md` for the methodological decisions and `references/interpretation.md` for how to read and report results.

## Repository structure

```
SKILL.md                     skill instructions (when/how to use)
scripts/
  run_docking.py             CLI entry point (all five steps)
  setup.py                   cross-platform environment bootstrap
  docking_core/              reusable modules
references/
  workflow.md                structure/box/water/parameter decisions
  interpretation.md          reading outputs, limits, reporting language
assets/
  ligands.example.csv        example ligand list
  target.example.yaml        commented target config template
targets/
  er_alpha.yaml              validated ERα example (agonist, 1A52)
  egfr_kinase.yaml           validated EGFR kinase example (1M17)
```

## License

MIT — see [LICENSE](LICENSE).

## Citation / credit

Built on RDKit, Meeko, AutoDock Vina, and PyMOL. Docking methodology follows the standard AutoDock Vina workflow; interaction analysis is a lightweight, dependency-free alternative to PLIP for cross-platform use.
