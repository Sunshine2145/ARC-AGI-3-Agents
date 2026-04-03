#!/usr/bin/env python3
"""Track yellow pixel positions across frames to infer player/goal dynamics."""

import json

recording = 'recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl'

with open(recording) as f:
    lines = f.readlines()

def yellow_positions(frame):
    grid = frame['frame'][0]
    return [(y, x) for y, row in enumerate(grid) for x, val in enumerate(row) if val == 11]

print("Yellow count per frame:")
for i, line in enumerate(lines[:15]):
    fdata = json.loads(line)['data']
    yellows = yellow_positions(fdata)
    print(f"Frame {i}: count={len(yellows)}")
    if i < 3:
        # Show sample positions
        print(f"  Sample: {yellows[:5]}")

# Check if positions shift systematically
print("\nComparing positions frame 0 vs 5:")
f0 = yellow_positions(json.loads(lines[0])['data'])
f5 = yellow_positions(json.loads(lines[5])['data'])
print(f"Frame0 yellow: {len(f0)} at rows {sorted(set(y for y,x in f0))}")
print(f"Frame5 yellow: {len(f5)} at rows {sorted(set(y for y,x in f5))}")

# Compute set difference to see which yellows disappeared
f0_set = set(f0)
f5_set = set(f5)
removed = f0_set - f5_set
added = f5_set - f0_set
print(f"Removed positions: {removed}")
print(f"Added positions: {added}")
