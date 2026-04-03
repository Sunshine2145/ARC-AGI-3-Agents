#!/usr/bin/env python3
"""Check for player colors (9=blue, 12=orange) in grid."""

import json

recording = 'recordings/ls20-9607627b.heuristic.heuristic.1defb409-7c9e-48c2-906f-39b7238a4c1f.recording.jsonl'

with open(recording) as f:
    lines = f.readlines()

frame = json.loads(lines[0])['data']['frame'][0]
values = {}
for row in frame:
    for val in row:
        values[val] = values.get(val, 0) + 1

print("Value distribution in frame 0:")
for val in sorted(values.keys()):
    print(f"  {val}: {values[val]}")

# Check frames for blue/orange presence
has_blue = 9 in values
has_orange = 12 in values
print(f"\nHas blue (9): {has_blue}, count: {values.get(9,0)}")
print(f"Has orange (12): {has_orange}, count: {values.get(12,0)}")

# Check if any frame has blue/orange that appear/disappear
print("\nScanning for blue/orange across frames...")
for i, line in enumerate(lines):
    fdata = json.loads(line)['data']['frame'][0]
    flat = [v for row in fdata for v in row]
    if 9 in flat or 12 in flat:
        print(f"Frame {i}: blue={flat.count(9)}, orange={flat.count(12)}")
