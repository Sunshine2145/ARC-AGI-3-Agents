#!/usr/bin/env python3
"""Locate value 15 in bp35 to understand objective."""

import json
from pathlib import Path
import numpy as np

rec_dir = Path("recordings")
bp35_recs = list(rec_dir.glob("bp35-*.recording.jsonl"))
if not bp35_recs:
    print("No bp35 recordings")
    exit(1)

rec = sorted(bp35_recs, key=lambda x: x.stat().st_mtime)[-1]
with open(rec) as f:
    lines = f.readlines()

# First and last frame
first = json.loads(lines[0])
grid0 = np.array(first["data"]["frame"][0])

# Find positions of value 15
pos15 = np.where(grid0 == 15)
print(f"Initial value 15 count: {len(pos15[0])}")
if len(pos15[0]) > 0:
    print("Positions (row, col):")
    for y, x in zip(pos15[0][:10], pos15[1][:10]):  # show first 10
        print(f"  ({y}, {x})")
    if len(pos15[0]) > 10:
        print(f"  ... and {len(pos15[0])-10} more")

# Check last frame
last_valid = None
for line in reversed(lines):
    d = json.loads(line)
    if "frame" in d["data"] and d["data"]["frame"]:
        last_valid = d
        break

if last_valid:
    grid_last = np.array(last_valid["data"]["frame"][0])
    pos15_last = np.where(grid_last == 15)
    print(f"\nFinal value 15 count: {len(pos15_last[0])}")
    print(f"Value 15 net change: {len(pos15_last[0]) - len(pos15[0])}")

# Show summary of all unique values in first frame
unique, counts = np.unique(grid0, return_counts=True)
print("\nAll values (first frame):")
for v, c in zip(unique, counts):
    print(f"  {v}: {c}")
