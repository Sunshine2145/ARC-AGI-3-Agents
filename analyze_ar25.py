#!/usr/bin/env python3
"""Analyze ar25 game mechanics and compare with ls20."""

import json

rec_ar25 = 'recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl'
rec_ls20 = 'recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl'

def analyze_game(rec_path, name):
    with open(rec_path) as f:
        lines = f.readlines()
    print(f"\n=== {name} ===")
    print(f"Total frames: {len(lines)}")

    # Get yellow counts (11) and other key values per frame
    yellows = []
    agents_vals = []  # track 5 (agent body)
    for line in lines:
        fdata = json.loads(line)['data']
        grid = fdata['frame'][0]
        flat = [v for row in grid for v in row]
        yellows.append(flat.count(11))
        agents_vals.append(flat.count(5))  # agent pixel count

    print(f"Yellow: start={yellows[0]}, end={yellows[-1]}, reduction={yellows[0]-yellows[-1]}")
    print(f"Agent pixel count (value 5): start={agents_vals[0]}, end={agents_vals[-1]}")
    print(f"Agent consistent? {len(set(agents_vals)) == 1}")

    # Check for other dynamic colors
    # Sample first, middle, last frames for full distribution
    for idx in [0, len(lines)//2, -1]:
        if idx < 0:
            idx = len(lines) + idx
        fdata = json.loads(lines[idx])['data']
        grid = fdata['frame'][0]
        counts = {}
        for row in grid:
            for v in row:
                counts[v] = counts.get(v, 0) + 1
        print(f" Frame {idx} value counts: {dict(sorted(counts.items()))}")

    # Check levels_completed
    levels = [json.loads(l)['data']['levels_completed'] for l in lines]
    print(f" Levels completed max: {max(levels)}")
    return yellows

yellows_ar25 = analyze_game(rec_ar25, 'ar25')
yellows_ls20 = analyze_game(rec_ls20, 'ls20')

# Compare reduction rates
print("\n=== Comparison of Yellow Reduction ===")
print("Game  Reduction/Frame (avg over first 30 frames):")
for name, yc in [('ls20', yellows_ls20), ('ar25', yellows_ar25)]:
    if len(yc) >= 30:
        rate = (yc[0] - yc[29]) / 30
        print(f" {name}: {rate:.2f}")
