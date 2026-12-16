---
name: docking-interaction-figure
description: Dock one or a set of small molecules into a protein receptor and produce annotated ligand-receptor interaction figures (hydrogen bonds, hydrophobic contacts, pi-stacking, water bridges) from a SMILES list plus a receptor PDB ID/co-crystal ligand. Use when a user asks to dock a compound or pollutant into a target protein, visualize or analyze docking poses, generate protein-ligand interaction diagrams, or screen several molecules against one binding pocket. CPU-only, no API keys, fully offline after the one-time structure download.
---

# Docking Interaction Figure

## Purpose

Turn a small-molecule SMILES (or a list of them) plus a receptor definition into
three concrete deliverables: docking scores with quality flags, a per-molecule
contact table, and a publication-style PNG figure with hydrogen bonds and
distances annotated. One command runs the whole chain from SMILES to figure.

The pipeline is deliberately narrow: **one receptor, one binding pocket, N
ligands**. It does not support blind docking, free-energy perturbation, or MD — see
"Scope and limits" below.

## When to use

- "Dock bisphenol A into the estrogen receptor and show me the interactions."
- "These 5 pollutants — run them against ERα and draw the binding mode."
- "Given PDB 1A52 chain A, what residues contact my compound?"
- Any request for a 2D-style annotated interaction figure from a docked pose.

Do **not** use for: protein design, apo-structure blind docking, covalent
docking, metal-coordinating sites, absolute binding-affinity prediction, or
clinical decisions. Vina scores are hypotheses, not measurements.

## Inputs to collect from the user

Three receptor facts and one ligand fact are required before docking:

| Item | Example | Why needed |
|---|---|---|
| PDB ID | `1A52` | Source structure from RCSB |
| Chain | `A` | Which copy of the receptor to keep |
| Co-crystal ligand resname | `EST` | Defines the docking box center/size and anchors retained waters |
| Ligand SMILES | `CC(C)(c1ccc(O)cc1)c1ccc(O)cc1` | The molecule(s) to dock |

If the user gives a receptor by common name (e.g. "ERα", "EGFR") rather than a
PDB ID, help them choose a **holo** structure before proceeding: search RCSB
for the target with a bound ligand, prefer a good-resolution agonist/antagonist
conformation matching their question, and identify the co-crystal ligand
residue name. See `references/workflow.md` §"Choosing the structure". Do not
silently guess a PDB ID — the conformer and box are scientific choices the user
should confirm.

If only a pocket is known and there is no co-crystal ligand, use explicit
`--box-center X Y Z --box-size X Y Z` instead of `--ref-ligand`.

## Quick start

First-time setup (one-time, ~2–3 min; needs internet):

```bash
python scripts/setup.py
```

This creates `.venv/` with pinned Python deps and downloads the correct Vina
binary for Windows/Linux/macOS into `scripts/bin/`.

Then dock one molecule and render its figure:

```bash
python scripts/run_docking.py \
  --pdb-id 1A52 --chain A --ref-ligand EST \
  --ligand "bisphenol_A:CC(C)(c1ccc(O)cc1)c1ccc(O)cc1" \
  --out results
```

For a set of molecules, put `name,smiles` rows in a CSV (see
`assets/ligands.example.csv`) and pass `--ligands-csv FILE.csv`. Figures are
produced by default; add `--no-render` to skip them.

## Workflow

The entry script `scripts/run_docking.py` performs five steps; each has a
scientific decision that matters more than the command itself:

1. **Receptor** — download PDB, keep one chain, retain crystallographic waters
   within `--water-cutoff` Å of the co-crystal ligand, normalize altlocs, derive
   the box from the ligand heavy atoms, build receptor PDBQT with Meeko.
2. **Ligands** — embed each SMILES into 3D (ETKDGv3 + MMFF), write SDF, convert
   to PDBQT with Meeko. Protonation/tautomer state is the user's responsibility.
3. **Dock** — AutoDock Vina with fixed seed; parse top pose affinity, RMSD, and
   the `atEdge` flag (a pose touching the box wall has an invalid score).
4. **Contacts** — geometric detection of hydrogen bonds, hydrophobic contacts,
   π-stacking, salt bridges, and water bridges from the top pose.
5. **Figure** — headless PyMOL renders a ligand-centred PNG with polar-contact
   dashes and a `.pse` session the user can open and edit locally.

Outputs under `--out`: `receptor/`, `ligands/`, `docking/summary.csv`,
`interactions/interactions.csv`, `figures/*.png`. Read `references/workflow.md`
for the method decisions and `references/interpretation.md` for how to judge a
result before reporting it.

## Validate before trusting a setup

Always offer a redock self-check when introducing a new target:

```bash
python scripts/run_docking.py --config targets/er_alpha.yaml --validate
```

It docks the co-crystal ligand back into its own pocket and reports heavy-atom
RMSD. A credible setup reproduces the crystal pose within ~2 Å and is not
`atEdge`. A FAIL means the box, chain, or water handling needs review — do not
dock other molecules until it passes. The ERα example passes at ~0.38 Å.

## Critical cautions

- **Conformation must match the question.** Nuclear receptors and kinases have
  distinct active/inactive conformations; an agonist-shaped pocket is not an
  antagonist pocket. Record which one was used.
- **Do not strip all waters.** Polar anchoring (e.g. ERα estradiol 3-OH to
  Glu353/Arg394 via a conserved water) disappears in a dry receptor, and Vina
  cannot invent it back.
- **Vina error is ~2–3 kcal/mol.** Do not rank weak binders on small score
  differences, and never compare scores across different targets.
- **A figure is not proof.** Docking generates poses/contacts as hypotheses;
  activity claims need experimental validation (e.g. reporter gene assays).
- **Box clipping invalidates scores.** If `atEdge=True`, enlarge the box and
  re-run; do not report that affinity.

## Bundled resources

- `scripts/run_docking.py` — CLI entry point (all five steps).
- `scripts/setup.py` — cross-platform one-shot environment bootstrap.
- `scripts/docking_core/` — reusable modules: receptor prep, ligand embedding,
  Vina execution/parsing, contact analysis, PyMOL rendering.
- `references/workflow.md` — structure selection, box/water/conformation
  decisions, parameter choices, and worked examples.
- `references/interpretation.md` — reading the outputs, sanity checks, known
  failure modes, and what can/cannot be claimed.
- `assets/ligands.example.csv` — example ligand list (name,smiles).
- `assets/target.example.yaml` — annotated target config template.
- `targets/er_alpha.yaml`, `targets/egfr_kinase.yaml` — validated examples.

## Figure layout / 图件排版

For existing poses, visual editing or final panel assembly, follow [publication layout and five visual checks](references/figure-layout.md). Use the original PNG and PyMOL session as source material. Label embedded raster layers accurately.

Source: [Dr-Yuxing/docking-interaction-figure](https://github.com/Dr-Yuxing/docking-interaction-figure/tree/f4aad8fdb00cf5f7b92a6577c0064eca088ddc2c) · [MIT license](LICENSE).
