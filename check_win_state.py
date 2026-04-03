#!/usr/bin/env python3
"""Check if any frame has state WIN."""

import json

agents = {
    'random': 'recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl',
    'heuristic_v2': 'recordings/ls20-9607627b.heuristic.heuristic.e01711f4-8b6e-4a07-b6f4-3a799d44feb8.recording.jsonl',
    'heuristic_bfs': 'recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl',
}

for name, path in agents.items():
    with open(path) as f:
        lines = f.readlines()
    win_frames = []
    for i, line in enumerate(lines):
        fdata = json.loads(line)['data']
        if fdata['state'] == 'WIN':
            win_frames.append(i)
    if win_frames:
        print(f"{name}: WIN at frames {win_frames}")
    else:
        print(f"{name}: No WIN state (all NOT_FINISHED)")
