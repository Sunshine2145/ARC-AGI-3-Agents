#!/usr/bin/env python3
import subprocess, sys, re
from pathlib import Path

print("Starting bp35 test with adaptive observation...")
cmd = [sys.executable, '-B', 'main.py', '--agent=autotarget', '--game=bp35']

proc = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    bufsize=1,
    universal_newlines=False
)

# Read lines and look for key patterns
adaptive_seen = False
detection_seen = None

for line_bytes in iter(proc.stdout.readline, b''):
    try:
        line = line_bytes.decode('utf-8', errors='replace')
    except:
        line = str(line_bytes)
    
    # Check for adaptive message
    if 'Adaptive: ending observation early' in line:
        adaptive_seen = True
        print(f"[ADAPTIVE] {line.strip()}")
    
    # Check for detection
    if 'Detected target (weighted):' in line:
        detection_seen = line.strip()
        print(f"[DETECTION] {line.strip()}")
    
    # Also print if game ends
    if 'Closed scorecard' in line or 'Finishing:' in line:
        print(f"[END] {line.strip()}")
        # We can continue to read remaining but stop after a few more lines
        break

# Wait for process to finish
try:
    proc.wait(timeout=120)
except:
    proc.kill()

print(f"\nProcess exit code: {proc.returncode}")
print(f"Adaptive observation triggered: {adaptive_seen}")
print(f"Final detection: {detection_seen}")

# Check recording
rec_dir = Path('recordings')
recs = list(rec_dir.glob('bp35-*.autotarget.*.recording.jsonl'))
if recs:
    latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
    print(f"Latest recording: {latest.name}")
