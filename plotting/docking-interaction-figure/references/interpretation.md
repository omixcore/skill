# Interpretation: what a docking result can and cannot support

Read this before writing up a result or making a claim.

## What is reliable

- **Pose plausibility**: whether a ligand can fit the pocket and roughly what
  orientation it adopts.
- **Contact inventory**: which residues are within hydrogen-bonding or
  hydrophobic range of the docked pose. Useful for designing follow-up
  experiments (e.g. which residue to mutate).
- **Relative pose comparison** across close analogues docked into the *same*
  structure with the *same* setup.

## What is not reliable

- **Absolute affinity.** AutoDock Vina's empirical scoring error is roughly
  2–3 kcal/mol. Treat scores as coarse bins, not measurements.
- **Fine ranking of weak binders.** Environmental pollutants often bind in the
  low-micromolar range; their scores can differ by less than the noise floor.
  A 0.5 kcal/mol gap is not evidence of stronger binding.
- **Cross-target comparison.** A −8 on one protein and −10 on another are not
  comparable — score scales depend on the receptor and pocket.
- **Activity claims.** Docking says "can bind", not "activates" or "inhibits".
  Agonist vs antagonist depends on conformational effects (e.g. helix 12
  positioning in nuclear receptors) that a single rigid-receptor docking pose
  cannot establish.

## Sanity checklist before reporting

1. Did the redock self-check pass (RMSD < 2 Å, `at_box_edge=False`)?
2. Is the receptor conformation the right one (agonist/antagonist, active/inactive)?
3. Were relevant crystallographic waters retained?
4. Is every `at_box_edge` flag `False` in the summary?
5. Are the key contacts consistent with what is known for this pocket, if any?
6. Is the protonation/tautomer state appropriate for the experimental pH?

If any answer is no, resolve it before interpreting the numbers.

## Language to use

- Defensible: "docking suggested a plausible binding mode in which compound X
  forms a hydrogen bond with residue Y"; "these poses generate the hypothesis
  that residue Y is important."
- Avoid: "compound X binds with Kd = ..."; "X is a potent agonist because its
  docking score is lower"; "X binds more strongly than Y" for small gaps.

## When to escalate beyond docking

- Need quantitative ΔΔG for a small analogue series → free-energy perturbation.
- Need pose stability over time → molecular dynamics; a pose that leaves the
  pocket within ~10 ns is not a credible binding mode.
- Need activity/efficacy conclusions → experimental assays (e.g. reporter gene,
  E-SCREEN for estrogenic activity).
