#!/usr/bin/env python3
"""Run AutoTarget on bp35 and analyze result."""
import subprocess
import json
import sys
from pathlib import Path

print("[Running] AutoTarget agent on bp35...")
cmd = [sys.executable, "-m", "main", "--agent=autotarget", "--game=bp35"]
# Note: using python -m main since uv may not be in PATH

result = subprocess.run(
    cmd,
    capture_output=True,
    text=True,
    timeout=180,
    encoding='utf-8',
    errors='ignore',
    cwd=str(Path.cwd())
)

# Write raw output to file for later inspection
with open('test_run_output.txt', 'w', encoding='utf-8') as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\nSTDERR:\n")
    f.write(result.stderr)

print("Test completed. Check test_run_output.txt for full output.")

# Check recording
rec_dir = Path("recordings")
recs = list(rec_dir.glob("bp35-*.autotarget.*.recording.jsonl"))
if recs:
    rec = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
    print(f"\nLatest recording: {rec.name}")

    with open(rec, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    print(f"Total frames: {len(lines)}")

    # Analyze target detection in the recording
    def count_vals(grid):
        c = {}
        for row in grid:
            for v in row:
                c[v] = c.get(v, 0) + 1
        return c

    # Color history from first 20 frames
    color_history = []
    for i in range(min(20, len(lines))):
        try:
            d = json.loads(lines[i])
            if "frame" in d["data"] and d["data"]["frame"]:
                color_history.append((i, count_vals(d["data"]["frame"][0])))
        except:
            continue

    if len(color_history) >= 3:
        first = color_history[0][1]
        last = color_history[-1][1]

        net = {}
        all_vals = set(first.keys()) | set(last.keys())
        for v in all_vals:
            net[v] = last.get(v, 0) - first.get(v, 0)

        # Check what changed
        sorted_net = sorted(net.items(), key=lambda x: abs(x[1]), reverse=True)[:5]
        print("\nTop changes in first 20 frames:")
        for v, d in sorted_net:
            print(f"  {v}: Δ{d:+d}")

        # Did agent detect target?
        print("\nChecking for '[AutoTarget] Detected target' in logs...")
        if "[AutoTarget] Detected target" in result.stdout:
            print("Found detection message!")
            # Extract the line
            for line in result.stdout.split('\n'):
                if "[AutoTarget] Detected target" in line:
                    print(f"  {line.strip()}")
                    break
        else:
            print("No detection message found - agent likely failed to detect target.")

        # Check final score
        # Look for final scorecard in output
        if '"score":' in result.stdout or 'score:' in result.stdout:
            print("\nScorecard found in output.")
else:
    print("No recording found - agent may have failed to run")
