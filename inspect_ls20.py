#!/usr/bin/env python3
import json
from pathlib import Path

rec = Path("recordings/ls20-9607627b.heuristic.heuristic.18235094-eeb4-4163-b733-5e19e45ad4fd.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def count_vals(grid):
    c = {}
    for row in grid:
        for v in row:
            c[v] = c.get(v, 0) + 1
    return c

N = min(30, len(lines))
hist = []
for i in range(N):
    d = json.loads(lines[i])
    if "frame" in d["data"] and d["data"]["frame"]:
        hist.append((i, count_vals(d["data"]["frame"][0])))

first = hist[0][1]
last = hist[-1][1]

print("Initial vs Final (top values)")
for v in sorted(set(first.keys()) | set(last.keys()), key=lambda x: -(first.get(x,0)+last.get(x,0)))[:10]:
    print(f"  {v}: {first.get(v,0)} → {last.get(v,0)} (Δ{last.get(v,0)-first.get(v,0)})")

# Detection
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
        candidates.append((v, trend, s['net']))

if candidates:
    import math
    scored = []
    for v, trend, change in candidates:
        init = dir_scores[v]['init']
        rel = abs(change) / max(init, 1)
        rel = min(rel, 1.0)
        score = 0.5*trend + 0.5*rel
        scored.append((v, score, trend, change, rel))
    scored.sort(key=lambda x: x[1], reverse=True)
    print("\nCandidates:")
    for v, score, trend, change, rel in scored[:5]:
        print(f"  {v}: score={score:.3f}, trend={trend:.2f}, Δ{change:+d}, rel={rel:.3f}, init={dir_scores[v]['init']}")
    print(f"\nDETECTED: {scored[0][0]}")
    print(f"EXPECTED: 11")
else:
    print("No candidates")
