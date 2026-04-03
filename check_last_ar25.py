#!/usr/bin/env python3
"""Check last valid frame in ar25."""

import json

path = 'recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

# Find last frame with valid 'frame' key
for i in range(len(lines)-1, -1, -1):
    fdata = json.loads(lines[i])['data']
    if 'frame' in fdata and fdata['frame']:
        print(f"Last valid frame: {i}")
        grid = fdata['frame'][0]
        flat = [v for row in grid for v in row]
        counts = {}
        for v in flat:
            counts[v] = counts.get(v, 0) + 1
        print("Value counts:", dict(sorted(counts.items())))
        break
