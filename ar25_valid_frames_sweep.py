#!/usr/bin/env python3
import json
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

# Check all valid frames count
valid_frames = []
for i, line in enumerate(lines):
    try:
        d = json.loads(line)
        if "frame" in d["data"] and d["data"]["frame"]:
            valid_frames.append(i)
    except:
        continue
print(f"Valid frame indices: {len(valid_frames)} total, first few: {valid_frames[:5]}, last few: {valid_frames[-5:]}")

# We'll take N as the count of valid frames from start until we have N valid ones
# Simulate using the first K valid frames up to total_valid
valid_total = len(valid_frames)
print(f"Testing with increasing valid frame counts up to {valid_total}")

def simulate(N_valid):
    hist = []
    for idx in valid_frames[:N_valid]:
        d = json.loads(lines[idx])
        grid = d["data"]["frame"][0]
        hist.append((len(hist), count_vals(grid)))
    if len(hist) < 3:
        return None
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
    if not candidates:
        return None
    import math
    scored = []
    for v, trend, change, init in candidates:
        rel = abs(change) / max(init, 1)
        rel = min(rel, 1.0)
        score = 0.5*trend + 0.5*rel
        scored.append((v, score, trend, change, rel))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[0], [c[0] for c in scored]

# Test every 10 valid frames
results = []
for N in range(10, valid_total+1, 10):
    res = simulate(N)
    if res is None:
        results.append((N, None, None, None, None, None))
    else:
        (v, score, trend, change, rel), all_cands = res
        second = all_cands[1] if len(all_cands)>1 else None
        results.append((N, v, score, change, rel, trend, second))

# Write summary
with open('ar25_valid_frames_sweep.txt', 'w', encoding='utf-8') as out:
    out.write("N_valid, Detected, Score, Δ, rel, trend, 2nd\n")
    for r in results:
        if r[1] is None:
            out.write(f"{r[0]}, None, -, -, -, -, -\n")
        else:
            out.write(f"{r[0]}, {r[1]}, {r[2]:.4f}, {r[3]:+d}, {r[4]:.4f}, {r[5]:.2f}, {r[6]}\n")

print("Wrote ar25_valid_frames_sweep.txt")
# Print summary
print("Summary (detected target 11?):")
for r in results:
    if r[1] is not None:
        status = "YES" if r[1] == 11 else "NO"
        print(f"N={r[0]:3d}: detected {r[1]}, 11? {status} (score={r[2]:.4f})")
