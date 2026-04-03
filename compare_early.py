#!/usr/bin/env python3
"""Compare first 10 frames across all agents to detect deterministic patterns."""

import json

agents = {
    'random': 'recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl',
    'heuristic_v1': 'recordings/ls20-9607627b.heuristic.heuristic.1defb409-7c9e-48c2-906f-39b7238a4c1f.recording.jsonl',
    'heuristic_v2': 'recordings/ls20-9607627b.heuristic.heuristic.e01711f4-8b6e-4a07-b6f4-3a799d44feb8.recording.jsonl',
    'heuristic_bfs': 'recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl',
}

def yellow_counts(path, n=15):
    with open(path) as f:
        lines = f.readlines()[:n]
    return [sum(row.count(11) for row in json.loads(l)['data']['frame'][0]) for l in lines]

print("Frame\t" + "\t".join(agents.keys()))
for i in range(15):
    row = [str(i)]
    for name in agents:
        counts = yellow_counts(agents[name], 15)
        row.append(str(counts[i]) if i < len(counts) else "-")
    print("\t".join(row))
