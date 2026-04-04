#!/usr/bin/env python3
import json
from pathlib import Path
import math

rec = Path("recordings/ar25-e3c63847.autotarget.autotarget.83facea1-91bb-4d94-9a0d-dcd4f94159ea.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def count_vals(grid):
    c = {}
    for row in grid:
        for v in row:
            c[v] = c.get(v, 0) + 1
    return c

results = []
# Try N from 10 to all valid frames, step 10
step = 10
max_frames = len(lines) - 10  # ensure enough frames

for N in range(10, min(100, len(lines)), step):
    hist = []
    for i in range(N):
        try:
            d = json.loads(lines[i])
            if "frame" in d["data"] and d["data"]["frame"]:
                hist.append((i, count_vals(d["data"]["frame"][0])))
        except:
            continue
    if len(hist) < 3:
        continue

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

    if candidates:
        scored = []
        for v, trend, change, init in candidates:
            rel = abs(change) / max(init, 1)
            rel = min(rel, 1.0)
            score = 0.5*trend + 0.5*rel
            scored.append((v, score, trend, change, rel))
        scored.sort(key=lambda x: x[1], reverse=True)
        top = scored[0]
        second = scored[1] if len(scored)>1 else None
        results.append((N, top[0], top[1], top[3], top[4], top[2], second[0] if second else None, second[1] if second else None))

# Write results
with open('ar25_extend_observe.txt', 'w', encoding='utf-8') as out:
    out.write("N, Detected, Score, Δ, rel, trend, 2nd, 2nd_score\n")
    for r in results:
        sec_score = f"{r[7]:.4f}" if r[7] is not None else ''
        out.write(f"{r[0]}, {r[1]}, {r[2]:.4f}, {r[3]:+d}, {r[4]:.4f}, {r[5]:.2f}, {r[6]}, {sec_score}\n")

print("Wrote ar25_extend_observe.txt")
print("Summary of detection over frames:")
for r in results:
    if r[1] == 11:
        print(f"N={r[0]:3d}: DETECTED 11 (score={r[2]:.4f})")
    else:
        print(f"N={r[0]:3d}: detected {r[1]} (score={r[2]:.4f}), second={r[6] if r[6] else 'none'}")
