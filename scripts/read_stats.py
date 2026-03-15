#!/usr/bin/env python3
"""
read_stats.py - Calculate per-read statistics from a FASTQ file.

For each read, computes:
  - GC content (%)
  - Read length (bp)
  - Mean Phred quality score

Output: CSV file with columns [read_id, gc_content, read_length, mean_quality]
"""

import sys
import csv
import os


def parse_fastq(filepath):
    """Yield (header, sequence, quality) tuples from a FASTQ file."""
    with open(filepath, 'r') as f:
        while True:
            header = f.readline().strip()
            if not header:
                break
            sequence = f.readline().strip()
            f.readline()  # '+' line
            quality = f.readline().strip()
            yield header, sequence, quality


def gc_content(sequence):
    """Calculate GC content percentage of a DNA sequence."""
    if len(sequence) == 0:
        return 0.0
    gc_count = sequence.upper().count('G') + sequence.upper().count('C')
    return (gc_count / len(sequence)) * 100


def mean_phred_quality(quality_string):
    """Calculate mean Phred quality score from a quality string."""
    if len(quality_string) == 0:
        return 0.0
    scores = [ord(c) - 33 for c in quality_string]
    return sum(scores) / len(scores)


def main():
    if len(sys.argv) < 3:
        print("Usage: python read_stats.py <input.fastq> <output.csv>")
        sys.exit(1)

    input_fastq = sys.argv[1]
    output_csv = sys.argv[2]

    if not os.path.exists(input_fastq):
        print(f"Error: Input file '{input_fastq}' not found.")
        sys.exit(1)

    os.makedirs(os.path.dirname(output_csv) if os.path.dirname(output_csv) else '.', exist_ok=True)

    print(f"Processing: {input_fastq}")
    
    count = 0
    with open(output_csv, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['read_id', 'gc_content', 'read_length', 'mean_quality'])

        for header, sequence, quality in parse_fastq(input_fastq):
            read_id = header.split()[0].lstrip('@')
            gc = gc_content(sequence)
            length = len(sequence)
            mean_q = mean_phred_quality(quality)

            writer.writerow([read_id, f"{gc:.2f}", length, f"{mean_q:.2f}"])
            count += 1

            if count % 1000 == 0:
                print(f"  Processed {count} reads...")

    print(f"Done! {count} reads processed.")
    print(f"Output saved to: {output_csv}")


if __name__ == "__main__":
    main()
