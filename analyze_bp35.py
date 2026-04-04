#!/usr/bin/env python3
"""Analyze bp35 game: what's the objective if not yellow?"""

import json
from pathlib import Path

rec_dir = Path("recordings")
bp35_recs = sorted(rec_dir.glob("bp35-*.recording.jsonl"), key=lambda x: x.stat().st_mtime)
if not bp35_recs:
    print("No bp35 recordings")
    exit(1)

rec = bp35_recs[-1]
print(f"Analyzing: {rec.name}")

with open(rec) as f:
    lines = f.readlines()

print(f"Total frames: {len(lines)}")

# Get first frame
first = json.loads(lines[0])
grid0 = first["data"]["frame"][0]

def count_values(grid):
    counts = {}
    for row in grid:
        for v in row:
            counts[v] = counts.get(v, 0) + 1
    return counts

counts0 = count_values(grid0)
print("\nInitial value distribution:")
for val, cnt in sorted(counts0.items()):
    print(f"  {val}: {cnt}")

# Track changes of top values across frames
top_vals = sorted(counts0.keys(), key=lambda v: -counts0[v])[:6]
print("\nTracking top values over time:")
print("Frame\t" + "\t".join(str(v) for v in top_vals))

# Sample every 10 frames
sample_indices = list(range(0, min(len(lines), 100), 10))
for i in sample_indices:
    try:
        d = json.loads(lines[i])
        if "frame" not in d["data"] or not d["data"]["frame"]:
            continue
        grid = d["data"]["frame"][0]
        counts = count_values(grid)
        row = [str(i)] + [str(counts.get(v, 0)) for v in top_vals]
        print("\t".join(row))
    except:
        continue

# Check last valid frame
last_valid = None
for line in reversed(lines):
    try:
        d = json.loads(line)
        if "frame" in d["data"] and d["data"]["frame"]:
            last_valid = d
            break
    except:
        continue

if last_valid:
    grid_last = last_valid["data"]["frame"][0]
    counts_last = count_values(grid_last)
    print("\nFinal frame value distribution (selected):")
    for val in top_vals:
        delta = counts_last.get(val, 0) - counts0.get(val, 0)
        print(f"  {val}: {counts0.get(val,0)} -> {counts_last.get(val,0)} (Δ{delta})")

    # Identify which value changed most
    changes = {}
    for v in set(counts0.keys()) | set(counts_last.keys()):
        changes[v] = counts_last.get(v,0) - counts0.get(v,0)
    max_change = max(changes.items(), key=lambda x: abs(x[1]))
    print(f"\nLargest change: value {max_change[0]} Δ{max_change[1]}")
    if 11 in changes:
        print(f"Yellow (11) change: Δ{changes[11]}")
else:
    print("No valid last frame")
