#!/usr/bin/env python3
"""Inspect frames around yellow=0 to understand win condition."""

import json

path = 'recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

def analyze_frame(frame_data, idx):
    grid = frame_data['frame'][0]
    # Check for pink (maybe 13?) or special patterns
    values = {}
    for row in grid:
        for v in row:
            values[v] = values.get(v, 0) + 1
    agent_pos = None
    for y, row in enumerate(grid):
        for x, v in enumerate(row):
            if v == 5:  # agent
                agent_pos = (y, x)
                break
        if agent_pos:
            break
    return {
        'idx': idx,
        'agent_pos': agent_pos,
        'values': values,
        'yellow': values.get(11, 0),
        'pink': values.get(13, 0),  # possible door color
        'blue': values.get(9, 0),
        'orange': values.get(12, 0),
    }

for i in [38, 39, 40, 41, 42, 43]:
    frame = json.loads(lines[i])['data']
    info = analyze_frame(frame, i)
    print(f"\n=== Frame {i} ===")
    print(f"Agent pos: {info['agent_pos']}")
    print(f"Yellow: {info['yellow']}, Pink: {info['pink']}, Blue: {info['blue']}, Orange: {info['orange']}")
    # Check bottom rows for special area
    if info['agent_pos']:
        ay, ax = info['agent_pos']
        if ay >= 55:
            print(f"  Agent near bottom (row {ay})")
