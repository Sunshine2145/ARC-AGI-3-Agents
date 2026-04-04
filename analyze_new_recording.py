#!/usr/bin/env python3
import json
from pathlib import Path

rec = Path("recordings/bp35-0a0ad940.autotarget.autotarget.bec8eb4d-3ab3-4bd1-bbe8-39df01a3784e.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Recording frames: {len(lines)}")

# Search for detection messages in the recording metadata? Actually detection messages are print()ed, not in recording.
# Instead, we analyze the frames to see at which point target 15 would be detected with our algorithm.
def count_vals(grid):
    c = {}
    for row in grid:
        for v in row:
            c[v] = c.get(v, 0) + 1
    return c

# Build color history from first N frames
N = min(30, len(lines))
hist = []
for i in range(N):
    d = json.loads(lines[i])
    if "frame" in d["data"] and d["data"]["frame"]:
        hist.append((i, count_vals(d["data"]["frame"][0])))

first = hist[0][1]
last = hist[-1][1]
all_vals = set(first.keys()) | set(last.keys())
net = {v: last.get(v,0) - first.get(v,0) for v in all_vals}

# Direction scores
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

# Candidate selection
candidates = []
for v, s in dir_scores.items():
    if abs(s['net']) < 2:
        continue
    trend = max(s['dec_ratio'], s['inc_ratio'])
    if trend >= 0.6:
        candidates.append((v, trend, s['net']))

result = None
if candidates:
    import math
    scored = []
    for v, trend, change in candidates:
        init = dir_scores[v]['init']
        rel_change = abs(change) / max(init, 1)
        rel_change = min(rel_change, 1.0)
        score = 0.5 * trend + 0.5 * rel_change
        scored.append((v, score, trend, change, rel_change))
    scored.sort(key=lambda x: x[1], reverse=True)
    result = scored[0][0]

    print("\nTop candidates (first {} frames):".format(N))
    for v, score, trend, change, rel in scored[:5]:
        print(f"  {v}: score={score:.3f}, trend={trend:.2f}, Δ{change:+d}, rel={rel:.3f}")

print(f"\nDetected target (first {N} frames): {result}")
print(f"Expected: 15")
print(f"Success: {result == 15}")

# Also check later frames to see if detection would eventually be correct
# Test with all frames (full history)
all_hist = []
for line in lines:
    try:
        d = json.loads(line)
        if "frame" in d["data"] and d["data"]["frame"]:
            all_hist.append((len(all_hist), count_vals(d["data"]["frame"][0])))
    except:
        continue

first_all = all_hist[0][1]
last_all = all_hist[-1][1]
all_vals_all = set(first_all.keys()) | set(last_all.keys())
net_all = {v: last_all.get(v,0)-first_all.get(v,0) for v in all_vals_all}
dir_scores_all = {}
for v in all_vals_all:
    vals = [h[1].get(v,0) for h in all_hist]
    dec = sum(1 for i in range(1,len(vals)) if vals[i] < vals[i-1])
    inc = sum(1 for i in range(1,len(vals)) if vals[i] > vals[i-1])
    dir_scores_all[v] = {
        'dec_ratio': dec/(len(vals)-1),
        'inc_ratio': inc/(len(vals)-1),
        'net': net_all[v],
        'final': last_all.get(v,0),
        'init': first_all.get(v,0)
    }

candidates_all = []
for v, s in dir_scores_all.items():
    if abs(s['net']) < 2:
        continue
    trend = max(s['dec_ratio'], s['inc_ratio'])
    if trend >= 0.6:
        candidates_all.append((v, trend, s['net']))

result_all = None
if candidates_all:
    scored_all = []
    for v, trend, change in candidates_all:
        init = dir_scores_all[v]['init']
        rel = abs(change) / max(init, 1)
        rel = min(rel, 1.0)
        score = 0.5*trend + 0.5*rel
        scored_all.append((v, score, trend, change, rel))
    scored_all.sort(key=lambda x: x[1], reverse=True)
    result_all = scored_all[0][0]

print(f"\nDetected target (ALL {len(all_hist)} frames): {result_all}")
print(f"Expected: 15")
print(f"Success: {result_all == 15}")
