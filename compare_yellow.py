#!/usr/bin/env python3
"""Compare yellow (11) reduction rate between random and heuristic."""

import json
import re

def get_yellow_counts(rec_path, max_frames=None):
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

# Load both recordings
random_counts = get_yellow_counts('recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl')
heuristic_counts = get_yellow_counts('recordings/ls20-9607627b.heuristic.heuristic.1defb409-7c9e-48c2-906f-39b7238a4c1f.recording.jsonl')

print("Frame\tRandom\tHeuristic")
for i in range(max(len(random_counts), len(heuristic_counts))):
    r = random_counts[i] if i < len(random_counts) else '-'
    h = heuristic_counts[i] if i < len(heuristic_counts) else '-'
    print(f"{i}\t{r}\t{h}")

print("\nReduction per 10 frames (avg):")
def avg_reduction(counts, window=10):
    if len(counts) < window:
        return None
    return (counts[0] - counts[window-1]) / window

print(f"Random: {avg_reduction(random_counts, 10):.2f} per frame")
print(f"Heuristic: {avg_reduction(heuristic_counts, 10):.2f} per frame")
