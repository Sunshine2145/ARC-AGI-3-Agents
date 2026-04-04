#!/usr/bin/env python3
"""Re-analyze ar25 AutoTarget recording with improved algorithm."""
import json, math
from pathlib import Path

rec = Path("recordings/ar25-e3c63847.autotarget.autotarget.83facea1-91bb-4d94-9a0d-dcd4f94159ea.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def count_vals(grid):
    c = {}
    for row in grid:
        for v in row:
            c[v] = c.get(v, 0) + 1
    return c

# Test different N to find when 11 overtakes 5
for N in [10, 20, 30, 40, 50, 60, 70, 80]:
    if N > len(lines):
        break
    hist = []
    for i in range(N):
        try:
            d = json.loads(lines[i])
            if "frame" in d["data"] and d["data"]["frame"]:
                hist.append((i, count_vals(d["data"]["frame"][0])))
        except:
            pass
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

    cand = []
    for v, s in dir_scores.items():
        if abs(s['net']) < 2: continue
        trend = max(s['dec_ratio'], s['inc_ratio'])
        if trend >= 0.6:
            cand.append((v, trend, s['net']))

    if not cand:
        print(f"N={N}: no candidates")
        continue

    scored = []
    for v, trend, change in cand:
        s = dir_scores[v]
        init = s['init']
        rel = abs(change) / max(init,1)
        rel = min(rel, 1.0)
        dir_bonus = 0.2 if s['dec_ratio'] > s['inc_ratio'] else 0.0
        score = 0.4*trend + 0.4*rel + dir_bonus
        scored.append((v, score, trend, change, rel, dir_bonus))
    scored.sort(key=lambda x: x[1], reverse=True)

    # Simulate tie-break
    best = scored[0]
    if len(scored) >= 2:
        sec = scored[1]
        if (best[1] - sec[1]) < 0.02 and best[5] == 0.0 and sec[5] > 0:
            best = sec

    print(f"N={N:3d}: detected={best[0]}, score={best[1]:.4f}, top2 diff={abs(scored[0][1]-scored[1][1]):.4f} (if tie)")

print("\nExpecting: 11")
print("Result should switch from 5 to 11 when tie-break activates.")
