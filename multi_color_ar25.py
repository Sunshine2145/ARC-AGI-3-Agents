#!/usr/bin/env python3
"""Track multiple color counts in ar25 to see what's dynamic."""

import json

path = 'recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

# Track colors of interest: 5,9,10,11,12?
counts = {5: [], 9: [], 10: [], 11: [], 12: []}

for line in lines:
    fdata = json.loads(line)['data']
    if 'frame' not in fdata or not fdata['frame']:
        # Skip or use zeros
        for c in counts.keys():
            counts[c].append(0)
        continue
    grid = fdata['frame'][0]
    flat = [v for row in grid for v in row]
    for c in counts.keys():
        counts[c].append(flat.count(c))

print("Frame\t" + "\t".join(str(c) for c in counts.keys()))
for i in range(min(20, len(lines))):
    row = [str(i)] + [str(counts[c][i]) for c in counts.keys()]
    print("\t".join(row))

print("\nFirst 10 frames delta per color:")
for c in counts.keys():
    delta = counts[c][10] - counts[c][0] if len(counts[c]) > 10 else 0
    print(f" Color {c}: {delta}")

# Check final frame status
if counts[11]:
    final_yellow = counts[11][-1]
    final_black = counts[5][-1]
    total_frames = len(counts[11])
    print(f"\nFinal frame ({total_frames-1}): yellow={final_yellow}, black={final_black}")
    if final_yellow == 0:
        print("  -> All yellow collected!")
        # Check if black has increased by exactly initial yellow amount
        total_gain = final_black - counts[5][0]
        print(f"  Total black gain: {total_gain} (should equal initial yellow {counts[11][0]})")
