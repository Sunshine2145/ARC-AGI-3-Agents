#!/usr/bin/env python3
import json
from pathlib import Path

rec = Path("recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"ar25 heuristic recording: {len(lines)} frames")

def count_vals(grid):
    c = {}
    for row in grid:
        for v in row:
            c[v] = c.get(v, 0) + 1
    return c

# Analyze first 30 frames
N = min(30, len(lines))
hist = []
for i in range(N):
    d = json.loads(lines[i])
    if "frame" in d["data"] and d["data"]["frame"]:
        hist.append((i, count_vals(d["data"]["frame"][0])))

first = hist[0][1]
last = hist[-1][1]

print("\n===== INITIAL vs FINAL =====")
print("Initial counts (top 10):")
for v, c in sorted(first.items(), key=lambda x: -x[1])[:10]:
    print(f"  {v}: {c}")

print("\nFinal counts (top 10):")
for v, c in sorted(last.items(), key=lambda x: -x[1])[:10]:
    print(f"  {v}: {c}")

print("\n===== ALL CHANGES =====")
all_vals = set(first.keys()) | set(last.keys())
changes = []
for v in all_vals:
    delta = last.get(v,0) - first.get(v,0)
    if delta != 0:
        changes.append((v, first.get(v,0), last.get(v,0), delta))
changes.sort(key=lambda x: abs(x[3]), reverse=True)

print("Value changes (sorted by |Δ|):")
for v, init, fin, delta in changes[:15]:
    trend = "↑" if delta > 0 else "↓"
    print(f"  {v}: {init} → {fin} ({trend}{abs(delta)})")

# What is value 11 doing?
if 11 in first:
    print(f"\nYellow (11) change: {first[11]} → {last[11]} (Δ{last[11]-first[11]})")
if 5 in first:
    print(f"Agent trace (5) change: {first[5]} → {last[5]} (Δ{last[5]-first[5]})")

# Simulate detection
print("\n===== SIMULATED AutoTarget DETECTION =====")

dir_scores = {}
for v in all_vals:
    vals = [h[1].get(v,0) for h in hist]
    dec = sum(1 for i in range(1,len(vals)) if vals[i] < vals[i-1])
    inc = sum(1 for i in range(1,len(vals)) if vals[i] > vals[i-1])
    dir_scores[v] = {
        'dec_ratio': dec/(len(vals)-1),
        'inc_ratio': inc/(len(vals)-1),
        'net': last.get(v,0)-first.get(v,0),
        'init': first.get(v,0),
        'final': last.get(v,0)
    }

candidates = []
for v, s in dir_scores.items():
    if abs(s['net']) < 2:
        continue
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
    for v, score, trend, change, rel in scored[:5]:
        print(f"  {v}: score={score:.3f}, trend={trend:.2f}, Δ{change:+d}, rel={rel:.3f}, init={dir_scores[v]['init']}")
    print(f"\nDETECTED: {scored[0][0]}")
    print(f"EXPECTED: 11")
else:
    print("No candidates")
