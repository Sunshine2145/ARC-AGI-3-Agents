#!/usr/bin/env python3
"""Find which pixels change between frames to identify agent movement."""

import json

path = 'recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

frame0 = json.loads(lines[0])['data']['frame'][0]
frame1 = json.loads(lines[1])['data']['frame'][0]

rows = len(frame0)
cols = len(frame0[0])

changes = []
for y in range(rows):
    for x in range(cols):
        if frame0[y][x] != frame1[y][x]:
            changes.append(((y, x), frame0[y][x], frame1[y][x]))

print(f"Total changed cells: {len(changes)}")
print("First 20 changes (y,x): old -> new")
for (y,x), old, new in changes[:20]:
    print(f"  ({y},{x}): {old} -> {new}")

# Group changes by value
from collections import defaultdict
by_old = defaultdict(int)
by_new = defaultdict(int)
for (y,x), old, new in changes:
    by_old[old] += 1
    by_new[new] += 1

print("\nOld values that changed:")
for v, cnt in sorted(by_old.items()):
    print(f"  {v}: {cnt}")
print("New values that appeared:")
for v, cnt in sorted(by_new.items()):
    print(f"  {v}: {cnt}")
