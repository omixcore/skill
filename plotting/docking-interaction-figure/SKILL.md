---
name: docking-interaction-figure
description: Create and revise publication figures from existing protein–ligand docking poses, molecular renders and interaction reports. Use for 分子对接图、蛋白配体结合口袋、残基标注、二维相互作用图、PyMOL 局部放大图 or 3D/2D docking figure assembly.
---

# Docking interaction figures / 分子对接相互作用图

Use the user's language. Prepare figures from existing results. Preserve source coordinates, ligand identity, pose and reported annotations. Keep scientific interpretation separate from visual editing.

## 1. 输入核对 / Source audit

- Inventory the supplied complex or receptor and matching pose (PDB, mmCIF, PDBQT, MOL2 or SDF), chemical reference, interaction export (such as PLIP, LigPlot+ or a contact table), existing renders and reference layout. Use only what the requested panels require.
- Match model, pose ID, ligand instance, chain, residue number, insertion code and alternate location across sources. Keep the original numbering. Verify the coordinate frame before combining separate files. Resolve ambiguity with the user if it changes the depicted complex.
- 只有截图时，以可见标注为限进行排版。缺少结构、键级或接触记录时，明确哪些内容无法核实。保留已知信息，省略无依据的细节。
- With screenshots alone, edit the visible layout. Never invent hidden geometry, chemical bonds, residue identities, distances or contacts. Use a matching chemical reference for bond order, charge, stereochemistry and aromaticity. Record any unresolved mapping.

## 2. 构图 / Composition

Choose the smallest layout that answers the question. A single requested close-up needs no decorative panels. For a full figure, use an overview above two aligned detail panels or adjust the grid to the available evidence.

- **A · 复合物全景 / Overview.** Render the supplied pose in its receptor context. Use a muted blue-grey cartoon or surface and a contrasting ligand. Mark the area enlarged in B with a thin outline or leader. Keep the orientation consistent or state the rotation in the legend.
- **B · 口袋局部 / Pocket.** Use the same pose and ligand colors. Show only the supplied, relevant annotated residues. Place concise chain-aware labels in clear space. Distinguish reported interaction classes by color and line pattern, with a compact key. Show distances only when supplied and mapped to the specified endpoints, in Å. Preserve the distinction between atom, ring-centroid and other reported measurements.
- **C · 二维相互作用 / 2D map.** Use a chemically verified ligand depiction with editable bonds and text where available. Place residue labels around it and route reported contact lines to their mapped atoms or groups. Preserve bond order, aromatic rings, charge and stereochemistry. Keep association lines distinct from covalent bonds. Match labels, interaction classes and pose to B.
- For multiple complexes align comparable panels, use one legend and consistent visual encoding. Keep model scores with their original units and method. Treat docking contacts as predictions. Do not label a docking score as a measured affinity.

## 3. 出版规范 / Publication style

- Default to a 160 mm figure width and height up to 247 mm. Use a white background and whitespace between panels. Preserve aspect ratios. Use Arial 7 pt regular pure black text, uppercase 10 pt bold black panel letters and 0.5 pt black structural lines. Report font substitution.
- Suggested graphical colors are slate blue #7896AB for the receptor, amber #DF9B42 for ligand carbon and muted teal #54998A for residue carbon. Preserve meaningful element colors. Keep labels black. Use consistent line patterns as well as color for interaction categories.
- 省略装饰性小标题和有底色的文字框。图注按面板解释结构来源、构象编号、配体、颜色、虚线、距离含义和预测性质。仅在有依据时标注水分子、金属及桥接相互作用。
- Keep original scene files or rendering commands when available. Compose editable SVG and PDF with live labels. Embed high-resolution 3D renders at native proportions and describe raster layers accurately. Render at final size and inspect a 300 dpi preview. Supply 600 dpi TIFF if requested, using a sufficiently detailed source.

## 4. 五轮复核 / Five checks

1. **Identity** — cross-check the source complex, pose, chain, ligand and residue numbering against every panel.
2. **Chemistry** — compare the 2D ligand with the reference, checking benzene-ring proportions, bond orders, stereochemistry, charge and attachment points. Respect the perspective of the original 3D view.
3. **Annotations** — trace every reported line and distance to its source endpoints and check the key, units and caption. Remove unsupported labels.
4. **Readability** — inspect at print size for hidden ligand atoms, crossing leaders, overlapping text, clipped edges, distorted symbols and inconsistent scales.
5. **Export** — reopen PDF and SVG, check dimensions, editable labels, fonts and image resolution, then compare with the source. Correct defects and repeat affected checks. Report any checks that could not be completed.

交付图件及图注，按需附可复现的绘图脚本、场景和接触明细。内部检查记录与正式图件分开。保留真实来源、署名及必要披露。
