#!/usr/bin/env python3
"""Inspect frame 41 in detail when yellow=0."""

import json

path = 'recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

frame41 = json.loads(lines[41])['data']
grid = frame41['frame'][0]

print(f"Frame 41: state={frame41['state']}, levels_completed={frame41['levels_completed']}")

# Count all values
counts = {}
for row in grid:
    for v in row:
        counts[v] = counts.get(v, 0) + 1

print("Value distribution:")
for v in sorted(counts.keys()):
    print(f"  {v}: {counts[v]}")

# Find agent position
for y, row in enumerate(grid):
    for x, v in enumerate(row):
        if v == 5:
            agent_pos = (y, x)
            break
    if 'agent_pos' in locals():
        break

print(f"Agent position: {agent_pos}")

# Check bottom rows (60-63) for special elements
print("\nBottom rows content:")
for y in range(60, 64):
    row = grid[y]
    unique = set(row)
    print(f"  Row {y}: unique values {unique}")
