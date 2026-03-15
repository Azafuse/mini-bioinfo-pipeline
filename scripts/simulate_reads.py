#!/usr/bin/env python3
"""
Simulate realistic Nanopore long-read FASTQ data for testing the pipeline.
Generates reads with realistic length distributions, GC content, and quality scores.
"""

import random
import sys
import os

def phred_to_char(score):
    """Convert Phred quality score to ASCII character."""
    return chr(score + 33)

def generate_read(read_id, min_len=500, max_len=50000):
    """Generate a single simulated Nanopore read."""
    # Log-normal-ish distribution for read lengths (typical for Nanopore)
    length = int(random.lognormvariate(8.5, 0.8))  # median ~5000bp
    length = max(min_len, min(length, max_len))
    
    # GC content varies per read (typically 35-65% for most organisms)
    gc_ratio = random.gauss(0.42, 0.06)
    gc_ratio = max(0.2, min(0.7, gc_ratio))
    
    # Generate sequence with target GC content
    seq = []
    for _ in range(length):
        if random.random() < gc_ratio:
            seq.append(random.choice('GC'))
        else:
            seq.append(random.choice('AT'))
    sequence = ''.join(seq)
    
    # Quality scores: Nanopore typically Q7-Q15 mean, with variation
    mean_qual = random.gauss(12, 2.5)  # mean quality for this read
    mean_qual = max(5, min(20, mean_qual))
    qualities = []
    for _ in range(length):
        q = int(random.gauss(mean_qual, 3))
        q = max(2, min(30, q))
        qualities.append(phred_to_char(q))
    quality_string = ''.join(qualities)
    
    header = f"@read_{read_id:06d} runid=simulated_run sampleid=test_sample"
    return f"{header}\n{sequence}\n+\n{quality_string}\n"

def main():
    num_reads = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    output = sys.argv[2] if len(sys.argv) > 2 else "data/sample_reads.fastq"
    
    random.seed(42)
    
    os.makedirs(os.path.dirname(output), exist_ok=True)
    
    print(f"Generating {num_reads} simulated Nanopore reads...")
    with open(output, 'w') as f:
        for i in range(num_reads):
            f.write(generate_read(i))
            if (i + 1) % 1000 == 0:
                print(f"  {i+1}/{num_reads} reads generated")
    
    print(f"Done! Output: {output}")

if __name__ == "__main__":
    main()
