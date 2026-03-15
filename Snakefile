"""
Snakefile - Mini-Bioinformatics Pipeline for Long-Read QC
=========================================================
Pipeline steps:
  1. NanoPlot  - QC tool for long-read sequencing data
  2. read_stats - Custom per-read statistics (GC%, length, quality)
  3. visualize  - Distribution plots and summary statistics
"""

import yaml

# Load configuration
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

INPUT_FASTQ = config["input_fastq"]
OUTPUT_DIR  = config["output_dir"]


rule all:
    input:
        f"{OUTPUT_DIR}/nanoplot/NanoStats.txt",
        f"{OUTPUT_DIR}/read_stats.csv",
        f"{OUTPUT_DIR}/plots/qc_summary.png"


rule nanoplot_qc:
    """Run NanoPlot for long-read quality control."""
    input:
        fastq = INPUT_FASTQ
    output:
        stats = f"{OUTPUT_DIR}/nanoplot/NanoStats.txt"
    params:
        outdir = f"{OUTPUT_DIR}/nanoplot"
    threads: 4
    shell:
        """
        NanoPlot \
            --fastq {input.fastq} \
            --outdir {params.outdir} \
            --threads {threads} \
            --loglength \
            --plots dot \
            --title "Long-Read QC Report"
        """


rule read_statistics:
    """Calculate per-read GC content, length, and mean quality."""
    input:
        fastq = INPUT_FASTQ
    output:
        csv = f"{OUTPUT_DIR}/read_stats.csv"
    shell:
        """
        python scripts/read_stats.py {input.fastq} {output.csv}
        """


rule visualize:
    """Generate distribution plots and summary statistics."""
    input:
        csv = f"{OUTPUT_DIR}/read_stats.csv"
    output:
        plot = f"{OUTPUT_DIR}/plots/qc_summary.png"
    params:
        outdir = f"{OUTPUT_DIR}/plots"
    shell:
        """
        python scripts/visualize.py {input.csv} {params.outdir}
        """
