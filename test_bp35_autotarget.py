#!/usr/bin/env python3
"""Test bp35 with AutoTarget agent to see if it correctly identifies target color."""

import subprocess
import json
from pathlib import Path

print("Testing bp35 with AutoTarget agent...")
cmd = [
    "uv", "run", "main.py",
    "--agent=autotarget",
    "--game=bp35",
]

result = subprocess.run(
    cmd,
    capture_output=True,
    text=True,
    timeout=120,
    encoding='utf-8',
    errors='ignore'
)

print("STDOUT:")
print(result.stdout)
print("\nSTDERR:")
print(result.stderr)

# Check recording
rec_dir = Path("recordings")
recs = list(rec_dir.glob("bp35-*.autotarget.*.recording.jsonl"))
if recs:
    rec = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
    print(f"\nRecording: {rec.name}")
    with open(rec) as f:
        lines = f.readlines()
    if lines:
        first = json.loads(lines[0])
        grid0 = first["data"]["frame"][0]
        yellow_start = sum(row.count(11) for row in grid0)
        print(f"Initial yellow count: {yellow_start}")
        # Find last valid
        last_valid = None
        for line in reversed(lines):
            try:
                d = json.loads(line)
                if "frame" in d["data"] and d["data"]["frame"]:
                    last_valid = d
                    break
            except:
                continue
        if last_valid:
            grid_last = last_valid["data"]["frame"][0]
            yellow_end = sum(row.count(11) for row in grid_last)
            print(f"Final yellow: {yellow_end}")
            # Also count value 15
            v15_start = sum(row.count(15) for row in grid0)
            v15_end = sum(row.count(15) for row in grid_last)
            print(f"Value 15: {v15_start} -> {v15_end}")
else:
    print("No recording created")
