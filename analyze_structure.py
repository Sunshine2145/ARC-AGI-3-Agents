#!/usr/bin/env python3
"""Inspect raw frame structure to understand player representation."""

import json

recording = 'recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl'

with open(recording) as f:
    lines = f.readlines()

# Inspect first frame fully
frame0 = json.loads(lines[0])['data']
print("First frame keys:", frame0.keys())
print("State:", frame0['state'])
print("Levels completed:", frame0['levels_completed'])
print("Win levels:", frame0['win_levels'])
print("Available actions:", frame0['available_actions'])
print("Action input:", frame0['action_input'])
print("\nGrid shape: ", len(frame0['frame']), "channels x", len(frame0['frame'][0]), "rows x", len(frame0['frame'][0][0]), "cols")

# Check if there is a separate 'player' field? Not in FrameData.

# Maybe player is a color at a specific location? Let's find all values in a small region where player might be.
print("\nSearching for moving colors across first few frames...")
def count_color(frame, color):
    grid = frame['frame'][0]
    return sum(row.count(color) for row in grid)

colors = [5,8,9,11,12]
for c in colors:
    counts = [count_color(json.loads(line)['data'], c) for line in lines[:10]]
    print(f"Color {c} counts per frame: {counts}")
