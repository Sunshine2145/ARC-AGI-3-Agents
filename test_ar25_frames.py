#!/usr/bin/env python3
import json
from pathlib import Path
import math

rec = Path("recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def count_vals(grid):
    c = {}
    for row in grid:
        for v in row:
            c[v] = c.get(v, 0) + 1
    return c

# Test different observation frame counts
for N in [20, 30, 40, 50, 60, 80, 100]:
    if N > len(lines):
        break
    hist = []
    for i in range(N):
        d = json.loads(lines[i])
        if "frame" in d["data"] and d["data"]["frame"]:
            hist.append((i, count_vals(d["data"]["frame"][0])))

    first = hist[0][1]
    last = hist[-1][1]
    all_vals = set(first.keys()) | set(last.keys())
    net = {v: last.get(v,0)-first.get(v,0) for v in all_vals}

    dir_scores = {}
    for v in all_vals:
        vals = [h[1].get(v,0) for h in hist]
        dec = sum(1 for i in range(1,len(vals)) if vals[i] < vals[i-1])
        inc = sum(1 for i in range(1,len(vals)) if vals[i] > vals[i-1])
        dir_scores[v] = {'dec_ratio': dec/(len(vals)-1), 'inc_ratio': inc/(len(vals)-1), 'net': net[v], 'init': first.get(v,0)}

    candidates = []
    for v, s in dir_scores.items():
        if abs(s['net']) < 2: continue
        trend = max(s['dec_ratio'], s['inc_ratio'])
        if trend >= 0.6:
            candidates.append((v, trend, s['net'], s['init']))

    if len(candidates) >= 2:
        scored = []
        for v, trend, change, init in candidates:
            rel = abs(change) / max(init, 1)
            rel = min(rel, 1.0)
            score = 0.5*trend + 0.5*rel
            scored.append((v, score, trend, change, rel))
        scored.sort(key=lambda x: x[1], reverse=True)
        top = scored[:2]
        print(f"N={N:3d}: 1st={top[0][0]} (score={top[0][1]:.3f}, Δ{top[0][3]:+d}, rel={top[0][4]:.3f}), 2nd={top[1][0]} (score={top[1][1]:.3f}, Δ{top[1][3]:+d}, rel={top[1][4]:.3f})")
        if top[0][0] == 11:
            print(f"  [OK] 11 wins")
        else:
            print(f"  [FAIL] 11 loses")
    elif candidates:
        v = scored[0][0] if 'scored' in locals() else candidates[0][0]
        print(f"N={N:3d}: only candidate {v}")
    else:
        print(f"N={N:3d}: no candidates")

print("\nNote: Should eventually have 11 as decreasing and 5 as increasing.")
