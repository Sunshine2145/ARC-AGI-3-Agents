#!/usr/bin/env python3
"""Check ar25 recording line structure."""

import json

path = 'recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl'

with open(path) as f:
    lines = f.readlines()

print(f"Total lines: {len(lines)}")

for i in [0, 1, 10]:
    if i < len(lines):
        data = json.loads(lines[i])
        print(f"\nLine {i}:")
        print("  Top keys:", data.keys())
        if 'data' in data:
            rec = data['data']
            print("  Rec keys:", rec.keys())
            if 'frame' in rec:
                print("  Frame len:", len(rec['frame']))
            else:
                print("  No frame key!")
                # Show first 150 chars of data JSON
                print("  Data snippet:", json.dumps(rec)[:150])
