#!/usr/bin/env python3
"""Compare yellow reduction rates across all agents."""

import json
import re

def yellow_counts(rec_path, max_frames=None):
    with open(rec_path) as f:
        lines = f.readlines()
    if max_frames:
        lines = lines[:max_frames]
    counts = []
    for line in lines:
        fdata = json.loads(line)['data']
        grid = fdata['frame'][0]
        count = sum(row.count(11) for row in grid)
        counts.append(count)
    return counts

# Agent recordings (most recent only)
agents = {
    'random': 'recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl',
    'heuristic_v1': 'recordings/ls20-9607627b.heuristic.heuristic.1defb409-7c9e-48c2-906f-39b7238a4c1f.recording.jsonl',
    'heuristic_v2': 'recordings/ls20-9607627b.heuristic.heuristic.e01711f4-8b6e-4a07-b6f4-3a799d44feb8.recording.jsonl',
}

for name, path in agents.items():
    try:
        counts = yellow_counts(path)
        print(f"{name}: frames={len(counts)}, start={counts[0]}, end={counts[-1]}, reduction={counts[0]-counts[-1]}")
    except Exception as e:
        print(f"{name}: error - {e}")

print("\n=== Detailed comparison (first 30 frames) ===")
random_counts = yellow_counts(agents['random'], 30)
heuristic1_counts = yellow_counts(agents['heuristic_v1'], 30)
heuristic2_counts = yellow_counts(agents['heuristic_v2'], 30)

print("Frame\tRandom\tHeuristic1\tHeuristic2")
for i in range(30):
    r = random_counts[i] if i < len(random_counts) else '-'
    h1 = heuristic1_counts[i] if i < len(heuristic1_counts) else '-'
    h2 = heuristic2_counts[i] if i < len(heuristic2_counts) else '-'
    print(f"{i}\t{r}\t{h1}\t{h2}")
