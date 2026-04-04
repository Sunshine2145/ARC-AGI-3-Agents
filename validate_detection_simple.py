#!/usr/bin/env python3
import json
from pathlib import Path
import math

rec_path = Path("recordings/bp35-0a0ad940.autotarget.autotarget.d8623422-0ce6-493e-9ac4-ea69e6c8ab72.recording.jsonl")
with open(rec_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def count_vals(grid):
    c = {}
    for row in grid:
        for v in row:
            c[v] = c.get(v, 0) + 1
    return c

# Use first 30 frames for robust detection
hist = []
for i in range(min(30, len(lines))):
    d = json.loads(lines[i])
    if "frame" in d["data"] and d["data"]["frame"]:
        hist.append((i, count_vals(d["data"]["frame"][0])))

first = hist[0][1]
last = hist[-1][1]
all_vals = set(first.keys()) | set(last.keys())
net = {v: last.get(v,0) - first.get(v,0) for v in all_vals}

dir_scores = {}
for v in all_vals:
    vals = [h[1].get(v, 0) for h in hist]
    dec = sum(1 for i in range(1, len(vals)) if vals[i] < vals[i-1])
    inc = sum(1 for i in range(1, len(vals)) if vals[i] > vals[i-1])
    dir_scores[v] = {
        'dec_ratio': dec/(len(vals)-1),
        'inc_ratio': inc/(len(vals)-1),
        'net': net[v],
        'final': last.get(v,0),
        'init': first.get(v,0)
    }

# Weighted algorithm
candidates = []
for v, s in dir_scores.items():
    if abs(s['net']) < 2:
        continue
    trend = max(s['dec_ratio'], s['inc_ratio'])
    if trend >= 0.6:
        candidates.append((v, trend, s['net']))

result = None
if candidates:
    scored = []
    for v, trend, change in candidates:
        magnitude = math.log(max(1, abs(change)))
        score = 0.4 * trend + 0.6 * (magnitude / 10)
        scored.append((v, score, trend, change))
    scored.sort(key=lambda x: x[1], reverse=True)
    result = scored[0][0]

    # Write details to file
    with open('validation_output.txt', 'w', encoding='utf-8') as out:
        out.write(f"Detected target: {result}\n")
        out.write(f"Expected: 15\n")
        out.write(f"Success: {result == 15}\n\n")
        out.write("Candidate scoring:\n")
        for v, score, trend, change in scored[:8]:
            out.write(f"  {v}: score={score:.3f}, trend={trend:.2f}, Δ{change:+d}\n")
        out.write("\nAll changed values:\n")
        for v, d in sorted(net.items(), key=lambda x: abs(x[1]), reverse=True)[:10]:
            s = dir_scores[v]
            out.write(f"  {v}: Δ{d:+d}, init={s['init']}, final={s['final']}, dec_ratio={s['dec_ratio']:.2f}, inc_ratio={s['inc_ratio']:.2f}\n")
else:
    with open('validation_output.txt', 'w', encoding='utf-8') as out:
        out.write("No candidates found\n")
        result = None

# Also print to stdout for capture
print(f"DETECTED:{result}")
print(f"EXPECTED:15")
print(f"SUCCESS:{result == 15}")
