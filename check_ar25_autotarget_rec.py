#!/usr/bin/env python3
import json
from pathlib import Path

rec = Path("recordings/ar25-e3c63847.autotarget.autotarget.83facea1-91bb-4d94-9a0d-dcd4f94159ea.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Recording: {len(lines)} frames")

# Check last valid frame to see what happened to target 11
def count_vals(grid):
    c = {}
    for row in grid:
        for v in row:
            c[v] = c.get(v, 0) + 1
    return c

first = json.loads(lines[0])
grid0 = first["data"]["frame"][0]
counts0 = count_vals(grid0)

last = None
for line in reversed(lines):
    try:
        d = json.loads(line)
        if "frame" in d["data"] and d["data"]["frame"]:
            last = d
            break
    except:
        continue

if last:
    grid_last = last["data"]["frame"][0]
    counts_last = count_vals(grid_last)

    print("\nInitial counts (top):")
    for v, c in sorted(counts0.items(), key=lambda x: -x[1])[:8]:
        print(f"  {v}: {c}")
    print("\nFinal counts (top):")
    for v, c in sorted(counts_last.items(), key=lambda x: -x[1])[:8]:
        print(f"  {v}: {c}")

    print("\nValue 11 change: {} → {} (Δ{})".format(
        counts0.get(11,0), counts_last.get(11,0), counts_last.get(11,0)-counts0.get(11,0)
    ))
    print("Value 5 change: {} → {} (Δ{})".format(
        counts0.get(5,0), counts_last.get(5,0), counts_last.get(5,0)-counts0.get(5,0)
    ))

# Now simulate detection with first 30 frames
N = min(30, len(lines))
hist = []
for i in range(N):
    d = json.loads(lines[i])
    if "frame" in d["data"] and d["data"]["frame"]:
        hist.append((i, count_vals(d["data"]["frame"][0])))

first_h = hist[0][1]
last_h = hist[-1][1]
all_vals = set(first_h.keys()) | set(last_h.keys())
net = {v: last_h.get(v,0)-first_h.get(v,0) for v in all_vals}
dir_scores = {}
for v in all_vals:
    vals = [h[1].get(v,0) for h in hist]
    dec = sum(1 for i in range(1,len(vals)) if vals[i] < vals[i-1])
    inc = sum(1 for i in range(1,len(vals)) if vals[i] > vals[i-1])
    dir_scores[v] = {'dec_ratio': dec/(len(vals)-1), 'inc_ratio': inc/(len(vals)-1), 'net': net[v], 'init': first_h.get(v,0)}

candidates = []
for v, s in dir_scores.items():
    if abs(s['net']) < 2: continue
    trend = max(s['dec_ratio'], s['inc_ratio'])
    if trend >= 0.6:
        candidates.append((v, trend, s['net'], s['init']))

if candidates:
    import math
    scored = []
    for v, trend, change, init in candidates:
        rel = abs(change) / max(init, 1)
        rel = min(rel, 1.0)
        score = 0.5*trend + 0.5*rel
        scored.append((v, score, trend, change, rel))
    scored.sort(key=lambda x: x[1], reverse=True)
    print("\nDetection simulation (first {} frames):".format(N))
    for v, score, trend, change, rel in scored[:3]:
        print(f"  {v}: score={score:.3f}, trend={trend:.2f}, Δ{change:+d}, rel={rel:.3f}, init={dir_scores[v]['init']}")
    print(f"DETECTED: {scored[0][0]}")
    print(f"EXPECTED: 11")
    if scored[0][0] == 11:
        print("[OK] Correct detection!")
    else:
        print("[FAIL] Wrong detection")
else:
    print("No candidates")
