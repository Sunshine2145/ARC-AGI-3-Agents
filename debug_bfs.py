#!/usr/bin/env python3
"""Debug BFS agent step-by-step to understand behavior."""

import json

path = 'recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

print(f"Total frames: {len(lines)}")

def yellow_count(grid):
    return sum(row.count(11) for row in grid)

# Print yellow count for every frame
print("\nFrame: yellow_count")
for i, line in enumerate(lines):
    fdata = json.loads(line)['data']
    yc = yellow_count(fdata['frame'][0])
    print(f"{i:3d}: {yc}")

# Check if any frame has yellow count increasing
prev = -1
increases = []
for i, line in enumerate(lines):
    fdata = json.loads(line)['data']
    yc = yellow_count(fdata['frame'][0])
    if yc > prev:
        increases.append((i, prev, yc))
    prev = yc

if increases:
    print("\nWarning: Yellow count increased at:")
    for i, old, new in increases:
        print(f"  Frame {i}: {old} -> {new}")
else:
    print("\nYellow count monotonically decreasing - GOOD")
