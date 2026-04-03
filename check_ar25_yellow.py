#!/usr/bin/env python3
"""Check yellow reduction pattern in ar25."""

import json

path = 'recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

def yellow_count(line):
    fdata = json.loads(line)['data']
    if 'frame' not in fdata or not fdata['frame']:
        return None  # missing frame
    grid = fdata['frame'][0]
    return sum(row.count(11) for row in grid)

yellows = [yellow_count(line) for line in lines]

print("Frame : yellow")
for i, y in enumerate(yellows[:20]):
    print(f"{i:5d} : {y}")

# Check reduction per frame in early stage
if len(yellows) >= 10:
    early_rate = (yellows[0] - yellows[9]) / 10
    print(f"\nEarly reduction rate (0-9): {early_rate:.2f}/frame")
    # Check if monotonic decreasing (skip None)
    valid = [y for y in yellows if y is not None]
    decreases = sum(1 for i in range(1, len(valid)) if valid[i] < valid[i-1])
    increases = sum(1 for i in range(1, len(valid)) if valid[i] > valid[i-1])
    print(f"Decreases: {decreases}, Increases: {increases} (should be mostly decreases)")
