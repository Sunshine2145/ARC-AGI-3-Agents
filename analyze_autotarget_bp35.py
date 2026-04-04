#!/usr/bin/env python3
"""Analyze AutoTarget agent performance on bp35."""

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

print(f"Total frames: {len(lines)}")

# Parse first frame
first = json.loads(lines[0])
grid0 = first["data"]["frame"][0]

def count_vals(grid):
    counts = {}
    for row in grid:
        for v in row:
            counts[v] = counts.get(v, 0) + 1
    return counts

counts0 = count_vals(grid0)

# Find last valid frame
last_valid = None
for line in reversed(lines):
    try:
        d = json.loads(line)
        if "frame" in d["data"] and d["data"]["frame"]:
            last_valid = d
            break
    except:
        continue

if not last_valid:
    print("No valid last frame")
    exit(1)

grid_last = last_valid["data"]["frame"][0]
counts_last = count_vals(grid_last)

# Compute changes
changes = {}
all_vals = set(counts0.keys()) | set(counts_last.keys())
for v in all_vals:
    delta = counts_last.get(v, 0) - counts0.get(v, 0)
    if delta != 0:
        changes[v] = delta

print("=== Value Changes ===")
for v, d in sorted(changes.items(), key=lambda x: -abs(x[1]))[:10]:
    print(f"  {v}: {counts0.get(v,0)} -> {counts_last.get(v,0)} (Δ{d:+d})")

# Detect which color was targeted
print("\n=== Target Detection ===")

# Method 1: largest absolute decrease
if changes:
    max_decrease = min(changes.items(), key=lambda x: x[1])  # most negative
    print(f"Largest decrease: value {max_decrease[0]} Δ{max_decrease[1]}")
    # Is it value 15 (the actual target from analysis)?
    if 15 in changes:
        print(f"  Value 15 change: Δ{changes[15]}")
    # Check if value 11 changed
    if 11 in changes:
        print(f"  Value 11 (yellow) change: Δ{changes[11]}")

# Check if target was eliminated
if 15 in counts_last and counts_last[15] == 0:
    print("\n[OK] Value 15 eliminated (0 remaining)")
else:
    print(f"\n[FAIL] Value 15 not cleared: {counts_last.get(15, 'absent')} remaining")

# Summary
cleared = (counts_last.get(15, -1) == 0)
print(f"\n=== Result ===")
print(f"Game: bp35")
print(f"Target color: 15 (expected)")
print(f"Cleared: {'YES' if cleared else 'NO'}")
print(f"Total frames: {len(lines)}")
print(f"AgentOps trace: https://app.agentops.ai/sessions?trace_id=...")  # Would parse from output
