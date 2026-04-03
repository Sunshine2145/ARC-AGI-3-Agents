#!/usr/bin/env python3
"""Check initial maze structure for path to bottom."""

import json

path = 'recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl'
with open(path) as f:
    frame0 = json.loads(f.readline())['data']['frame'][0]

grid = frame0
rows = len(grid)
cols = len(grid[0])
print(f"Grid size: {rows}x{cols}")

# Check if there's any non-wall cell in bottom row (63)
bottom_row = grid[63]
print(f"Bottom row unique values: {set(bottom_row)}")

# Find any non-4 cells on bottom
non_wall_bottom = [(63, x) for x, v in enumerate(bottom_row) if v != 4]
print(f"Non-wall cells on bottom row: {len(non_wall_bottom)}")
if non_wall_bottom:
    print(f"  Positions: {non_wall_bottom[:5]}...")

# Also check row 60-62
for r in [60,61,62]:
    row = grid[r]
    non_wall = sum(1 for v in row if v != 4)
    print(f"Row {r}: non-wall cells = {non_wall}")

# Find agent start position (value 5)
agent_pos = None
for y, row in enumerate(grid):
    for x, v in enumerate(row):
        if v == 5:
            agent_pos = (y, x)
            break
    if agent_pos:
        break

print(f"Agent start: {agent_pos}")

# Quick BFS to see if bottom row reachable avoiding walls
from collections import deque
def bfs_reachable(grid, start, targets):
    rows, cols = len(grid), len(grid[0])
    visited = set()
    queue = deque([start])
    visited.add(start)
    while queue:
        y, x = queue.popleft()
        if (y, x) in targets:
            return True
        for dy, dx in [(-1,0),(1,0),(0,-1),(0,1)]:
            ny, nx = y+dy, x+dx
            if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] != 4 and (ny,nx) not in visited:
                visited.add((ny,nx))
                queue.append((ny,nx))
    return False

targets = set(non_wall_bottom) if non_wall_bottom else set()
reachable = bfs_reachable(grid, agent_pos, targets)
print(f"Bottom row reachable from start: {reachable}")
