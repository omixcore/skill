# DAP-seq / ampDAP-seq 数据获取、分析与出版级峰图可视化完整操作手册（SOP）

> **默认示范案例**：玉米耐盐调控通路 `ZmWRKY93`（`Zm00001d039245`）→ `ZmPRH103`（`Zm00001d035263`）及其拟南芥直系同源模块（`AtWRKY6/31/42` → `AtAP2C3/2/1`）、`ZmWRKY93` 全基因组启动子结合 TOP 10 靶基因、以及结合 `mGRN+` 与盐胁迫 RNA-seq（`GSE128432`）构建定量调控网络。
> **适用系统**：Linux（Ubuntu / CentOS / WSL2）或 macOS（推荐 Linux 服务器/工作站执行测序比对，本地或服务器均可运行 Python 绘图）。

---

## 目录

1. [默认数据集清单与官方下载直链](#1-默认数据集清单与官方下载直链)
2. [软件与 Python 环境安装](#2-软件与-python-环境安装)
3. [目录初始化与默认数据一键下载脚本](#3-目录初始化与默认数据一键下载脚本)
4. [上游分析流程：从原始 FASTQ 到 BigWig 与 Peak（路径 B）](#4-上游分析流程从原始-fastq-到-bigwig-与-peak路径-b)
5. [靶基因启动子峰提取与 TOP 10 筛选代码](#5-靶基因启动子峰提取与-top-10-筛选代码)
6. [结合 `mGRN+` 与盐胁迫 RNA-seq 计算定量调控网络](#6-结合-mgrn-与盐胁迫-rna-seq-计算定量调控网络)
7. [出版级矢量峰图绘制完整代码（单基因 & TOP 10 拼图）](#7-出版级矢量峰图绘制完整代码单基因--top-10-拼图)
8. [交互式快速预览（IGV）与输出质检](#8-交互式快速预览igv与输出质检)
9. [常见报错与避坑指南](#9-常见报错与避坑指南)

---

## 1. 默认数据集清单与官方下载直链

本项目所有图形均基于已公开的真实高通量数据，使用前请务必注意**参考基因组版本严格一致**（玉米默认 **B73 RefGen_v4**，拟南芥默认 **TAIR10 / Araport11**）。

### 1.1 玉米 `ZmWRKY93` / `ZmWRKY32` / `Halo` 实测 ampDAP-seq（Yuan 等, 2024, *Nat. Commun.*）

用于绘制 `ZmPRH103` 峰图及 `ZmWRKY93` 启动子结合 TOP 10 靶基因峰图（B73 v4）：

| 样本 / 角色 | GEO 编号 | 官方页面 / 文件直链 |
| :--- | :--- | :--- |
| 系列总入口（161 个 TF） | `GSE201700` | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE201700 |
| `ZmWRKY93` BigWig | `GSM6069727` | https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM6069nnn/GSM6069727/suppl/GSM6069727_scTF-037_FKDL202616999.bw |
| `ZmWRKY93` narrowPeak | `GSM6069727` | https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM6069nnn/GSM6069727/suppl/GSM6069727_scTF-037_FKDL202616999.narrowPeak.gz |
| `ZmWRKY32` BigWig（同源对照） | `GSM6069785` | https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM6069nnn/GSM6069785/suppl/GSM6069785_scTF-024_FKDL202616986.bw |
| `ZmWRKY32` narrowPeak | `GSM6069785` | https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM6069nnn/GSM6069785/suppl/GSM6069785_scTF-024_FKDL202616986.narrowPeak.gz |
| 空白对照子系列 | `GSE229946` | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE229946 |
| `Halo1` 空载对照 BigWig | `GSM7181725` | https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM7181nnn/GSM7181725/suppl/GSM7181725_Halo-2nd.bw |

### 1.2 玉米 513 TF 峰集与 `mGRN+` 调控网络（Huo 等, 2025, *Mol. Plant.*）

用于构建 Panel A 调控网络（397,699 条调控边，覆盖 6 大组织，B73 v4）：

| 资源内容 | 入口 / 直链 |
| :--- | :--- |
| 原始测序数据（NGDC GSA） | https://ngdc.cncb.ac.cn/gsa/browse/CRA022036 |
| 配套 GEO 入口 | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE201701 |
| Zenodo 数据仓库总页面 | https://doi.org/10.5281/zenodo.16027369 |
| 全网调控边表 `mGRN.csv` | https://zenodo.org/api/records/16027369/files/mGRN.csv/content |
| 根组织子网 `mGRN_root.csv` | https://zenodo.org/api/records/16027369/files/mGRN_root.csv/content |
| 513 个 TF 过滤峰包 | https://zenodo.org/api/records/16027369/files/513_TFs_peak_filter_after.tar.gz/content |
| 在线 IGV 浏览器 | https://dap-seq.maize-endosperm.cn/ |
| 官方分析脚本（GitHub） | https://github.com/Huo-qiang/accuracy-enhanced-maize-gene-regulatory-network |

> 提示：`mGRN_leaf.csv`、`mGRN_ear.csv`、`mGRN_seed.csv`、`mGRN_stem.csv`、`mGRN_tassel.csv` 均位于上述 Zenodo 16027369 页面，可将直链中的 `mGRN_root.csv` 替换为对应文件名下载。

### 1.3 玉米盐胁迫转录组（用于给 `mGRN+` 边加权）

| 数据集 | 样本构成 | 官方页面 / 文件直链 |
| :--- | :--- | :--- |
| `GSE128432`（默认，原生 B73 v4 基因号） | 24 个样本（耐盐/敏盐 × 根/地上部 × 对照/盐胁迫 × 3 重复） | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE128432 |
| `GSE128432_RAW.tar` 表达矩阵压缩包 | 24 个基因表达表（`Zm00001d...`） | https://ftp.ncbi.nlm.nih.gov/geo/series/GSE128nnn/GSE128432/suppl/GSE128432_RAW.tar |

### 1.4 拟南芥 `AtWRKY6` / `AtWRKY31` / `AtWRKY42` ampDAP-seq（O'Malley 等, 2016, *Cell*）

用于绘制 `AtAP2C3`（`AT2G40180`）、`AtAP2C2`（`AT1G07160`）、`AtAP2C1`（`AT2G30020`）跨物种对照峰图（TAIR10）：

| 样本 | GEO / SRA 编号 | GEM narrowPeak 下载直链 |
| :--- | :--- | :--- |
| 系列总入口 | `GSE60143` | https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE60143 |
| `AtWRKY6` (colamp) | `GSM1925727` / `SRX1412707` | https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM1925nnn/GSM1925727/suppl/GSM1925727_DAPSeq-WRKY_tnt-WRKY6_colamp_a-chr1-5_GEM_events.narrowPeak.gz |
| `AtWRKY31` (colamp) | `GSM1925709` / `SRX1412689` | https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM1925nnn/GSM1925709/suppl/GSM1925709_DAPSeq-WRKY_tnt-WRKY31_colamp_a-chr1-5_GEM_events.narrowPeak.gz |
| `AtWRKY42` (colamp) | `GSM1925713` / `SRX1412693` | https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM1925nnn/GSM1925713/suppl/GSM1925713_DAPSeq-WRKY_tnt-WRKY42_colamp_a-chr1-5_GEM_events.narrowPeak.gz |

> 注意：`GSE60143` 在 GEO 上默认提供 GEM 峰文件（`.narrowPeak.gz`），连续 RPM 信号轨需从对应 SRA（`SRX1412707`、`SRX1412689`、`SRX1412693` 及空载 `Halo` 对照）下载 FASTQ 并按第 4 节比对生成 BigWig。

### 1.5 参考基因组与基因注释（GFF3 / FASTA）

- **玉米 B73 RefGen_v4（Ensembl Plants release 49）**：
  - GFF3 注释：https://ftp.ebi.ac.uk/ensemblgenomes/pub/release-49/plants/gff3/zea_mays/Zea_mays.B73_RefGen_v4.49.gff3.gz
  - 基因组 FASTA（用于 W-box 序列检索或 Bowtie2 建库）：https://ftp.ebi.ac.uk/ensemblgenomes/pub/release-49/plants/fasta/zea_mays/dna/Zea_mays.B73_RefGen_v4.dna.toplevel.fa.gz
  - MaizeGDB 镜像入口：https://www.maizegdb.org/
- **拟南芥 TAIR10 / Araport11**：
  - Ensembl Plants 入口：https://plants.ensembl.org/Arabidopsis_thaliana/Info/Index

---

## 2. 软件与 Python 环境安装

推荐使用 **Miniconda / Mamba** 创建独立环境，避免依赖冲突。

### 2.1 安装分析与可视化环境（Conda + Pip）

```bash
# 1. 创建独立环境（Python 3.10）
conda create -n dapseq_viz python=3.10 -y
conda activate dapseq_viz

# 2. 安装生信上游比对、Call Peak 与文件处理工具（仅需跑原始 FASTQ 时必装）
conda install -c bioconda -c conda-forge \
    sra-tools fastp bowtie2 samtools bedtools macs3 deeptools \
    pysam pybigwig -y

# 3. 安装 Python 数据分析与出版级绘图核心库
pip install numpy pandas scipy matplotlib openpyxl

# 4. 安装系统 PDF 质检工具与 Liberation Sans（Arial 等宽替代字体，Linux Ubuntu/Debian）
sudo apt-get update
sudo apt-get install -y qpdf poppler-utils fonts-liberation
```

### 2.2 验证环境是否就绪

```bash
python3 -c "import pyBigWig, numpy, pandas, scipy, matplotlib; print('Python env OK!')"
which qpdf pdfinfo pdffonts
```

---

## 3. 目录初始化与默认数据一键下载脚本

将以下脚本保存为 `download_default_data.sh` 并运行，即可自动建立标准工作目录并下载本项目默认数据。

```bash
#!/usr/bin/env bash
set -euo pipefail

# 1. 创建标准目录结构
mkdir -p work_dapseq/{raw_dap,huo2025,salt_rnaseq,ref_genome,at_dap,scripts,results}
cd work_dapseq

echo "[1/5] 下载玉米 ZmWRKY93 / ZmWRKY32 / Halo ampDAP-seq BigWig 与 narrowPeak (GSE201700 / GSE229946)..."
curl -fL "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM6069nnn/GSM6069727/suppl/GSM6069727_scTF-037_FKDL202616999.bw" \
     -o raw_dap/GSM6069727_WRKY93.bw
curl -fL "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM6069nnn/GSM6069727/suppl/GSM6069727_scTF-037_FKDL202616999.narrowPeak.gz" \
     -o raw_dap/GSM6069727_WRKY93.narrowPeak.gz
curl -fL "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM6069nnn/GSM6069785/suppl/GSM6069785_scTF-024_FKDL202616986.bw" \
     -o raw_dap/GSM6069785_WRKY32.bw
curl -fL "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM7181nnn/GSM7181725/suppl/GSM7181725_Halo-2nd.bw" \
     -o raw_dap/GSM7181725_Halo1.bw

echo "[2/5] 下载 Huo 等 (2025) mGRN+ 调控网络与 513 TF 峰文件 (Zenodo 16027369)..."
curl -fL "https://zenodo.org/api/records/16027369/files/mGRN.csv/content" -o huo2025/mGRN.csv
curl -fL "https://zenodo.org/api/records/16027369/files/mGRN_leaf.csv/content" -o huo2025/mGRN_leaf.csv
curl -fL "https://zenodo.org/api/records/16027369/files/mGRN_root.csv/content" -o huo2025/mGRN_root.csv
curl -fL "https://zenodo.org/api/records/16027369/files/513_TFs_peak_filter_after.tar.gz/content" \
     -o huo2025/513_TFs_peak_filter_after.tar.gz

echo "[3/5] 下载玉米盐胁迫 RNA-seq 表达矩阵 (GSE128432, n=24)..."
curl -fL "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE128nnn/GSE128432/suppl/GSE128432_RAW.tar" \
     -o salt_rnaseq/GSE128432_RAW.tar

echo "[4/5] 下载拟南芥 AtWRKY6 / AtWRKY31 / AtWRKY42 GEM 峰文件 (GSE60143)..."
curl -fL "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM1925nnn/GSM1925727/suppl/GSM1925727_DAPSeq-WRKY_tnt-WRKY6_colamp_a-chr1-5_GEM_events.narrowPeak.gz" \
     -o at_dap/AtWRKY6_colamp.narrowPeak.gz
curl -fL "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM1925nnn/GSM1925709/suppl/GSM1925709_DAPSeq-WRKY_tnt-WRKY31_colamp_a-chr1-5_GEM_events.narrowPeak.gz" \
     -o at_dap/AtWRKY31_colamp.narrowPeak.gz
curl -fL "https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM1925nnn/GSM1925713/suppl/GSM1925713_DAPSeq-WRKY_tnt-WRKY42_colamp_a-chr1-5_GEM_events.narrowPeak.gz" \
     -o at_dap/AtWRKY42_colamp.narrowPeak.gz

echo "[5/5] 下载玉米 B73 v4 GFF3 注释..."
curl -fL "https://ftp.ebi.ac.uk/ensemblgenomes/pub/release-49/plants/gff3/zea_mays/Zea_mays.B73_RefGen_v4.49.gff3.gz" \
     -o ref_genome/Zea_mays.B73_RefGen_v4.49.gff3.gz

echo "全部默认数据下载完成！目录列表："
ls -lh raw_dap/ huo2025/ salt_rnaseq/ at_dap/ ref_genome/
```

运行方式：

```bash
bash download_default_data.sh
```

> 若 Ensembl FTP 偶发 503 限流，可加 `--retry 5 --retry-delay 5` 参数重试，或直接从 MaizeGDB 下载相同版本的 B73 v4 GFF3。

---

## 4. 上游分析流程：从原始 FASTQ 到 BigWig 与 Peak（路径 B）

> 如果你使用的是玉米 `GSE201700`（已有现成 `.bw` 和 `.narrowPeak.gz`），可以**直接跳过本节进入第 5 节**。
> 如果你需要处理自己测序的 DAP-seq FASTQ，或从 `GSE60143` 的 SRA 原始数据重算拟南芥连续 RPM BigWig，请按以下标准流程执行：

```bash
#!/usr/bin/env bash
set -euo pipefail

# 参数配置（以拟南芥 AtWRKY6 = SRX1412707 为例，替换成对应 SRR 即可）
SRR="SRR2981149"                  # 示例 SRR，先用 esearch/efetch 或 SRA 页面查具体 SRR
REF_FA="ref_genome/TAIR10.fa"
IDX="ref_genome/tair10_bt2"
THREADS=8

# 1. 下载并拆分 FASTQ
prefetch ${SRR}
fasterq-dump --split-files --threads ${THREADS} ${SRR} -O fastq/

# 2. 接头修剪与低质量过滤
fastp -i fastq/${SRR}_1.fastq -o clean/${SRR}_clean.fq.gz \
      -q 20 -l 30 -w ${THREADS} -h clean/${SRR}_fastp.html

# 3. 建立参考基因组 Bowtie2 索引（首次运行一次即可）
if [ ! -f "${IDX}.1.bt2" ]; then
    bowtie2-build --threads ${THREADS} ${REF_FA} ${IDX}
fi

# 4. 比对、按 MAPQ>=30 过滤、排序并去重
bowtie2 -p ${THREADS} -x ${IDX} -U clean/${SRR}_clean.fq.gz \
    | samtools view -@ ${THREADS} -bS -q 30 - \
    | samtools sort -@ ${THREADS} -o bam/${SRR}.sorted.bam

samtools markdup -r -@ ${THREADS} bam/${SRR}.sorted.bam bam/${SRR}.dedup.bam
samtools index bam/${SRR}.dedup.bam

# 5. 使用 MACS3 Call Peak（以 Halo 空载对照 BAM 作为 -c 背景）
# 拟南芥有效基因组大小 -g 1.19e8；玉米 B73 有效基因组大小 -g 2.1e9
macs3 callpeak \
    -t bam/${SRR}.dedup.bam \
    -c bam/Halo_control.dedup.bam \
    -f BAM -g 1.19e8 -q 0.01 \
    --keep-dup all --call-summits \
    -n AtWRKY6_ampDAP --outdir peaks/

# 6. 生成标准化的 RPM/CPM BigWig（延伸读段至典型片段长度 200 bp）
bamCoverage \
    -b bam/${SRR}.dedup.bam \
    -o bigwig/AtWRKY6_ampDAP.rpm.bw \
    --binSize 10 \
    --extendReads 200 \
    --normalizeUsing CPM \
    --numberOfProcessors ${THREADS}
```

> **核心换算说明**：`bamCoverage --normalizeUsing CPM` 等价于 **RPM（Reads Per Million）**，即每个 bin 内的覆盖度按总有效比对读段数归一化，确保 `AtWRKY6`、`AtWRKY31`、`AtWRKY42` 与 `Halo` 对照的纵轴高度可直接横向比较。

---

## 5. 靶基因启动子峰提取与 TOP 10 筛选代码

下面脚本（保存为 `scripts/extract_top10_targets.py`）直接读取 `GSM6069727_WRKY93.narrowPeak.gz` 和玉米 B73 v4 GFF3，自动筛选落入基因启动子区（默认 `TSS −2000 bp ~ +200 bp`）的结合峰，按峰值打分降序输出全量启动子靶基因表与 TOP 10 JSON，供后续绘图使用。

```python
#!/usr/bin/env python3
"""
从 narrowPeak 与 GFF3 中提取 TF 启动子结合靶基因并筛选 TOP 10。
默认数据：ZmWRKY93 (GSM6069727_WRKY93.narrowPeak.gz) + B73 v4 GFF3
"""
import gzip, re, json, csv
from collections import defaultdict

GFF3_PATH = "ref_genome/Zea_mays.B73_RefGen_v4.49.gff3.gz"
PEAK_PATH = "raw_dap/GSM6069727_WRKY93.narrowPeak.gz"
PROM_UP   = 2000   # TSS 上游最大距离 (bp)
PROM_DOWN = 200    # TSS 下游最大距离 (bp)

# 1. 解析 GFF3，提取所有蛋白编码基因的染色体、正负链、TSS 与功能描述
genes_by_chr = defaultdict(list)
with gzip.open(GFF3_PATH, "rt") as f:
    for line in f:
        if line.startswith("#"):
            continue
        p = line.strip().split("\t")
        if len(p) < 9 or p[2] != "gene":
            continue
        m_id = re.search(r"ID=gene:(Zm00001d\d+)", p[8])
        if not m_id:
            continue
        gid = m_id.group(1)
        chrom = p[0].replace("chr", "")
        s, e, strand = int(p[3]), int(p[4]), p[6]
        tss = s if strand == "+" else e
        m_desc = re.search(r"description=([^;]+)", p[8])
        desc = m_desc.group(1).split("[Source:")[0].strip() if m_desc else ""
        genes_by_chr[chrom].append({
            "gene": gid, "chrom": chrom, "strand": strand,
            "gene_start": s, "gene_end": e, "tss": tss, "desc": desc
        })

# 2. 读取 narrowPeak，将每个峰匹配到启动子窗口内的靶基因（每个基因保留最强峰）
best_hit = {}
with gzip.open(PEAK_PATH, "rt") as f:
    for line in f:
        p = line.strip().split("\t")
        if len(p) < 10:
            continue
        chrom = p[0].replace("chr", "")
        p0, p1 = int(p[1]), int(p[2])
        summit = p0 + int(p[9]) if p[9] != "-1" else (p0 + p1) // 2
        # 第 5 列为 score，第 7 列为 signalValue（MACS 富集度/信号强度）
        score = float(p[4])
        for g in genes_by_chr.get(chrom, []):
            rel_dist = (summit - g["tss"]) if g["strand"] == "+" else (g["tss"] - summit)
            if -PROM_UP <= rel_dist <= PROM_DOWN:
                gid = g["gene"]
                if gid not in best_hit or score > best_hit[gid]["score"]:
                    best_hit[gid] = {
                        **g,
                        "p0": p0, "p1": p1, "mid": summit,
                        "score": score, "dist": rel_dist
                    }

# 3. 按峰分值降序排序并导出 CSV 与 TOP 10 JSON
ranked = sorted(best_hit.values(), key=lambda x: -x["score"])
for i, rec in enumerate(ranked, 1):
    rec["rank"] = i

with open("results/all_promoter_targets.csv", "w", newline="") as f:
    cols = ["rank", "gene", "chrom", "strand", "tss", "p0", "p1", "dist", "score", "desc"]
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(ranked)

with open("results/top10_targets.json", "w") as f:
    json.dump(ranked[:10], f, indent=2)

print(f"共匹配到 {len(ranked)} 个启动子靶基因，TOP 10 已保存至 results/top10_targets.json")
for rec in ranked[:10]:
    print(f"  #{rec['rank']:2d} {rec['gene']} (chr{rec['chrom']}:{rec['strand']}) | dist={rec['dist']:+5d} bp | score={rec['score']:.1f} | {rec['desc'][:40]}")
```

---

## 6. 结合 `mGRN+` 与盐胁迫 RNA-seq 计算定量调控网络

Huo 等（2025）公开发布的 `mGRN.csv` 仅包含 `TF,Target` 两列二元边。利用 `GSE128432`（24 个玉米盐胁迫样本，原生 B73 v4 基因号）可以为 `ZmWRKY93` 全部 778 个靶基因以及 `ZmPRH103` 核心子网络赋予真实定量权重（Pearson $r$、$p$ 值与 Spearman $\rho$）。

将以下代码保存为 `scripts/compute_salt_weighted_grn.py`：

```python
#!/usr/bin/env python3
"""
利用 Huo 等 (2025) mGRN+ 与公开玉米盐胁迫 RNA-seq (GSE128432, n=24)
计算 ZmWRKY93 全部 778 个靶基因的定量共表达权重。
"""
import csv, tarfile, gzip
import numpy as np
from scipy.stats import pearsonr, spearmanr

FOCAL_TF = "Zm00001d039245"   # ZmWRKY93
MGRN_CSV = "huo2025/mGRN.csv"
RNA_TAR  = "salt_rnaseq/GSE128432_RAW.tar"

# 1. 从 mGRN+ 提取 ZmWRKY93 的全部靶基因
targets = sorted({
    row["Target"]
    for row in csv.DictReader(open(MGRN_CSV))
    if row["TF"] == FOCAL_TF
})
gene_set = set(targets) | {FOCAL_TF}
print(f"mGRN+ 中 ZmWRKY93 靶基因总数：{len(targets)}")

# 2. 读取 GSE128432 全部 24 个样本并做 log2(expr + 1) 转换
expr = {g: [] for g in gene_set}
with tarfile.open(RNA_TAR) as tf:
    for member_name in sorted(tf.getnames()):
        sample_dict = {}
        with gzip.open(tf.extractfile(member_name), "rt") as gz:
            for line in gz:
                parts = line.strip().split("\t")
                if len(parts) >= 2 and parts[0] in gene_set:
                    sample_dict[parts[0]] = float(parts[1])
        for g in gene_set:
            expr[g].append(sample_dict.get(g, 0.0))

w93_vec = np.log2(np.array(expr[FOCAL_TF]) + 1.0)

# 3. 逐一计算 Pearson r 与 Spearman rho
rows = []
for tg in targets:
    v = np.log2(np.array(expr[tg]) + 1.0)
    if np.std(v) == 0:
        r_val, p_val, rho_val, sp_val = 0.0, 1.0, 0.0, 1.0
    else:
        r_val, p_val = pearsonr(w93_vec, v)
        rho_val, sp_val = spearmanr(w93_vec, v)
    rows.append({
        "TF": FOCAL_TF, "Target": tg,
        "Pearson_r": f"{r_val:.4f}", "Pearson_p": f"{p_val:.3e}",
        "Spearman_rho": f"{rho_val:.4f}", "Spearman_p": f"{sp_val:.3e}"
    })

rows.sort(key=lambda x: -abs(float(x["Pearson_r"])))
with open("results/ZmWRKY93_regulon_salt_weighted.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

n_pos = sum(1 for x in rows if float(x["Pearson_p"]) < 0.05 and float(x["Pearson_r"]) > 0)
n_neg = sum(1 for x in rows if float(x["Pearson_p"]) < 0.05 and float(x["Pearson_r"]) < 0)
print(f"显著正相关 (r>0, p<0.05): {n_pos}；显著负相关 (r<0, p<0.05): {n_neg}")
```

---

## 7. 出版级矢量峰图绘制完整代码（单基因 & TOP 10 拼图）

以下脚本（保存为 `scripts/plot_dapseq_top10_tracks.py`）封装了**坐标提取、负链自动镜像翻转、15 bp 分箱平滑、TF 与 Halo 同尺度纵轴对齐、GFF3 外显子/CDS 绘制、以及 160 × 246 mm 期刊标准矢量 PDF/SVG 导出**的完整逻辑。直接运行即可生成与本项目完全一致的 TOP 10 峰图，也可修改 `top10` 列表绘制任意自定义基因（如 `ZmPRH103`）。

```python
#!/usr/bin/env python3
"""
出版级 DAP-seq / ampDAP-seq 多面板矢量峰图绘制模板（160.00 x 246.00 mm）
默认绘制 ZmWRKY93 结合最强 TOP 10 靶基因（2 列 x 5 行）。
"""
import os, re, json, gzip, zipfile, subprocess
import numpy as np
import pyBigWig
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# ---------------------------------------------------------------------------
# 1. 全局期刊排版参数（160 mm 宽，嵌入 TrueType 字体，SVG 文字可编辑）
# ---------------------------------------------------------------------------
W_MM, H_MM = 160.0, 246.0
MM_TO_IN   = 1.0 / 25.4
FONT_FAM   = "Liberation Sans"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": [FONT_FAM, "Arial", "DejaVu Sans"],
    "font.size": 6.5,
    "text.color": "#000000",
    "axes.edgecolor": "#000000",
    "axes.linewidth": 0.50,
    "pdf.fonttype": 42,       # 保留可编辑矢量文字，不转曲线
    "ps.fonttype": 42,
    "svg.fonttype": "none",   # SVG 文字可直接在 Illustrator / Inkscape 编辑
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
})

# 柔和科研配色
C_CORAL    = "#D96B5E"   # ZmWRKY93 主信号
C_CORAL_L  = "#FBEAE7"   # 峰区高亮背景
C_STEEL    = "#5B8AB5"   # CDS 外显子
C_STEEL_L  = "#E2EEF8"   # UTR
C_CHARCOAL = "#333333"   # Halo 边框
C_GRAY_F   = "#8E96A0"   # Halo 填充

# ---------------------------------------------------------------------------
# 2. 读取输入数据（TOP 10 靶基因、GFF3 外显子/CDS、BigWig）
# ---------------------------------------------------------------------------
GFF3_PATH = "ref_genome/Zea_mays.B73_RefGen_v4.49.gff3.gz"
BW_TF     = "raw_dap/GSM6069727_WRKY93.bw"
BW_HALO   = "raw_dap/GSM7181725_Halo1.bw"
TOP10_JSON = "results/top10_targets.json"

top10 = json.load(open(TOP10_JSON))
gene_ids = {item["gene"] for item in top10}

# 解析每个靶基因典型转录本 (_T001) 的外显子与 CDS
exons_by_gene = {g: [] for g in gene_ids}
cds_by_gene   = {g: [] for g in gene_ids}
tr_to_gene    = {}

with gzip.open(GFF3_PATH, "rt") as f:
    for line in f:
        if line.startswith("#"):
            continue
        p = line.strip().split("\t")
        if len(p) < 9:
            continue
        if p[2] == "mRNA":
            m_id  = re.search(r"ID=transcript:([^;]+)", p[8])
            m_par = re.search(r"Parent=gene:(Zm00001d\d+)", p[8])
            if m_id and m_par and m_par.group(1) in gene_ids:
                g = m_par.group(1)
                if g not in tr_to_gene.values() or m_id.group(1).endswith("_T001"):
                    if m_id.group(1).endswith("_T001"):
                        for k_old in [k for k, v in tr_to_gene.items() if v == g]:
                            del tr_to_gene[k_old]
                    tr_to_gene[m_id.group(1)] = g
        elif p[2] in ("exon", "CDS"):
            m_par = re.search(r"Parent=transcript:([^;]+)", p[8])
            if m_par and m_par.group(1) in tr_to_gene:
                g = tr_to_gene[m_par.group(1)]
                (exons_by_gene if p[2] == "exon" else cds_by_gene)[g].append((int(p[3]), int(p[4])))

bw_tf   = pyBigWig.open(BW_TF)
bw_halo = pyBigWig.open(BW_HALO)

WIN_L, WIN_R = -2500, 1000   # TSS 上游 2.5 kb 至下游 1.0 kb
BIN_BP = 15                  # 15 bp 分箱平滑

def extract_binned_signal(bw, chrom, tss, strand):
    """提取 BigWig 信号，自动适配 chr 前缀、负链镜像翻转与分箱求均值。"""
    c_bw = f"chr{chrom}" if f"chr{chrom}" in bw.chroms() else str(chrom).replace("chr", "")
    if strand == "+":
        g0, g1 = tss + WIN_L, tss + WIN_R
        vals = np.nan_to_num(bw.values(c_bw, g0, g1, numpy=True), nan=0.0)
    else:
        g0, g1 = tss - WIN_R, tss - WIN_L
        vals = np.nan_to_num(bw.values(c_bw, g0, g1, numpy=True), nan=0.0)[::-1]  # 负链翻转
    n_bins = len(vals) // BIN_BP
    binned = vals[:n_bins * BIN_BP].reshape(n_bins, BIN_BP).mean(axis=1)
    xs_kb  = (np.arange(n_bins) * BIN_BP + BIN_BP / 2.0 + WIN_L) / 1000.0
    return xs_kb, binned

# ---------------------------------------------------------------------------
# 3. 绘制 2 列 × 5 行十面板复合峰图
# ---------------------------------------------------------------------------
fig = plt.figure(figsize=(W_MM * MM_TO_IN, H_MM * MM_TO_IN), dpi=300)

def add_mm_ax(x, y, w, h):
    return fig.add_axes([x / W_MM, y / H_MM, w / W_MM, h / H_MM])

fig.text(4.0 / W_MM, 242.5 / H_MM,
         r"Top 10 $\mathit{ZmWRKY93}$ promoter-binding targets (B73 ampDAP-seq, GSE201700)",
         ha="left", va="center", fontsize=7.2, fontweight="bold")

COL_XS     = [14.0, 93.0]
W_TRK      = 63.5
ROW_Y_TOPS = [233.5, 187.5, 141.5, 95.5, 49.5]
h_tf, gap1, h_halo, gap2, h_gen = 14.5, 1.5, 6.2, 1.2, 7.0
tags = list("ABCDEFGHIJ")

for idx, item in enumerate(top10):
    row, col = idx // 2, idx % 2
    x0, y_top = COL_XS[col], ROW_Y_TOPS[row]

    gid, chrom, strand = item["gene"], str(item["chrom"]), item["strand"]
    tss, score, dist   = int(item["tss"]), float(item["score"]), int(item["dist"])
    p0_rel = (int(item["p0"]) - tss) / 1000.0 if strand == "+" else (tss - int(item["p1"])) / 1000.0
    p1_rel = (int(item["p1"]) - tss) / 1000.0 if strand == "+" else (tss - int(item["p0"])) / 1000.0

    xs, y_tf   = extract_binned_signal(bw_tf,   chrom, tss, strand)
    _,  y_halo = extract_binned_signal(bw_halo, chrom, tss, strand)

    mx   = max(float(np.max(y_tf)), float(np.max(y_halo)), 1.0)
    ymax = np.ceil(mx / 5.0) * 5.0 if mx <= 15 else np.ceil(mx / 10.0) * 10.0

    # 面板编号与基因标题
    desc = (item.get("desc") or "Uncharacterized")[:28]
    fig.text((x0 - 11.0) / W_MM, (y_top + 2.8) / H_MM, tags[idx], fontsize=9.5, fontweight="bold", va="center")
    fig.text(x0 / W_MM, (y_top + 2.8) / H_MM, f"#{item['rank']} {gid} · {desc}", fontsize=5.6, fontweight="bold", va="center")
    fig.text((x0 + W_TRK) / W_MM, (y_top + 2.8) / H_MM, f"chr{chrom} ({strand})", fontsize=5.1, color="#555555", ha="right", va="center")

    # (1) ZmWRKY93 信号轨
    y1 = y_top - h_tf
    ax1 = add_mm_ax(x0, y1, W_TRK, h_tf)
    ax1.axvspan(p0_rel, p1_rel, facecolor=C_CORAL_L, alpha=0.85, zorder=0)
    ax1.axvline(0.0, color="#444444", linestyle="--", linewidth=0.45, zorder=1)
    ax1.fill_between(xs, 0.0, y_tf, facecolor=C_CORAL, alpha=0.26, zorder=2)
    ax1.plot(xs, y_tf, color=C_CORAL, linewidth=0.75, zorder=3)
    ax1.set_xlim(WIN_L / 1000.0, WIN_R / 1000.0)
    ax1.set_ylim(0.0, ymax)
    ax1.set_yticks([0, ymax])
    ax1.set_yticklabels(["0", f"{ymax:g}"], fontsize=5.4)
    ax1.set_xticks([])
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.text(-0.078, 0.50, "WRKY93\nampDAP", transform=ax1.transAxes, ha="right", va="center", fontsize=5.0, color=C_CORAL)

    ann_x, ann_ha = (0.96, "right") if (dist / 1000.0) < -0.95 else (-2.44, "left")
    ax1.text(ann_x, ymax * 0.86, f"Peak {dist} bp (score {score:.1f})\nmax {np.max(y_tf):.1f}",
             ha=ann_ha, va="top", fontsize=4.8, fontweight="bold", color=C_CORAL,
             bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=0.35, alpha=0.8))

    # (2) Halo 空载对照轨（与 TF 共享完全相同的 ylim）
    y2 = y1 - gap1 - h_halo
    ax2 = add_mm_ax(x0, y2, W_TRK, h_halo)
    ax2.axvspan(p0_rel, p1_rel, facecolor=C_CORAL_L, alpha=0.55, zorder=0)
    ax2.axvline(0.0, color="#444444", linestyle="--", linewidth=0.45, zorder=1)
    ax2.fill_between(xs, 0.0, y_halo, facecolor=C_GRAY_F, alpha=0.35, zorder=2)
    ax2.plot(xs, y_halo, color=C_CHARCOAL, linewidth=0.65, zorder=3)
    ax2.set_xlim(WIN_L / 1000.0, WIN_R / 1000.0)
    ax2.set_ylim(0.0, ymax)
    ax2.set_yticks([0, ymax])
    ax2.set_yticklabels(["0", f"{ymax:g}"], fontsize=5.1)
    ax2.set_xticks([])
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.text(-0.078, 0.50, "Halo", transform=ax2.transAxes, ha="right", va="center", fontsize=5.1)

    # (3) 基因结构轨（UTR + CDS + TSS 箭头）
    y3 = y2 - gap2 - h_gen
    ax3 = add_mm_ax(x0, y3, W_TRK, h_gen)
    ax3.set_xlim(WIN_L / 1000.0, WIN_R / 1000.0)
    ax3.set_ylim(0.0, 1.0)
    ax3.axvspan(p0_rel, p1_rel, facecolor=C_CORAL_L, alpha=0.65, zorder=0)
    ax3.axvline(0.0, color="#444444", linestyle="--", linewidth=0.45, zorder=1)
    ax3.plot([WIN_L / 1000.0, 0.0], [0.58, 0.58], color="#999999", linewidth=0.65)
    ax3.plot([0.0, WIN_R / 1000.0], [0.58, 0.58], color="#000000", linewidth=0.75)

    for grp, col, hh, z in [(exons_by_gene[gid], C_STEEL_L, 0.22, 3), (cds_by_gene[gid], C_STEEL, 0.30, 4)]:
        for gs, ge in grp:
            ra = (gs - tss) if strand == "+" else (tss - ge)
            rb = (ge - tss) if strand == "+" else (tss - gs)
            a, b = max(min(ra, rb), WIN_L), min(max(ra, rb), WIN_R)
            if b > a:
                ax3.add_patch(Rectangle((a / 1000.0, 0.58 - hh / 2), (b - a) / 1000.0, hh,
                                        facecolor=col, edgecolor="#000000", linewidth=0.38, zorder=z))

    ax3.plot([0.0, 0.0], [0.72, 0.92], color="#000000", linewidth=0.55)
    ax3.annotate("", xy=(0.14, 0.92), xytext=(0.0, 0.92),
                 arrowprops=dict(arrowstyle="->", color="#000000", lw=0.55, mutation_scale=4.2))
    ax3.text(-0.078, 0.58, "Gene", transform=ax3.transAxes, ha="right", va="center", fontsize=5.1)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    ax3.spines["left"].set_visible(False)
    ax3.set_yticks([])
    ax3.set_xticks([-2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0])
    ax3.set_xticklabels(["−2.5", "−2.0", "−1.5", "−1.0", "−0.5", "0", "+0.5", "+1.0"], fontsize=5.2)
    if row == 4:
        ax3.set_xlabel("Position relative to TSS (kb; B73 v4)", fontsize=5.8, labelpad=1.8)

bw_tf.close()
bw_halo.close()

# ---------------------------------------------------------------------------
# 4. 导出可编辑矢量 PDF + SVG 并用 qpdf 线性化清理元数据
# ---------------------------------------------------------------------------
raw_pdf = "results/ZmWRKY93_Top10_raw.pdf"
fin_pdf = "results/ZmWRKY93_Top10_tracks.pdf"
fin_svg = "results/ZmWRKY93_Top10_tracks.svg"

fig.savefig(raw_pdf, format="pdf", dpi=300, metadata={"Creator": "", "Producer": "", "Title": "", "Author": ""})
fig.savefig(fin_svg, format="svg", dpi=300, metadata={"Creator": "", "Title": "", "Date": ""})
plt.close(fig)

subprocess.run(["qpdf", "--linearize", raw_pdf, fin_pdf], check=True)
print("输出完成：", fin_pdf, fin_svg)
```

---

## 8. 交互式快速预览（IGV）与输出质检

### 8.1 桌面端 IGV 快速核查单个位点

在写脚本批量出图前，推荐先用桌面软件 **IGV**（https://igv.org/）快速浏览目标位点：
1. 在 IGV 顶部选择/导入玉米 **B73 v4** 基因组（`.fa` + `.gff3`）。
2. 将 `GSM6069727_WRKY93.bw`、`GSM7181725_Halo1.bw` 和 `GSM6069727_WRKY93.narrowPeak.gz` 拖入窗口。
3. 在搜索框输入坐标（例如 `ZmPRH103`：`chr6:18,175,424-18,178,424`），右键选中两条 BigWig 轨点击 **Group Autoscale**，确保两者纵轴尺度一致。

### 8.2 矢量 PDF 出版质检命令

```bash
# 检查精确物理尺寸（160 x 246 mm ≈ 453.54 x 697.32 pts）与元数据是否已清空
pdfinfo results/ZmWRKY93_Top10_tracks.pdf | grep -E "Page size|Creator|Producer"

# 检查嵌入字体（确认均为 TrueType LiberationSans/Arial，无缺失字体回退）
pdffonts results/ZmWRKY93_Top10_tracks.pdf

# 转成 300 DPI PNG 目视检查文字有无重叠或裁切
pdftoppm -png -r 300 results/ZmWRKY93_Top10_tracks.pdf results/qa_preview
```

---

## 9. 常见报错与避坑指南

| 现象 / 报错 | 根本原因 | 解决方案 |
| :--- | :--- | :--- |
| 目标基因启动子区完全查不到峰 | 参考基因组版本错配（如用 B73 v5 坐标去查 B73 v4 的 BigWig：`ZmPRH103` 在 v4 是 `chr6:18.17 Mb`，在 v5 是 `chr6:27.48 Mb`） | 务必确认 BigWig、narrowPeak 与 GFF3 同属 **B73 v4**（或同属 **B73 v5**），切勿混用 |
| `RuntimeError: Invalid interval` (`pyBigWig`) | 染色体命名格式不统一（GFF3 写 `6`，而 BigWig 写 `chr6`） | 先用 `bw.chroms()` 检查实际键名，再统一加/去 `chr` 前缀 |
| 负链基因的启动子峰画到了基因体右侧 | 提取负链基因 BigWig 数组后未做镜像翻转 | 负链（`strand == "-"`）必须执行 `vals = vals[::-1]`，并同步用 `tss - coord` 换算外显子与峰坐标 |
| `Halo` 对照背景看起来和 TF 一样高 | 两条轨各自自动缩放（Autoscale），把 `0.2` 的噪声拉满成了整个纵轴 | 强制让 TF 与 `Halo` 共用同一个 `ylim = (0, ymax)` |
| PDF/SVG 导入 Illustrator 后文字无法编辑或字体错乱 | Matplotlib 默认将文字转为路径或未安装 `Liberation Sans` | 设置 `pdf.fonttype = 42`、`svg.fonttype = "none"`，并安装 `fonts-liberation` |
