"""Rank narrowPeak summits near GFF3 gene boundaries using zero-based coordinates."""
import argparse
import bisect
import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote


def records(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.startswith("##FASTA"):
                break
            if line.strip() and not line.startswith(("#", "track ", "browser ")):
                yield line.rstrip("\r\n").split("\t")


def rank(annotation, peaks, output):
    groups = defaultdict(list)
    genes = {}
    for chrom, _, kind, start, end, _, strand, _, attrs in records(annotation):
        if kind != "gene" or strand not in ("+", "-"):
            continue
        info = dict(pair.split("=", 1) for pair in attrs.split(";") if "=" in pair)
        gene = unquote(info["ID"]).removeprefix("gene:")
        if not gene or gene in genes or not 1 <= int(start) <= int(end):
            raise ValueError(f"Invalid or duplicate gene: {gene}")
        tss = int(start if strand == "+" else end) - 1
        groups[chrom, strand].append((tss, gene))
        genes[gene] = dict(gene=gene, chrom=chrom, strand=strand, tss=tss,
                           desc=unquote(info.get("description", "")))
    if not genes:
        raise ValueError("No usable GFF3 gene records")
    for group in groups.values():
        group.sort()
    known = {key[0] for key in groups}
    hits = []
    unmatched = set()
    for fields in records(peaks):
        chrom, start, end, name, score, _, signal, _, _, offset = fields[:10]
        start, end, offset = int(start), int(end), int(offset)
        score, signal = float(score), float(signal)
        if not (0 <= start < end and -1 <= offset < end - start
                and math.isfinite(score) and math.isfinite(signal)):
            raise ValueError(f"Invalid peak: {name}")
        if chrom not in known:
            unmatched.add(chrom)
            continue
        summit = start + offset if offset >= 0 else (start + end) // 2
        for strand, sign in [("+", 1), ("-", -1)]:
            group = groups.get((chrom, strand), [])
            low, high = sorted((summit - sign * 200, summit + sign * 2000))
            left = bisect.bisect_left(group, (low,))
            right = bisect.bisect_left(group, (high + 1,))
            for tss, gene in group[left:right]:
                hits.append(dict(**genes[gene], p0=start, p1=end, mid=summit,
                                 position_type="summit" if offset >= 0 else "midpoint",
                                 dist=sign * (summit - tss), score=score,
                                 signalValue=signal, peak=name))
    if unmatched:
        raise ValueError(f"Resolve unannotated contigs before ranking: {sorted(unmatched)}")
    hits.sort(key=lambda h: (-h["score"], -h["signalValue"], abs(h["dist"]),
                             h["gene"], h["p0"], h["p1"], h["peak"]))
    best = {}
    for hit in hits:
        if hit["gene"] not in best:
            best[hit["gene"]] = dict(rank=len(best) + 1, **hit)
    output.mkdir(parents=True, exist_ok=False)
    columns = "gene chrom strand tss desc p0 p1 mid position_type dist score signalValue peak".split()
    for filename, rows, headers in [
        ("all_hits.csv", hits, columns),
        ("all_promoter_targets.csv", best.values(), ["rank"] + columns),
    ]:
        with (output / filename).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
    top = list(best.values())[:10]
    (output / "top10_targets.json").write_text(json.dumps(top, indent=2), encoding="utf-8")
    print(f"{len(hits)} hits, {len(best)} genes, {len(top)} top targets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotation", type=Path)
    parser.add_argument("peaks", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rank(args.annotation, args.peaks, args.output)
