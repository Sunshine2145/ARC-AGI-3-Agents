#!/usr/bin/env python3
import json, numpy as np
from pathlib import Path

rec = Path("recordings/ar25-e3c63847.autotarget.autotarget.83facea1-91bb-4d94-9a0d-dcd4f94159ea.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Build time series for values 5 and 11
vals_5 = []
vals_11 = []
for line in lines:
    try:
        d = json.loads(line)
        if "frame" in d["data"] and d["data"]["frame"]:
            grid = np.array(d["data"]["frame"][0])
            unique, counts = np.unique(grid, return_counts=True)
            count_dict = {int(v): int(c) for v, c in zip(unique, counts)}
            vals_5.append(count_dict.get(5, 0))
            vals_11.append(count_dict.get(11, 0))
    except:
        continue

# Compute 1st differences
diffs_5 = np.diff(vals_5)
diffs_11 = np.diff(vals_11)

# Statistics
with open('ar25_variance_analysis.txt', 'w') as out:
    out.write(f"Samples: {len(vals_5)} frames\n\n")
    out.write("Value 5:\n")
    out.write(f"  Mean of diffs: {np.mean(diffs_5):.4f}\n")
    out.write(f"  Std dev of diffs: {np.std(diffs_5):.4f}\n")
    out.write(f"  Variance: {np.var(diffs_5):.4f}\n")
    out.write(f"  Diffs (first 20): {diffs_5[:20]}\n\n")
    out.write("Value 11:\n")
    out.write(f"  Mean of diffs: {np.mean(diffs_11):.4f}\n")
    out.write(f"  Std dev of diffs: {np.std(diffs_11):.4f}\n")
    out.write(f"  Variance: {np.var(diffs_11):.4f}\n")
    out.write(f"  Diffs (first 20): {diffs_11[:20]}\n")

    # Are they constant? Ideally the target (11) decreases by exactly 1 per frame when touched?
    # In ar25, each touch reduces yellow by 1 and adds 1 to agent trace
    # So if touches happen at regular intervals, diffs should be 0 or ±1
    # Let's see distribution of absolute step sizes
    abs_diffs_5 = np.abs(diffs_5)
    abs_diffs_11 = np.abs(diffs_11)
    out.write("\nAbs diff distribution:\n")
    out.write(f"  5 unique steps: {np.unique(abs_diffs_5)}\n")
    out.write(f"  11 unique steps: {np.unique(abs_diffs_11)}\n")

    # Smoothness: small steps are smoother
    smooth_5 = np.mean(abs_diffs_5)
    smooth_11 = np.mean(abs_diffs_11)
    out.write(f"\nMean abs step (smoothness): 5={smooth_5:.3f}, 11={smooth_11:.3f}\n")

print("Wrote ar25_variance_analysis.txt")
