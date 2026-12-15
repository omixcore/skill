---
name: dapseq-analysis
description: Analyze plant DAP-seq or ampDAP-seq data, check TF binding near a gene, rank promoter peaks, plot BigWig and Halo tracks, and integrate mGRN+ with RNA-seq. Use for DAP-seq、启动子结合峰、峰轨迹图、TOP 10 靶基因、WRKY or cross-species binding comparisons.
---

# DAP-seq / ampDAP-seq 分析与峰轨迹绘图

Use this workflow for plant transcription factor binding evidence. Respond in the user's language. Read [the supplied SOP](references/sop.md) for dataset leads, upstream tools, network examples and plotting code. Apply the corrections below before using any example. Treat sample mappings, example run IDs, gene aliases, published counts and coordinates as leads to verify, never as results. Use the requested TF, species and target. The maize WRKY93 / PRH103 and Arabidopsis examples are optional.

## 1. 样本与参考版本 / Input audit

- Inventory species, assembly and annotation release, TF identifier, assay type, replicate, control, read layout, signal units, accession, source URL and checksum. Verify against publisher or archive metadata. Confirm that the Halo control is matched. A different TF is a comparator. Keep DAP and ampDAP distinct.
- Match FASTA, GFF3, peak and BigWig builds. Validate chromosome names and lengths. Resolve aliases explicitly. Do not mix B73 v4 and v5 coordinates. For cross-species comparisons verify orthology separately and centre each locus on its own TSS.
- Download only requested inputs. Prefer processed files when suitable. A peak list supports interval plots. Continuous coverage requires an actual signal file or reconstructed coverage. Mark unavailable controls and data gaps explicitly.

## 2. 原始数据 / Raw reads

For FASTQ use SOP §§2–4 as a starting point. Resolve actual run accessions, create output directories, and verify layout before processing. Trim and map both mates for paired-end libraries. Use paired alignment, name collating, fixmate -m, coordinate sorting and markdup when duplicate removal is justified. For single-end data select the actual FASTQ file. Record filters, effective genome size, duplicate policy, library depth, mapping, enrichment and replicate agreement. Call peaks per replicate against the matched control with the appropriate MACS3 input format (BAMPE for paired fragments). Document the consensus rule. Generate coverage with consistent normalization and binning. Avoid fixed extension of paired fragments. Verify deposited units before comparing tracks.

## 3. 启动子与排名 / Promoter ranking

Run the bundled standard-library helper from this skill directory:

    python scripts/rank_promoters.py genes.gff3.gz TF.narrowPeak.gz results

Use a fresh output path. The helper ranks by narrowPeak column 5, as in the SOP, with descending signalValue then absolute distance and gene ID for ties. Report the selected metric, ties and score saturation. It uses gene boundaries as TSS proxies. For transcript-specific work supply a GFF3 with one selected gene feature per locus whose boundaries match the verified transcript, and record its ID. Resolve chromosome aliases before running. Preserve all hits and distinguish a midpoint proxy from a called summit. The top list contains at most ten distinct genes.

GFF3 is 1-based inclusive. Convert the selected TSS to zero-based (start − 1 on +, end − 1 on −). BED, narrowPeak and BigWig use zero-based half-open intervals. Summit = start + offset. Calculate signed distance as summit − TSS on + or TSS − summit on −. Include −2000 through +200 bp by default. Report interval-only overlaps separately when requested. Keep zero hits distinct from unavailable coverage.

## 4. 峰轨迹与质检 / Tracks and QC

Use SOP §7 for the plot structure. Read the helper's zero-based tss and mid fields. For relative [L,R) use [tss+L,tss+R) on + and [tss−R+1,tss−L+1) reversed on −. Clip to chromosome bounds and pad unavailable bases with NA. Mirror a minus-strand genomic interval [a,b) to [tss−b+1,tss−a+1). Transform exons, CDS and peak spans consistently. Select the transcript before collecting its features. Keep the last partial bin and distinguish missing data from measured zero.

Default to −2.5 to +1 kb, 15 bp means, aligned TF/control tracks with identical physical heights and numeric limits when units are comparable, plus a strand-aware gene model. Label units, peak position, TSS and assembly. Use a single locus or a 2-column × 5-row maximum layout. Use actual gene labels and adapt panel count to available targets. Export editable PDF/SVG at 160 mm width and up to 247 mm height. Use black Arial 7 pt, uppercase 10 pt bold panel letters and 0.5 pt structural lines. Report fallback fonts. Omit decorative headings and label boxes. Check a 300 dpi render and compare key loci with source intervals or IGV. Correct overlaps, clipping and distortion before delivery.

## 5. 证据解释与交付 / Interpretation and delivery

For mGRN+ integration verify gene mappings, sample metadata and expression units, normalize appropriately, and retain missing values as missing. Stratify or adjust for tissue, genotype and treatment. Report valid paired n, Pearson and Spearman estimates, P values and BH-adjusted values across tested targets per analysis. Mark constant or insufficient vectors unavailable. Separate network edges, coexpression, sequence motifs and in vitro binding. These observations alone cannot establish in vivo occupancy, activation, repression or salt tolerance.

Deliver requested tracks, full hit and ranked tables, source manifest, reproducible parameters, and concise legends. Include network results only when requested. Report data gaps and unverified assumptions. Keep internal review notes separate from final figures.
