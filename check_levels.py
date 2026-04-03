#!/usr/bin/env python3
"""Track levels_completed across frames for all agents."""

import json

agents = {
    'random': 'recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl',
    'heuristic_v1': 'recordings/ls20-9607627b.heuristic.heuristic.1defb409-7c9e-48c2-906f-39b7238a4c1f.recording.jsonl',
    'heuristic_v2': 'recordings/ls20-9607627b.heuristic.heuristic.e01711f4-8b6e-4a07-b6f4-3a799d44feb8.recording.jsonl',
}

for name, path in agents.items():
    with open(path) as f:
        lines = f.readlines()
    levels = [json.loads(line)['data']['levels_completed'] for line in lines]
    max_level = max(levels)
    final = levels[-1]
    print(f"{name}: max_levels_completed={max_level}, final={final}, frames={len(lines)}")
    if max_level > 0:
        # When first achieved?
        for i, l in enumerate(levels):
            if l > 0:
                print(f"  First reached at frame {i}")
                break
