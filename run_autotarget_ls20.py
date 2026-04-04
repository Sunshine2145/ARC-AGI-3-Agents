#!/usr/bin/env python3
import subprocess, sys, time
from pathlib import Path

cmd = [sys.executable, "-m", "main", "--agent=autotarget", "--game=ls20"]
print(f"Running AutoTarget on ls20 at {time.strftime('%H:%M:%S')}")

proc = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    encoding='utf-8',
    errors='replace',
    bufsize=1,
    universal_newlines=True,
)

# Wait for completion (max 2 min)
try:
    for line in iter(proc.stdout.readline, ''):
        if line:
            print(line.rstrip())
    proc.wait(timeout=120)
except:
    proc.kill()
    proc.wait()

print(f"Exit code: {proc.returncode}")

# List latest recording
rec_dir = Path("recordings")
if rec_dir.exists():
    recs = list(rec_dir.glob("ls20-*.autotarget.*.recording.jsonl"))
    if recs:
        latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
        print(f"\nLatest autotarget recording for ls20: {latest.name}")
    else:
        print("No autotarget recording for ls20 found")
