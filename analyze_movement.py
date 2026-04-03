#!/usr/bin/env python3
"""Compare random vs heuristic agent movement."""

import json

def analyze(rec_path, name):
    with open(rec_path) as f:
        lines = f.readlines()
    print(f"\n=== {name} ===")
    print(f"Total frames: {len(lines)}")
    if len(lines) < 2:
        return
    f0 = json.loads(lines[0])['data']['frame'][0]
    if len(lines) > 10:
        f10 = json.loads(lines[10])['data']['frame'][0]
        changes = sum(1 for y in range(60) for x in range(64) if f0[y][x] != f10[y][x])
        print(f"Pixel changes frame0->frame10: {changes}")
    if len(lines) > 20:
        f20 = json.loads(lines[20])['data']['frame'][0]
        changes2 = sum(1 for y in range(60) for x in range(64) if f0[y][x] != f20[y][x])
        print(f"Pixel changes frame0->frame20: {changes2}")

    # Count agent (5) positions
    agent0 = [(y,x) for y,row in enumerate(f0) for x,val in enumerate(row) if val==5]
    print(f"Agent pixels in frame0: {len(agent0)}")
    print(f"Sample positions: {agent0[:5]}")

analyze('recordings/ls20-9607627b.random.80.31afd876-8ac6-45fd-ab93-815cfaf1f6cc.recording.jsonl', 'Random Agent')
analyze('recordings/ls20-9607627b.heuristic.heuristic.1defb409-7c9e-48c2-906f-39b7238a4c1f.recording.jsonl', 'Heuristic Agent')
