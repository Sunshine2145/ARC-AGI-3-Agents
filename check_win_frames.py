#!/usr/bin/env python3
"""Find when levels_completed peaked in BFS agent."""

import json

path = 'recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

levels = []
for i, line in enumerate(lines):
    fdata = json.loads(line)['data']
    levels.append(fdata['levels_completed'])

max_level = max(levels)
max_frames = [i for i, l in enumerate(levels) if l == max_level]

print(f"Max levels_completed: {max_level}")
print(f"Achieved at frames: {max_frames}")

# Check yellow counts at those frames
for frame in max_frames:
    fdata = json.loads(lines[frame])['data']
    yellow = sum(row.count(11) for row in fdata['frame'][0])
    state = fdata['state']
    print(f"  Frame {frame}: state={state}, yellow={yellow}")
