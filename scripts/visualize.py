#!/usr/bin/env python3
"""
visualize.py - Generate distribution plots and summary statistics
from read_stats.py output.

Produces:
  - GC Content distribution (histogram + KDE)
  - Read Length distribution (histogram, log-scaled)
  - Mean Quality Score distribution (histogram + KDE)
  - Combined summary figure
  - Printed summary statistics (mean, median, std, min, max, N50 for lengths)
"""

import sys
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np


def calculate_n50(lengths):
    """Calculate N50: the read length at which 50% of total bases are in reads >= this length."""
    sorted_lengths = sorted(lengths, reverse=True)
    total = sum(sorted_lengths)
    cumsum = 0
    for length in sorted_lengths:
        cumsum += length
        if cumsum >= total / 2:
            return length
    return 0


def print_summary(df):
    """Print summary statistics for all three metrics."""
    print("=" * 65)
    print("             READ STATISTICS SUMMARY")
    print("=" * 65)
    
    metrics = {
        'Read Length (bp)': 'read_length',
        'GC Content (%)': 'gc_content',
        'Mean Quality (Phred)': 'mean_quality'
    }
    
    for label, col in metrics.items():
        data = df[col]
        print(f"\n  {label}:")
        print(f"    Count   : {len(data):,}")
        print(f"    Mean    : {data.mean():,.2f}")
        print(f"    Median  : {data.median():,.2f}")
        print(f"    Std Dev : {data.std():,.2f}")
        print(f"    Min     : {data.min():,.2f}")
        print(f"    Max     : {data.max():,.2f}")
        
        if col == 'read_length':
            n50 = calculate_n50(data.tolist())
            print(f"    N50     : {n50:,} bp")
            total_bases = data.sum()
            print(f"    Total   : {total_bases:,} bases")
    
    print("\n" + "=" * 65)


def plot_gc_content(ax, gc_data):
    """Plot GC content distribution."""
    ax.hist(gc_data, bins=50, color='#2ecc71', edgecolor='#27ae60',
            alpha=0.75, density=True)
    
    # KDE overlay
    from scipy.stats import gaussian_kde
    kde = gaussian_kde(gc_data)
    x_range = np.linspace(gc_data.min(), gc_data.max(), 200)
    ax.plot(x_range, kde(x_range), color='#1a7a3a', linewidth=2)
    
    ax.axvline(gc_data.mean(), color='#e74c3c', linestyle='--', linewidth=1.5,
               label=f'Mean: {gc_data.mean():.1f}%')
    ax.axvline(gc_data.median(), color='#3498db', linestyle='--', linewidth=1.5,
               label=f'Median: {gc_data.median():.1f}%')
    
    ax.set_xlabel('GC Content (%)', fontsize=12)
    ax.set_ylabel('Density', fontsize=12)
    ax.set_title('GC Content Distribution', fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(axis='y', alpha=0.3)


def plot_read_lengths(ax, length_data):
    """Plot read length distribution with log-scale x-axis."""
    # Use log-spaced bins for better visualization of long-read data
    log_bins = np.logspace(
        np.log10(max(length_data.min(), 1)),
        np.log10(length_data.max()),
        60
    )
    
    ax.hist(length_data, bins=log_bins, color='#3498db', edgecolor='#2980b9',
            alpha=0.75)
    
    ax.set_xscale('log')
    ax.axvline(length_data.mean(), color='#e74c3c', linestyle='--', linewidth=1.5,
               label=f'Mean: {length_data.mean():,.0f} bp')
    ax.axvline(length_data.median(), color='#f39c12', linestyle='--', linewidth=1.5,
               label=f'Median: {length_data.median():,.0f} bp')
    
    # N50
    n50 = calculate_n50(length_data.tolist())
    ax.axvline(n50, color='#9b59b6', linestyle=':', linewidth=1.5,
               label=f'N50: {n50:,} bp')
    
    ax.set_xlabel('Read Length (bp, log scale)', fontsize=12)
    ax.set_ylabel('Count', fontsize=12)
    ax.set_title('Read Length Distribution', fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(axis='y', alpha=0.3)
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))


def plot_quality_scores(ax, quality_data):
    """Plot mean quality score distribution."""
    ax.hist(quality_data, bins=50, color='#e67e22', edgecolor='#d35400',
            alpha=0.75, density=True)
    
    # KDE overlay
    from scipy.stats import gaussian_kde
    kde = gaussian_kde(quality_data)
    x_range = np.linspace(quality_data.min(), quality_data.max(), 200)
    ax.plot(x_range, kde(x_range), color='#a04000', linewidth=2)
    
    ax.axvline(quality_data.mean(), color='#e74c3c', linestyle='--', linewidth=1.5,
               label=f'Mean: Q{quality_data.mean():.1f}')
    ax.axvline(quality_data.median(), color='#3498db', linestyle='--', linewidth=1.5,
               label=f'Median: Q{quality_data.median():.1f}')
    
    # Quality threshold line (Q7 is common Nanopore threshold)
    ax.axvline(7, color='#95a5a6', linestyle=':', linewidth=1.5,
               label='Q7 threshold', alpha=0.7)
    
    ax.set_xlabel('Mean Quality Score (Phred)', fontsize=12)
    ax.set_ylabel('Density', fontsize=12)
    ax.set_title('Mean Read Quality Distribution', fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(axis='y', alpha=0.3)


def main():
    if len(sys.argv) < 3:
        print("Usage: python visualize.py <read_stats.csv> <output_dir>")
        sys.exit(1)

    input_csv = sys.argv[1]
    output_dir = sys.argv[2]

    if not os.path.exists(input_csv):
        print(f"Error: '{input_csv}' not found.")
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)

    # Load data
    df = pd.read_csv(input_csv)
    print(f"Loaded {len(df)} reads from {input_csv}\n")

    # Print summary statistics
    print_summary(df)

    # --- Combined figure ---
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle('Long-Read Sequencing QC Report', fontsize=16, fontweight='bold', y=1.02)
    
    plot_gc_content(axes[0], df['gc_content'])
    plot_read_lengths(axes[1], df['read_length'])
    plot_quality_scores(axes[2], df['mean_quality'])
    
    plt.tight_layout()
    combined_path = os.path.join(output_dir, 'qc_summary.png')
    fig.savefig(combined_path, dpi=150, bbox_inches='tight')
    print(f"\nSaved combined figure: {combined_path}")

    # --- Individual figures ---
    for name, plot_func, data in [
        ('gc_content', plot_gc_content, df['gc_content']),
        ('read_lengths', plot_read_lengths, df['read_length']),
        ('quality_scores', plot_quality_scores, df['mean_quality']),
    ]:
        fig_ind, ax_ind = plt.subplots(figsize=(8, 5))
        plot_func(ax_ind, data)
        plt.tight_layout()
        path = os.path.join(output_dir, f'{name}.png')
        fig_ind.savefig(path, dpi=150, bbox_inches='tight')
        plt.close(fig_ind)
        print(f"Saved: {path}")

    plt.close('all')
    print("\nAll visualizations complete!")


if __name__ == "__main__":
    main()
