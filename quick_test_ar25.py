#!/usr/bin/env python3
import sys, subprocess, json, time
from pathlib import Path

game = "ar25"
print(f"Testing {game} with AutoTarget...")

cmd = [sys.executable, "-m", "main", "--agent=autotarget", f"--game={game}"]
proc = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    bufsize=1,
    universal_newlines=True,
    encoding='utf-8',
    errors='replace',
)

detections = []
for line in iter(proc.stdout.readline, ''):
    if "[AutoTarget] Detected target" in line:
        detections.append(line.strip())
        print(f"DETECTED: {line.strip()}")
    # Also print progress lines
    if "ACTION" in line or "Color analysis" in line:
        print(line.rstrip())

proc.wait(timeout=180)
print(f"\nExit code: {proc.returncode}")

# Check recording
rec_dir = Path("recordings")
recs = list(rec_dir.glob(f"{game}-*.autotarget.*.recording.jsonl"))
if recs:
    latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
    print(f"\nRecording: {latest.name}")
    # Quick analysis
    with open(latest, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    print(f"Frames: {len(lines)}")
    if lines:
        first = json.loads(lines[0])
        grid0 = first["data"]["frame"][0]
        count0_15 = sum(row.count(15) for row in grid0)
        # last valid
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
            count_last_15 = sum(row.count(15) for row in grid_last)
            print(f"Value 15: {count0_15} -> {count_last_15}")
else:
    print("No recording found")
