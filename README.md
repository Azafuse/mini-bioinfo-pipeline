# Mini-Bioinformatics Pipeline: Long-Read Sequencing QC

A reproducible Snakemake pipeline for quality control analysis of long-read sequencing data (Oxford Nanopore / PacBio).

## Overview

This pipeline performs three main steps:

1. **NanoPlot QC** — Industry-standard quality control tool for long-read data
2. **Custom Read Statistics** — Per-read GC content, read length, and mean quality score calculation
3. **Visualization** — Distribution plots and summary statistics for all metrics

## Project Structure

```
mini-bioinfo-pipeline/
├── Snakefile              # Pipeline definition (Snakemake)
├── Dockerfile             # Reproducible Docker environment
├── config.yaml            # Pipeline configuration
├── scripts/
│   ├── read_stats.py      # Per-read statistics calculator
│   ├── visualize.py       # Distribution plots & summary stats
│   └── simulate_reads.py  # (Optional) Test data generator
├── data/                  # Place your FASTQ file here
├── results/               # Pipeline outputs (auto-generated)
│   ├── nanoplot/           # NanoPlot QC report
│   ├── read_stats.csv     # Per-read statistics
│   └── plots/             # Distribution plots
└── README.md
```

## Quick Start

### Option A: Run with Docker (Recommended)

```bash
# 1. Build the Docker image
docker build -t bioinfo-pipeline .

# 2. Run the pipeline (mount your data directory)
docker run --rm \
  -v $(pwd)/data:/pipeline/data \
  -v $(pwd)/results:/pipeline/results \
  bioinfo-pipeline
```

### Option B: Run Locally

**Prerequisites:**
- Python 3.9+
- Conda or pip

```bash
# 1. Install dependencies
pip install snakemake pandas matplotlib scipy numpy pyyaml
pip install NanoPlot  # or: conda install -c bioconda nanoplot

# 2. Place your FASTQ file in data/ and update config.yaml
# 3. Run the pipeline
snakemake --cores 4
```

### Using Your Own Data

1. Place your `.fastq` file in the `data/` directory
2. Edit `config.yaml`:
   ```yaml
   input_fastq: "data/your_file.fastq"
   output_dir: "results"
   ```
3. Run the pipeline

### Generate Test Data (Optional)

```bash
python scripts/simulate_reads.py 5000 data/sample_reads.fastq
```

## Pipeline Output

| Output | Description |
|--------|-------------|
| `results/nanoplot/` | NanoPlot HTML report, statistics, and plots |
| `results/read_stats.csv` | CSV with per-read: `read_id, gc_content, read_length, mean_quality` |
| `results/plots/qc_summary.png` | Combined 3-panel distribution figure |
| `results/plots/gc_content.png` | GC content distribution |
| `results/plots/read_lengths.png` | Read length distribution (log-scaled) |
| `results/plots/quality_scores.png` | Mean quality score distribution |

## Tools & Dependencies

- **Snakemake** — Workflow management
- **NanoPlot** — Long-read QC (bioinformatics tool)
- **Python** (pandas, matplotlib, scipy) — Custom analysis & visualization

---

## Email to Professor Kılıç

**To:** Prof. Dr. Kılıç  
**Subject:** Sequencing QC Results — Ready for Review

Dear Professor Kılıç,

I have completed the quality control analysis of the long-read sequencing data from your recent run. Here is a summary of the findings:

### What I Did

I built an automated analysis pipeline that:
1. Ran a standard QC tool (NanoPlot) designed for long-read sequencing data
2. Calculated three key metrics for every single read: **GC content**, **read length**, and **quality score**
3. Generated distribution plots to visually inspect the data quality

### Key Results

| Metric | Mean | Median | Notes |
|--------|------|--------|-------|
| Read Length | 1,038 bp | 547 bp | N50 = 1,761 bp; longest read = 686 kb |
| GC Content | 53.0% | 53.5% | Unimodal normal distribution |
| Quality Score | Q17.9 | Q17.3 | 48.6% of reads above Q10 |
| Total Reads | 81,011 | — | 84.1 Mb total bases |

### Interpretation

- **Read Lengths:** The dataset contains 81,011 reads with a median length of 547 bp and an N50 of 1,761 bp. The distribution is right-skewed, which is typical for long-read sequencing. While the median is relatively short, the dataset includes ultra-long reads up to 686 kb, indicating good library diversity. The shorter median may reflect the nature of the sample (e.g., cDNA or amplicon-based library) or fragmentation during preparation.
- **GC Content:** The GC distribution is centered around 53% with a clean, unimodal bell-shaped curve. This single-peak pattern is a good sign — it indicates no significant contamination from other organisms. The GC percentage is consistent with many bacterial or GC-rich eukaryotic genomes.
- **Quality Scores:** The mean quality of Q17.9 is excellent for Nanopore data, well above the Q7 minimum threshold. About 48.6% of reads exceed Q10 and 8.5% exceed Q15. The quality distribution shows a slight bimodal pattern, with a smaller peak around Q5–10 and a dominant peak at Q12–20, which is common in Nanopore runs due to varying pore performance.

### Recommendation

The data quality looks good overall. **I recommend proceeding to the alignment step.** The quality scores are strong (mean Q17.9), providing sufficient accuracy for reliable genome mapping. Before alignment, I would suggest applying a light quality and length filter (e.g., removing reads below Q7 and shorter than 200 bp) to clean up the lower-quality tail, but this would only affect a small fraction of the dataset.

I've attached the summary figures for your reference. Please let me know if you have any questions or would like me to proceed with the next steps.

Best regards,  
[Your Name]
