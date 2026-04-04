#!/usr/bin/env python3
"""Test adaptive observation on ar25 recording."""
import json
from pathlib import Path
import re

rec = Path("recordings/ar25-e3c63847.autotarget.autotarget.83facea1-91bb-4d94-9a0d-dcd4f94159ea.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def count_vals(grid):
    c = {}
    for row in grid:
        for v in row:
            c[v] = c.get(v, 0) + 1
    return c

# Simulate the agent's processing frame by frame
# We'll check at which frame the detection would meet adaptive criteria
for N in range(10, 41):
    hist = []
    for i in range(N):
        try:
            d = json.loads(lines[i])
            if "frame" in d["data"] and d["data"]["frame"]:
                hist.append(count_vals(d["data"]["frame"][0]))
        except:
            continue
    if len(hist) < 3:
        continue

    # Run detection algorithm (simplified version of _detect_target_color)
    first = hist[0]
    last = hist[-1]
    all_vals = set(first.keys()) | set(last.keys())
    net = {v: last.get(v,0)-first.get(v,0) for v in all_vals}
    dir_scores = {}
    for v in all_vals:
        vals = [h.get(v,0) for h in hist]
        dec = sum(1 for i in range(1,len(vals)) if vals[i] < vals[i-1])
        inc = sum(1 for i in range(1,len(vals)) if vals[i] > vals[i-1])
        dir_scores[v] = {'dec_ratio': dec/(len(vals)-1), 'inc_ratio': inc/(len(vals)-1), 'net': net[v], 'init': first.get(v,0)}

    cand = []
    for v, s in dir_scores.items():
        if abs(s['net']) < 2: continue
        trend = max(s['dec_ratio'], s['inc_ratio'])
        if trend >= 0.6:
            cand.append((v, trend, s['net']))
    if not cand:
        continue

    import math
    scored = []
    for v, trend, change in cand:
        s = dir_scores[v]
        rel = abs(change) / max(s['init'],1)
        rel = min(rel, 1.0)
        dir_bonus = 0.2 if s['dec_ratio'] > s['inc_ratio'] else 0.0
        score = 0.4*trend + 0.4*rel + dir_bonus
        scored.append((v, score, trend, change, rel, dir_bonus))
    scored.sort(key=lambda x: x[1], reverse=True)
    best = scored[0]
    gap = best[1] - scored[1][1] if len(scored) >= 2 else 1.0

    # Check adaptive condition
    meets = (best[1] > 0.75 or gap > 0.15) and N >= 10
    print(f"N={N:2d}: detected={best[0]}, score={best[1]:.3f}, gap={gap:.3f}, adaptive_end={'YES' if meets else 'no'}")

print("\nExpected: detection of 11 with adaptive ending possible before N=20 if confidence high enough.")
