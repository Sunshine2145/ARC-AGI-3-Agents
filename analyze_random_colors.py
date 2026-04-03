#!/usr/bin/env python3
"""Check color dynamics in random agent."""

import json

recording = 'recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl'

with open(recording) as f:
    lines = f.readlines()

print(f"Total frames: {len(lines)}")

def count_color(frame, color):
    grid = frame['frame'][0]
    return sum(row.count(color) for row in grid)

colors = [5,8,9,11,12]
for c in colors:
    counts = [count_color(json.loads(line)['data'], c) for line in lines[:15]]
    print(f"Color {c}: {counts[:10]}")
