#!/usr/bin/env python3
import json
from pathlib import Path

rec = Path("recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a4-...")  # fix name
# Actually use exact name
rec = Path("recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()
print(f"Total frames in recording: {len(lines)}")
# Count frames with valid grid
valid = 0
for line in lines:
    try:
        d = json.loads(line)
        if "frame" in d["data"] and d["data"]["frame"]:
            valid += 1
    except:
        continue
print(f"Valid frames with grid: {valid}")
