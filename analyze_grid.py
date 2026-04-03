#!/usr/bin/env python3
"""Analyze grid changes to understand agent movement and visibility."""

import json

recording = 'recordings/ls20-9607627b.heuristic.heuristic.1defb409-7c9e-48c2-906f-39b7238a4c1f.recording.jsonl'

with open(recording, 'r') as f:
    lines = f.readlines()

print(f"Total frames: {len(lines)}")

def analyze_frame(frame_data, idx):
    grid = frame_data['frame'][0]  # 60x64
    # Find agent position (value 5)
    agent_positions = []
    for y, row in enumerate(grid):
        for x, val in enumerate(row):
            if val == 5:
                agent_positions.append((y, x))
    # Count values
    values = {}
    for row in grid:
        for val in row:
            values[val] = values.get(val, 0) + 1
    return {
        'idx': idx,
        'agent_positions': agent_positions,
        'agent_count': len(agent_positions),
        'value_counts': values,
        'has_zero': 0 in values,
        'has_three': 3 in values,
    }

for i in [0, 10, 20, 30, 40]:
    if i < len(lines):
        frame = json.loads(lines[i])['data']
        analysis = analyze_frame(frame, i)
        print(f"\n=== Frame {i} ===")
        print(f"Agent count: {analysis['agent_count']}")
        if analysis['agent_positions']:
            print(f"Agent positions (sample): {analysis['agent_positions'][:5]}")
        print(f"Has 0 (target): {analysis['has_zero']}, count: {analysis['value_counts'].get(0,0)}")
        print(f"Has 3: {analysis['has_three']}, count: {analysis['value_counts'].get(3,0)}")
        print(f"Value 4 count (walls): {analysis['value_counts'].get(4,0)}")
        # Check if grid changes
        if i > 0:
            prev = json.loads(lines[i-1])['data']['frame'][0]
            curr = frame['frame'][0]
            changes = sum(1 for y in range(60) for x in range(64) if prev[y][x] != curr[y][x])
            print(f"Pixel changes from prev: {changes}")
