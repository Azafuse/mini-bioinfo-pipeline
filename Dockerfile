FROM python:3.11-slim

LABEL maintainer="yeet"
LABEL description="Mini-Bioinformatics Pipeline for Long-Read QC"

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies via pip (lighter than conda)
RUN pip install --no-cache-dir \
    snakemake \
    NanoPlot \
    pandas \
    matplotlib \
    scipy \
    numpy \
    pyyaml

# Set working directory
WORKDIR /pipeline

# Copy pipeline files
COPY Snakefile config.yaml ./
COPY scripts/ scripts/

# Default command: run the pipeline
ENTRYPOINT ["snakemake", "--cores", "4"]
