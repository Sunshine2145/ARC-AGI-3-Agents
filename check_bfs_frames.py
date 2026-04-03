#!/usr/bin/env python3
"""Check BFS agent final state."""

import json

path = 'recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl'
with open(path) as f:
    lines = f.readlines()

print(f"BFS agent total frames: {len(lines)}")

last = json.loads(lines[-1])['data']
print(f"Final state: {last['state']}, levels_completed: {last['levels_completed']}")
print(f"Final yellow count:", sum(row.count(11) for row in last['frame'][0]))

# Check if any frame had levels_completed > 0
levels = [json.loads(l)['data']['levels_completed'] for l in lines]
if max(levels) > 0:
    print(f"Max levels_completed: {max(levels)} at frame {levels.index(max(levels))}")
else:
    print("No levels completed.")

# Compare yellow counts at selected frames
print("\nYellow counts at key frames:")
for i in [0, 30, 50, 70, -1]:
    if i < 0:
        i = len(lines) + i
    if i < len(lines):
        fdata = json.loads(lines[i])['data']
        yellow = sum(row.count(11) for row in fdata['frame'][0])
        print(f"  Frame {i}: {yellow} yellows")
