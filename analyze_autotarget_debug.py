#!/usr/bin/env python3
"""Analyze AutoTarget failure on bp35."""
import json
from pathlib import Path

rec_dir = Path("recordings")
rec_files = list(rec_dir.glob("bp35-*.autotarget.*.recording.jsonl"))
if not rec_files:
    print("ERROR: No AutoTarget recordings")
    exit(1)

rec = sorted(rec_files, key=lambda x: x.stat().st_mtime)[-1]
print(f"[Analyzing] {rec.name}")

with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"[INFO] Total frames: {len(lines)}")

def count_vals(grid):
    counts = {}
    for row in grid:
        for v in row:
            counts[v] = counts.get(v, 0) + 1
    return counts

# First frame
first = json.loads(lines[0])
grid0 = first["data"]["frame"][0]
counts0 = count_vals(grid0)

print("\n[Initial distribution]")
for val in sorted(counts0.keys()):
    print(f"  {val}: {counts0[val]}")

# Last valid frame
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
    print("ERROR: No valid last frame")
    exit(1)

grid_last = last_valid["data"]["frame"][0]
counts_last = count_vals(grid_last)

print("\n[Changes]")
changes = {}
all_vals = set(counts0.keys()) | set(counts_last.keys())
for v in all_vals:
    delta = counts_last.get(v, 0) - counts0.get(v, 0)
    if delta != 0:
        changes[v] = delta

# Show top changes by absolute magnitude
sorted_changes = sorted(changes.items(), key=lambda x: abs(x[1]), reverse=True)
for v, d in sorted_changes[:10]:
    print(f"  {v}: {counts0.get(v,0)} -> {counts_last.get(v,0)} (Δ{d:+d})")

print("\n[Target detection]")
# What is the actual target? Value 15 according to analysis
target = 15
if target in changes:
    print(f"Target {target} change: Δ{changes[target]}")
    print(f"  Remaining: {counts_last.get(target, 0)}")
else:
    print(f"Target {target} not in changes (no change or absent)")

print("\n[Yellow check]")
if 11 in changes:
    print(f"Yellow (11) change: Δ{changes[11]}")
    print(f"  Initial: {counts0.get(11,0)}, Final: {counts_last.get(11,0)}")
else:
    print("Yellow (11) no change")

print("\n[Conclusion]")
max_decrease_val, max_decrease = min(changes.items(), key=lambda x: x[1]) if changes else (None, 0)
print(f"Largest decrease: {max_decrease_val} Δ{max_decrease}" if max_decrease_val else "No changes")
print(f"Expected target {target}: {'ELIMINATED' if counts_last.get(target,0)==0 else f'Still has {counts_last[target]}'}")
print(f"AutoTarget should have detected {max_decrease_val if max_decrease_val else 'nothing'} but fallback is yellow 11")
