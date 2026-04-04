#!/usr/bin/env python3
"""Deep dive into ar25 game mechanics to inform algorithm improvements."""
import json
from pathlib import Path
import numpy as np

rec = Path("recordings/ar25-e3c63847.autotarget.autotarget.83facea1-91bb-4d94-9a0d-dcd4f94159ea.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total frames: {len(lines)}")

# Analyze trajectory of values 5 and 11 over time
def get_counts_over_frames(lines, max_frames=None):
    counts = []
    for i, line in enumerate(lines):
        if max_frames and i >= max_frames:
            break
        try:
            d = json.loads(line)
            if "frame" in d["data"] and d["data"]["frame"]:
                grid = np.array(d["data"]["frame"][0])
                unique, counts_np = np.unique(grid, return_counts=True)
                count_dict = {int(v): int(c) for v, c in zip(unique, counts_np)}
                counts.append(count_dict)
        except:
            continue
    return counts

counts_history = get_counts_over_frames(lines, 100)

print(f"Valid frames analyzed: {len(counts_history)}")

# Track values 5 and 11
vals_5 = [c.get(5, 0) for c in counts_history]
vals_11 = [c.get(11, 0) for c in counts_history]

print("\nValue 5 (agent trace) progression:")
print(f"  Start: {vals_5[0]}")
print(f"  End: {vals_5[-1]}")
print(f"  Δ: {vals_5[-1] - vals_5[0]}")

print("\nValue 11 (yellow) progression:")
print(f"  Start: {vals_11[0]}")
print(f"  End: {vals_11[-1]}")
print(f"  Δ: {vals_11[-1] - vals_11[0]}")

# Compute per-frame changes
diffs_5 = [vals_5[i] - vals_5[i-1] for i in range(1, len(vals_5))]
diffs_11 = [vals_11[i] - vals_11[i-1] for i in range(1, len(vals_11))]

print("\nFrame-by-frame changes (first 20):")
print("  Frame   Δ5   Δ11")
for i in range(min(20, len(diffs_5))):
    print(f"  {i+1:3d}: {diffs_5[i]:4d} {diffs_11[i]:4d}")

# Correlation: do they change in opposite directions?
# In ar25, when agent touches yellow, yellow decreases and agent trace (5) increases by same amount
# So diffs_5 should be approximately -diffs_11
coupling = []
for i in range(min(len(diffs_5), len(diffs_11))):
    if diffs_5[i] != 0 or diffs_11[i] != 0:
        coupling.append((diffs_5[i], diffs_11[i]))

print("\nCoupling (Δ5, Δ11) pairs where at least one non-zero:")
for pair in coupling[:15]:
    print(f"  {pair}")

# Check if they are negatively correlated
neg_corr = sum(1 for a,b in coupling if (a > 0 and b < 0) or (a < 0 and b > 0))
total_nonzero = len(coupling)
print(f"\nNegative correlation pairs: {neg_corr}/{total_nonzero}")

# Check monotonicity of each separately
# For value 5: should be mostly increasing
# For value 11: should be mostly decreasing
inc_5 = sum(1 for i in range(1, len(vals_5)) if vals_5[i] > vals_5[i-1])
dec_11 = sum(1 for i in range(1, len(vals_11)) if vals_11[i] < vals_11[i-1])
print(f"\nValue 5 monotonic increases: {inc_5}/{len(vals_5)-1}")
print(f"Value 11 monotonic decreases: {dec_11}/{len(vals_11)-1}")

# Compute initial counts at different frame windows to see if relative separation improves later
print("\nRelative change (Δ/init) over different windows:")
for N in [10, 20, 30, 40, 50, 60]:
    if N >= len(counts_history):
        break
    init_5 = counts_history[0].get(5, 0)
    init_11 = counts_history[0].get(11, 0)
    curr_5 = counts_history[N-1].get(5, 0)
    curr_11 = counts_history[N-1].get(11, 0)
    delta_5 = curr_5 - init_5
    delta_11 = curr_11 - init_11
    rel_5 = abs(delta_5) / init_5 if init_5 else 0
    rel_11 = abs(delta_11) / init_11 if init_11 else 0
    print(f"  N={N:2d}: 5 Δ={delta_5:4d}, rel={rel_5:.3f} | 11 Δ={delta_11:4d}, rel={rel_11:.3f} | Gap={rel_11-rel_5:+.4f}")
