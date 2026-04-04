#!/usr/bin/env python3
"""Run main.py with autotarget on bp35 and capture results without console encoding issues."""

import subprocess
import sys
import json
from pathlib import Path
from datetime import datetime

print(f"[{datetime.now()}] Starting AutoTarget test on bp35...")

cmd = [
    sys.executable, "-m", "main",
    "--agent=autotarget",
    "--game=bp35"
]

# Run with suppressed console output encoding issues by capturing raw bytes
proc = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    cwd=str(Path.cwd()),
    env={**subprocess.os.environ, "PYTHONIOENCODING": "utf-8"}
)

# Wait for completion (max 3 minutes)
try:
    stdout_bytes, _ = proc.communicate(timeout=180)
    stdout = stdout_bytes.decode('utf-8', errors='replace')
except subprocess.TimeoutExpired:
    proc.kill()
    stdout_bytes, _ = proc.communicate()
    stdout = stdout_bytes.decode('utf-8', errors='replace')
    print("TIMEOUT: Agent took too long")
    sys.exit(1)

# Save raw output
with open('logs_autotarget_run.txt', 'w', encoding='utf-8') as f:
    f.write(stdout)

print(f"Completed. Exit code: {proc.returncode}")
print("Output saved to logs_autotarget_run.txt")

# Parse scorecard
score = None
card_id = None
levels_completed = None

for line in stdout.split('\n'):
    if '"score":' in line or re.match(r'^\s*"score":\s*(\d+)', line.strip()):
        try:
            # Try to parse as JSON
            data = json.loads(line)
            if isinstance(data, dict) and 'score' in data:
                score = data['score']
                card_id = data.get('card_id')
                levels_completed = data.get('total_levels_completed')
                break
        except:
            pass
    if 'score:' in line and 'SCORECARD' in stdout[stdout.index(line)-200:stdout.index(line)]:
        # Try to extract from log line
        import re
        m = re.search(r'score[^0-9]*([0-9.]+)', line)
        if m:
            score = float(m.group(1))

print(f"\nExtracted score: {score}")
print(f"Card ID: {card_id}")
print(f"Levels completed: {levels_completed}")

# Check if target detection message appears
if "[AutoTarget] Detected target" in stdout:
    print("\n✅ Target detection occurred!")
    for line in stdout.split('\n'):
        if "[AutoTarget] Detected target" in line:
            print(f"   {line.strip()}")
else:
    print("\n❌ No target detection message found")
