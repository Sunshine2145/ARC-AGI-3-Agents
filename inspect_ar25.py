#!/usr/bin/env python3
"""Inspect ar25 recording structure."""

import json

path = 'recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl'

with open(path) as f:
    first_line = f.readline()

data = json.loads(first_line)
print("Top-level keys:", data.keys())
if 'data' in data:
    rec = data['data']
    print("Recording data keys:", rec.keys())
    if 'frame' in rec:
        print("Frame structure: type", type(rec['frame']), "len", len(rec['frame']))
    else:
        print("No 'frame' key. Available fields:", list(rec.keys()))
        # Print first 200 chars of raw data to see structure
        print("\nRaw snippet (first 200 chars of JSON):")
        print(first_line[:200])
