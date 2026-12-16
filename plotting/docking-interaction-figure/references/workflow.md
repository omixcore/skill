# Workflow: decisions that determine whether a docking result means anything

This document is the methodological core. Read it before choosing a structure
or interpreting a result. The commands are simple; the decisions are not.

## 1. Choosing the structure

Docking is only as good as the receptor conformation. Spend time here.

- **Prefer holo over apo.** A structure with a bound ligand shows a formed
  pocket. An apo structure may have collapsed or shifted side chains.
- **Match the biological question to the conformation.** Nuclear receptors
  (ER, AR, etc.) position helix 12 differently for agonists vs antagonists;
  kinases have active (DFG-in) and inactive (DFG-out) states. Docking an
  antagonist into an agonist conformation answers the wrong question.
  - ERα agonist example: PDB 1A52 (co-crystal estradiol, resname EST).
  - ERα antagonist example: PDB 3ERT (co-crystal tamoxifen, resname OHT).
- **Check resolution and completeness.** Prefer ≤2.5 Å; verify the key pocket
  residues are actually resolved in the deposited coordinates.
- **Find the co-crystal ligand resname.** After downloading, list HETATM
  residue names and pick the small-molecule ligand, not the buffer/ion:

  ```python
  from docking_core.receptor import find_het_ligands
  from pathlib import Path
  text = Path("results/receptor/1A52.pdb").read_text(errors="replace")
  print(sorted(find_het_ligands(text).keys()))
  ```

- **If several copies exist** (e.g. estradiol on chains A and B), the chain
  argument confines the box to one site. Without it, the box spans both.

## 2. Box definition

The box comes from the co-crystal ligand heavy atoms plus padding
(`--box-padding`, default 5 Å), capped by `--box-max`. This is far more
reliable than blind docking.

- If `--ref-ligand` is set, the box is derived automatically and waters within
  `--water-cutoff` Å of that ligand are retained.
- If no co-crystal ligand exists, supply `--box-center X Y Z --box-size X Y Z`
  explicitly (center at the known pocket, size covering it plus ~5 Å margin).
- After docking, check `at_box_edge` in `docking/summary.csv`. `True` means the
  pose was clipped — enlarge the box and re-dock, or the affinity is invalid.

## 3. Water strategy

Water is a feature, not noise, for many polar binding sites.

- Default `water_cutoff=4.0` keeps crystallographic waters near the reference
  ligand. This preserves water-mediated hydrogen bonds.
- Set `--water-cutoff 0` only when the site is genuinely hydrophobic or when
  deliberately testing a dry model — and say so when reporting.
- ERα is the textbook case: estradiol's 3-OH reaches Glu353/Arg394 through a
  conserved water, and 17β-OH hydrogen-bonds His524. A dry receptor loses the
  first bridge entirely.

## 4. Ligand preparation

`--ligand NAME:SMILES` or a CSV with `name,smiles` columns.

- RDKit embeds a 3D conformer (ETKDGv3) and minimizes with MMFF94.
- **Protonation and tautomer state are not decided for you.** Choose the state
  relevant to the experimental pH and supply that SMILES. A neutral carboxylate
  vs its anion can change the result completely.
- Names become figure filenames — keep them filesystem-safe (no slashes).

## 5. Docking parameters

- `--exhaustiveness 32` is a reasonable default; raise to 64 for final results
  or flexible ligands, lower to 8 for a quick smoke test.
- `--seed 42` is fixed, so repeat runs are reproducible.
- `--cpu N` limits threads; omit to use all cores.
- Vina is CPU-only — no GPU and no API key are required.

## 6. Validate a new target (redock)

Before docking real molecules, dock the co-crystal ligand back into its own
pocket:

```bash
python scripts/run_docking.py --config targets/er_alpha.yaml --validate
```

PASS criteria: heavy-atom RMSD < 2 Å and `at_box_edge=False`. This verifies the
chain, box, water handling, and protonation setup are self-consistent. A FAIL
usually means: wrong chain, box too small, reference ligand resname wrong, or a
flexible ligand whose crystal pose is hard to reproduce. Fix these before
trusting any docking score.

## 7. Reading the outputs

- `docking/summary.csv` — one row per ligand: affinity (kcal/mol), ligand
  efficiency, RMSD bounds, number of poses, `at_box_edge`, SMILES.
- `interactions/interactions.csv` — hydrogen bonds, hydrophobic contacts,
  π-stacking, salt bridges, water bridges for the top pose.
- `figures/<name>_interactions.png` — ligand in magenta, pocket residues in
  pale cyan, yellow dashed polar contacts with distance labels; `<name>.pse`
  opens in desktop PyMOL for editing.

## 8. Known failure modes

| Symptom | Likely cause | Fix |
|---|---|---|
| `at_box_edge=True` | Box too small / ligand too large | Increase padding or box size |
| No poses | Bad ligand PDBQT / box mismatch | Check SMILES, regenerate ligand, check box |
| RMSD huge on redock | Wrong chain or flexible ligand | Check chain; accept higher RMSD for long ligands |
| No hydrogen bonds found | Waters stripped or wrong conformer | Restore waters; confirm agonist/antagonist state |
| PyMOL render fails | Missing system OpenGL/OSMesa on Linux | Install `libosmesa6` / `libgl1-mesa-dri`, or use `--no-render` |
| Installation fails compiling Vina/ProDy | Building from source | Use `setup.py` (prebuilt binary + meeko `--read_pdb`) |

## 9. Worked example: ERα with environmental pollutants

```bash
python scripts/run_docking.py --config targets/er_alpha.yaml \
  --ligands-csv assets/ligands.example.csv --out results
```

With the agonist conformation 1A52, reported affinities were approximately:
estradiol −10.69 (positive control), genistein −8.40, bisphenol A −8.35,
bisphenol S −7.82, 4-nonylphenol −6.62 kcal/mol. Estradiol reproduced the
canonical Glu353/Arg394 hydrogen bonds and Phe404 π-stacking, confirming the
setup. Differences within ~2 kcal/mol are not meaningful — this ordering is
illustrative, not a potency ranking.
