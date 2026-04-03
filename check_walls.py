#!/usr/bin/env python3
"""Check if wall count changes during yellow elimination."""

import json

path = 'recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

def count_walls(grid):
    return sum(row.count(4) for row in grid)

print("Frame: walls, yellow, agent_y")
for i in [0, 10, 20, 30, 40, 41]:
    fdata = json.loads(lines[i])['data']
    grid = fdata['frame'][0]
    walls = count_walls(grid)
    yellow = sum(row.count(11) for row in grid)
    # find agent y
    for y, row in enumerate(grid):
        if 5 in row:
            agent_y = y
            break
    print(f"{i:3d}: walls={walls:4d}, yellow={yellow:3d}, agent_y={agent_y}")
