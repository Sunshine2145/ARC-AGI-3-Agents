#!/usr/bin/env python3
"""Check ar25 frame content in detail."""

import json

path = 'recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

print(f"Total frames: {len(lines)}")

# Inspect first frame
f0 = json.loads(lines[0])['data']
print("Frame 0 keys:", f0.keys())
print("Frame type:", type(f0['frame']))
print("Frame len:", len(f0['frame']))
if len(f0['frame']) > 0:
    print("First channel type:", type(f0['frame'][0]))
    print("First channel shape:", len(f0['frame'][0]), "x", len(f0['frame'][0][0]) if f0['frame'][0] else 0)
    # Try to compute yellow count
    grid = f0['frame'][0]
    yellow_count = sum(row.count(11) for row in grid)
    print("Yellow count (11):", yellow_count)
    # Show unique values
    vals = {}
    for row in grid:
        for v in row:
            vals[v] = vals.get(v, 0) + 1
    print("Value distribution:", dict(sorted(vals.items())))
