#!/usr/bin/env python3
"""Analyze AutoTarget performance on bp35 to understand why it failed."""

import json
from pathlib import Path

rec_dir = Path("recordings")
rec_files = list(rec_dir.glob("bp35-*.autotarget.*.recording.jsonl"))
if not rec_files:
    print("No AutoTarget recordings for bp35")
    exit(1)

rec = sorted(rec_files, key=lambda x: x.stat().st_mtime)[-1]
print(f"Analyzing: {rec.name}\n")

with open(rec) as f:
    lines = f.readlines()

print(f"Total frames recorded: {len(lines)}")

def count_values(grid):
    """Count occurrences of each value in grid."""
    counts = {}
    for row in grid:
        for v in row:
            counts[v] = counts.get(v, 0) + 1
    return counts

# Parse first frame
first = json.loads(lines[0])
grid0 = first["data"]["frame"][0]
counts0 = count_values(grid0)

print("\n=== Initial value distribution ===")
for val, cnt in sorted(counts0.items()):
    print(f"  {val}: {cnt}")

# Track top values over time
top_vals = sorted(counts0.keys(), key=lambda v: -counts0.get(v, 0))[:8]
print(f"\n=== Tracking top {len(top_vals)} values over frames ===")
print("Frame\t" + "\t".join(str(v) for v in top_vals))

# Sample frames
sample_indices = list(range(0, min(len(lines), 150), 10))
for i in sample_indices:
    try:
        d = json.loads(lines[i])
        if "frame" not in d["data"] or not d["data"]["frame"]:
            continue
        grid = d["data"]["frame"][0]
        counts = count_values(grid)
        row = [str(i)] + [str(counts.get(v, 0)) for v in top_vals]
        print("\t".join(row))
    except Exception as e:
        continue

# Get last valid frame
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

    print("\n=== Final frame value changes ===")
    changes = {}
    all_vals = set(counts0.keys()) | set(counts_last.keys())
    for v in all_vals:
        delta = counts_last.get(v, 0) - counts0.get(v, 0)
        if delta != 0:
            changes[v] = delta

    for v, d in sorted(changes.items(), key=lambda x: -abs(x[1]))[:10]:
        print(f"  {v}: {counts0.get(v,0)} -> {counts_last.get(v,0)} (Δ{d:+d})")

    # What should be the target?
    print("\n=== Target identification ===")
    decreasing = [(v, d) for v, d in changes.items() if d < 0]
    if decreasing:
        decreasing.sort(key=lambda x: abs(x[1]), reverse=True)
        print(f"Largest decrease: value {decreasing[0][0]} Δ{decreasing[0][1]}")
    increasing = [(v, d) for v, d in changes.items() if d > 0]
    if increasing:
        increasing.sort(key=lambda x: x[1], reverse=True)
        print(f"Largest increase: value {increasing[0][0]} Δ{increasing[0][1]}")

    # Compare with target=15
    target_val = 15
    if target_val in counts_last:
        print(f"\nTarget value {target_val}: {counts_last[target_val]} remaining")
    else:
        print(f"\nTarget value {target_val}: eliminated!")

    # Check for value 11 (yellow)
    if 11 in changes:
        print(f"Yellow (11) change: Δ{changes[11]}")
        print(f"  Initial: {counts0.get(11,0)}, Final: {counts_last.get(11,0)}")

    # Check agent value (5)
    if 5 in changes:
        print(f"Agent (5) change: Δ{changes[5]}")
        print(f"  Initial: {counts0.get(5,0)}, Final: {counts_last.get(5,0)}")

else:
    print("No valid last frame found")

print("\n=== Summary ===")
print("The agent should have detected the color that systematically decreases.")
print("Based on previous analysis, bp35 target is value 15 (not yellow).")
print(f"Detected changes show target 15 {'eliminated' if 15 not in counts_last else f'still has {counts_last[15]}' }.")
