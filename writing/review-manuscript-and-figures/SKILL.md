---
name: review-manuscript-and-figures
version: 0.0.1
description: End-to-end workflow for drafting, illustrating, formatting, and submitting high-impact scientific review manuscripts (Briefings in Bioinformatics, iMeta, Nature Reviews style), covering verified literature corpora, 160 mm 4-panel (A–D) vector figures, pure-black Times New Roman three-line-table Word manuscripts, 600 dpi TIFF/PDF figure packs, and ScholarOne submission QC.
---

# Review Manuscript Writing, Multi-Panel Figure Design & Submission Skill

## Purpose

Provide a reproducible, publication-ready workflow for turning a domain literature corpus into a submission-ready English review manuscript with editorial-grade 4-panel vector figures and clean journal submission packages.

Related guidance

- [figure-standards.md](../../plotting/figure-standards.md)
- [reference-verification.md](../reference-verification.md)
- [author-information.md](../author-information.md)
- [funding-conflict-statements.md](../funding-conflict-statements.md)
- [Academic prose polishing](../de-ai-writing/SKILL.md)
- [ai-assisted-artifact-hygiene.md](../../principles/ai-assisted-artifact-hygiene.md)

---

## 1. Review Manuscript Architecture & Literature Grounding

### 1.1 Corpus & Citation Verification
- **Target depth**: 80–150 verified primary milestones plus recent (last 2–3 years) top-journal reviews/perspectives (*Nature*, *Science*, *Cell*, *Nature Methods*, *Nature Biotechnology*, *Bioinformatics*, *Briefings in Bioinformatics*).
- **Programmatic verification**: Store curated references in structured JSON (`verified_refs.json`) and verify every DOI, publication year, journal abbreviation, and author list against Crossref/PubMed before drafting. Never fabricate DOIs, counts, or quantitative benchmarks.
- **Data-driven figures**: Compute corpus statistics (decade trends, journal distributions, algorithmic category counts) directly from the verified reference JSON so text, tables, and figures stay 100% consistent.

For plant reviews, first read 10 directly relevant Review Articles first published online in flagship *Nature* during the rolling three years ending on the search date. Verify the article type, online date, DOI and publisher page, then read the accessible full text and figure legends. Record key claims, evidence limits and visual references. Report any shortfall or abstract-only access. Expand the manuscript’s evidence base with verified primary studies. Follow the [plant review and figure workflow](../../plotting/omics-composite-figure/SKILL.md#plant-literature-reviews-and-main-figures), including post-export checks for distorted glyphs, circles, and benzene rings.

植物综述先精读近三年首次在线发表于 *Nature* 主刊的 10 篇直接相关综述。核对文章类型、日期、DOI 和官方页面，阅读可访问的正文与图注。符合条件不足 10 篇或仅能访问摘要时，如实记录。正文的机制和定量论断追溯到原始研究。

### Article-level review and figure acceptance / 文章级综述与主图验收

- **Scientific depth / 综述深度.** Organize the review around a central scientific question. Explain what each body of evidence supports, where the conclusion applies, why studies disagree, and which experiment could distinguish competing explanations. Compare species, tissues, developmental stages, methods and experimental conditions where they affect interpretation. Trace mechanisms and quantitative claims to verified primary studies and keep open hypotheses explicit.
- **Five main figures / 五张主图.** Design figures alongside the argument, with one distinct scientific question per figure. A possible sequence is the field framework, core mechanism, evidence and disagreements, cross-scale integration, and discriminating experiments. Choose panel counts by content. Maintain *Nature*-level editorial clarity, scientific accuracy, and visual consistency. Use original layouts and cite source concepts or data in the panel-by-panel legends.
- **Visual design / 图面设计.** Remove tinted rectangles around standalone labels and colored background boxes behind schematic elements. Use whitespace, connecting lines and meaningful biological or methodological icons. Keep labels short; omit routine statistical-panel subtitles and allow brief headings in schematics and mechanism figures. Explain panels, arrows, colors, abbreviations and evidence sources in the legend. Apply 160 mm width, black 7 pt Arial text, uppercase 10 pt bold black panel letters and 0.5 pt structural lines. Use unshaded three-line tables with bold first-row headers.
- **Icon review / 图标复核.** Review the icons in each of the five main figures in five distinct passes: (1) recognition without the label, (2) scientific accuracy against the source, (3) consistency across figures, (4) legibility at final print size, and (5) fidelity in the final PDF/SVG export. Redraw or replace unclear icons and repeat the affected checks after correction. 对每张主图的图标分别做 5 轮检查：去掉标签后能否辨认、形态和科学含义是否符合来源、跨图是否一致、最终印刷尺寸下是否清晰、导出 PDF/SVG 后是否失真。不形象或容易误读的图标应重绘或替换，修改后复查受影响的项目。
- **Post-export inspection / 导出后检查.** Inspect each editable PDF and SVG at final size and use a 300 dpi render for magnified checks. Check horizontal and rotated text for stretching, circles and squares for altered proportions, benzene-ring geometry, aromatic bonds and substituent attachments, arrow endpoints, line weights, label collisions, clipping and correspondence with the text. Correct the source or vector transformation, export again and recheck.
- **Clean files / 干净版交付.** Deliver the manuscript, verified reference list, five editable vector main figures and full legends. Clear internal review badges, temporary comments, visible revision markup, promotional AI/tool markers and workflow watermarks from final files. Retain citations, genuine attribution, provenance credentials and required disclosures.

### 1.2 Standard Section Blueprint (Top Bioinformatics / Life-Science Reviews)
1. **Title & Subtitle** (concise main title ≤ 15 words; subtitle optional for ScholarOne).
2. **Authors, Affiliations, Equal Contribution (`†`), Correspondence (`∗`) & ORCIDs** — use the author-confirmed byline and affiliations.
3. **Abstract** (200–300 words, unstructured unless journal requires structured).
4. **Key Points** (3–5 concise bullets required by *Briefings in Bioinformatics* when specified by the target journal).
5. **Keywords** — use the target journal’s keyword limit (six when the portal specifies six).
6. **Thematic Body Sections** (chronological + methodological paradigm transitions, anchored by 3–4 comparative three-line tables).
7. **Dedicated Future Perspectives and Outlook** (3–4 structured subsections covering open technical bottlenecks, benchmarking/reproducibility, multimodal integration, and translational/clinical deployment — placed before Concluding Remarks).
8. **Concluding Remarks** (concise synthesis, no repetitive summary bullets).
9. **Declarations**: Data Availability Statement, Funding (verbatim from author-confirmed funding records), Competing Interests, Author Contributions.
10. **Figure Legends** — complete panel-by-panel (`A–D`) legends placed at the end of the main text so every panel can be read independently.
11. **References** — clean numbered format with plain `https://doi.org/...` URLs.

### 1.3 Target Journal Pre-Check
Before formatting for a target journal, verify current indexing status:
- Confirm active **SCIE / Web of Science** listing (check for recent Clarivate delistings or "On Hold" flags).
- Verify current **CAS (中科院分区)** major/minor tier, Open Access vs. Hybrid APC policy, unsolicited review acceptance, and initial-submission format rules.

---

## 2. Editorial 4-Panel (A–D) Vector Figure Engineering (*iMeta* / *Nature Reviews* Style)

Use the four-panel layout below when it fits the material. For plant reviews, retain five main figures and choose panel counts by content. Use 214 mm as a layout template within the 247 mm ceiling. Keep statistical-panel subtitles in the legends, with concise headings allowed in schematics and mechanism figures.

### 2.1 Hard Geometry & Typography Rules
- **Canvas**: Exact **160 mm width**; full-page 4-panel height **214 mm** (`≤ 247 mm` journal full-page ceiling).
- **Fonts**: `Arial` (use an actual Arial font file when required and report any fallback) — **7 pt Regular `#000000`** for every visible text element (titles, axis labels, ticks, legends, node labels, annotations).
- **Only exception**: Uppercase panel tags **`A`, `B`, `C`, `D`** in **10 pt Bold `#000000`**.
- **Lines & frames**: `0.5 pt` pure-black (`#000000`) axes, ticks, borders, and arrows. **No boxes around standalone text labels.**
- **Color separation**: Keep all text pure black `#000000`; use a harmonized low-saturation pastel tint + mid-tone accent palette (`IM` palette below) for data series and meaningful schematic icons.

```python
IM_PALETTE = {
    "blue":   "#2B7BBA", "blue_tint":   "#EAF3FA",
    "green":  "#2E9E72", "green_tint":  "#E8F6F0",
    "teal":   "#22A3A8", "teal_tint":   "#E6F6F7",
    "amber":  "#E08E2B", "amber_tint":  "#FCF3E6",
    "purple": "#7B61B8", "purple_tint": "#F1EDF9",
    "coral":  "#D95F52", "coral_tint":  "#FCECEB",
    "slate":  "#5A6778", "slate_tint":  "#EEF1F5",
}
```

### 2.2 Four-Panel Composition Pattern
- **Panel A (Top banner / full width)**: Conceptual framework, paradigm timeline, or algorithmic architecture schematic on a clean white canvas.
  - **No numbered step badges on circular medallions** (keep circular icons clean and uncluttered).
- **Panels B, C, D (Lower 2×2 or 3-column grid)**: Combine distinct quantitative/analytical vignettes rather than repeating bar charts:
  - Complexity / scaling curves with explicit quantitative callouts (only when supported by the cited benchmark).
  - Literature corpus distributions (horizontal ranked bars, stacked decade bars, or dot-matrix capability comparisons with clean legends).
  - Bespoke domain vignettes (e.g., pangenome graph bubbles, single-cell manifold trajectory, multimodal encoder-decoder).

### 2.3 Matplotlib Rendering & Geometry Pitfalls (Mandatory Checks)
1. **Prevent squashed/oval circles**: On every schematic or medallion axis, explicitly call `ax.set_aspect("equal")` and match `xlim`/`ylim` to the physical axis aspect ratio. Never draw `Circle()` on an unconstrained non-equal axis.
2. **Avoid missing Unicode superscripts**: `Liberation Sans` lacks glyphs for several Unicode superscripts (`⁶`, `⁸`). Always use Matplotlib mathtext (e.g., `$10^6$–$10^8$`) instead of raw Unicode superscripts.
3. **Prevent label-line collisions**: Explicitly offset threshold labels (`Q20`, `Q30`), speedup callouts, and legend entries with whitespace margins; never rely on default auto-placement alone.
4. **Editable vector output**: Set `pdf.fonttype = 42`, `ps.fonttype = 42`, `svg.fonttype = "none"`. Verify the actual font used in both formats.
5. **Metadata hygiene**: Clear unnecessary workflow and promotional markers. Preserve genuine attribution, provenance credentials, signatures, and required disclosures.
6. **Mandatory visual inspection**: Render every figure to PNG and inspect visually at full resolution for oval circles, text overlaps, clipped ticks, or bold/gray font leaks before packaging.

### 2.4 Dual Figure Export Packs

Confirm the target journal’s current formats and DPI before building submission files. The 600 dpi LZW TIFF pack is a preset.
- **Archival / Revision Pack (`.zip`)**: Editable vector **PDF** (combined + per-figure) + editable **SVG**.
- **Journal Submission Pack (`.zip`)**: Per-figure **600 dpi LZW-compressed TIFF** (`Figure_1.tif`–`Figure_N.tif`) + vector **PDF** for ScholarOne `Figure (Colour)` uploads.

---

## 3. Word (`.docx`) Manuscript Formatting & XML Hygiene

### 3.1 Manuscript Styling Rules

Apply the target journal’s verified requirements when they specify a different format. Use bold Heiti for Chinese header text and bold Times New Roman for English header text.
- **Font**: For the English manuscript template, use **`Times New Roman`** across all body paragraphs, headings, table cells, figure legends, references, and hyperlinks. Explicitly strip CJK fallback fonts (e.g., `SimHei`) from styles and run XML.
- **Color**: 100% **pure black (`#000000`)**, including hyperlinks (override default blue `#223646` / `#0563C1` → `#000000`).
- **Zero body horizontal rules**: Remove all Markdown `---` dividers and Word paragraph borders (`<w:pBdr>`) outside tables.
- **Zero headers and footers**: Strip all `headerReference` and `footerReference` elements from section properties.
- **Strict Three-Line Tables (`三线表`)**: Keep **only** top rule, header-bottom rule, and table-bottom rule; remove all vertical borders and inner gridlines; no shaded header/body fills; bold black header row.

### 3.2 Markdown-to-DOCX Pitfalls
- **Author correspondence asterisk**: Use mathematical asterisk `∗` (`U+2217`) instead of ASCII `*` in YAML/author lines so Markdown parsers do not accidentally italicize text between two asterisks.
- **Parenthesized Elsevier DOIs**: Avoid Markdown `[text](url)` link syntax on DOIs containing parentheses (e.g., `10.1016/0022-2836(70)90057-4`), which can truncate or duplicate links; format reference DOIs as clean plain URLs.

### 3.3 Submission File Trio
1. **Main Text without Embedded Figures** (`*_MainText_NoEmbeddedFigs.docx` + `.pdf`): Verify `0 <w:drawing>` elements in XML, all three-line tables intact, full 4-panel Figure Legends at the end, and compute exact **word count excluding references** (body paragraphs + tables) via Python script.
2. **Complete Reading Copy** (`*_Submission.docx`): Same manuscript with high-res figures embedded for co-author review.
3. **Cover Letter** (`Cover_Letter_<Journal>.docx` + plain-text copy-paste block): Matching `Times New Roman`, scrubbed metadata, summarizing novelty, scope fit, ethical/COI compliance, and including the authors’ verified prior/concurrent submission declaration.

---

## 4. ScholarOne Manuscripts Submission Pre-Flight Checklist

- **Step 1 (Type, Title, Abstract)**: Select exact article type (`Review`); paste clean title and abstract.
- **Step 2 (File Upload)**: Upload **No-Embedded-Figures Main Document** (`Main Document`) + individual **600 dpi TIFFs** (`Figure (Colour)`), filling full `A–D` `Caption / Legend` and `Link text` (`Figure 1`–`Figure N`).
- **Step 3 (Attributes / Keywords)**: ScholarOne auto-extracts keywords from the uploaded manuscript and may exceed the `MAX 6` cap. Keep keywords consistent with the manuscript and the portal’s verified limit.
- **Step 4 (Authors & Institutions)**:
  - Verify author order, emails, affiliations, and **Corresponding Author** designation.
  - **ORCID OAuth requirement**: Submitting author must authorize ORCID via `Associate your existing ORCID iD` (cannot be typed manually). *If linked to the wrong ORCID*: first sign out at `https://orcid.org`, then unlink in ScholarOne top-right `Name → E-Mail / Name`, re-link the correct ORCID, and refresh the Step 4 author row (`Remove` + `Add Author` by email if cached).
  - If the portal flags a Ringgold match, verify the institution and resolve any blocking error in that journal’s form.
- **Step 5 (Reviewers)**: Recommend ≥ 2–3 active international experts (at least 1 from a different country); double-check radio button is **`I recommend this Reviewer`** (never leave `I oppose this Reviewer` selected by mistake); keep `Reason` concise (`< 100` characters).
- **Step 6 (Details & Comments)**: Paste Cover Letter, split multiple grants into separate `Add Funder` rows, enter exact `Number figures`, `Number of tables`, and `Number of Words (excluding references)`, complete COI/consent/copyright/data-policy checkboxes.
- **Step 7 (Review & Submit)**: Confirm green checkmarks (`✓`) on Steps 1–6, open and inspect the merged **View Proof** PDF, request explicit authorization for final submission. The user authenticates directly and confirms the proof and metadata before any final Submit action.
