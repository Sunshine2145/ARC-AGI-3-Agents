#!/usr/bin/env python3
"""Compare all heuristic versions including BFS."""

import json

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

agents = {
    'random': 'recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl',
    'heuristic_v1': 'recordings/ls20-9607627b.heuristic.heuristic.1defb409-7c9e-48c2-906f-39b7238a4c1f.recording.jsonl',
    'heuristic_v2': 'recordings/ls20-9607627b.heuristic.heuristic.e01711f4-8b6e-4a07-b6f4-3a799d44feb8.recording.jsonl',
    'heuristic_bfs': 'recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl',
}

print("=== Agent Performance Summary ===")
for name, path in agents.items():
    try:
        counts = yellow_counts(path)
        start = counts[0]
        end = counts[-1]
        reduction = start - end
        frames = len(counts)
        reduction_per_frame = reduction / frames if frames > 0 else 0
        print(f"{name:20s} frames={len(counts):3d}, yellow: {start:3d}->{end:3d}, reduction={reduction:3d} ({reduction_per_frame:.2f}/frame)")
    except Exception as e:
        print(f"{name}: error - {e}")

print("\n=== Comparison up to 40 frames ===")
counts_dict = {}
for name, path in agents.items():
    try:
        counts = yellow_counts(path, 40)
        counts_dict[name] = counts
    except:
        counts_dict[name] = []

print("Frame\t" + "\t".join(agents.keys()))
for i in range(40):
    row = [str(i)]
    for name in agents.keys():
        if i < len(counts_dict[name]):
            row.append(str(counts_dict[name][i]))
        else:
            row.append("-")
    print("\t".join(row))
