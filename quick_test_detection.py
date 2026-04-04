#!/usr/bin/env python3
import json
from pathlib import Path

rec_path = Path("recordings/bp35-0a0ad940.autotarget.autotarget.d8623422-0ce6-493e-9ac4-ea69e6c8ab72.recording.jsonl")
with open(rec_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def count_vals(grid):
    c = {}
    for row in grid:
        for v in row:
            c[v] = c.get(v, 0) + 1
    return c

# Simulate first 20 frames
hist = []
for i in range(min(20, len(lines))):
    d = json.loads(lines[i])
    if "frame" in d["data"] and d["data"]["frame"]:
        hist.append((i, count_vals(d["data"]["frame"][0])))

# New detection logic
if len(hist) >= 3:
    mid = len(hist) // 2
    first = hist[0][1]
    midc = hist[mid][1]
    last = hist[-1][1]

    all_vals = set(first.keys()) | set(last.keys())
    net = {}
    for v in all_vals:
        net[v] = last.get(v, 0) - first.get(v, 0)

    dir_scores = {}
    for v in all_vals:
        vals = [h[1].get(v, 0) for h in hist]
        dec = sum(1 for i in range(1, len(vals)) if vals[i] < vals[i-1])
        inc = sum(1 for i in range(1, len(vals)) if vals[i] > vals[i-1])
        dir_scores[v] = {
            'dec_ratio': dec/(len(vals)-1),
            'inc_ratio': inc/(len(vals)-1),
            'net': net[v],
            'final': last.get(v, 0),
            'init': first.get(v, 0)
        }

    # Trend candidates
    cand = []
    for v, s in dir_scores.items():
        if abs(s['net']) < 2:
            continue
        trend = max(s['dec_ratio'], s['inc_ratio'])
        if trend >= 0.6:
            cand.append((v, trend, s['net']))

    if cand:
        cand.sort(key=lambda x: (x[1], abs(x[2])), reverse=True)
        result = cand[0][0]
    else:
        valid = [(v, d) for v, d in net.items() if abs(d) >= 3 and dir_scores[v]['final'] < 1000]
        if valid:
            valid.sort(key=lambda x: abs(x[1]), reverse=True)
            result = valid[0][0]
        elif 11 in net and net[11] != 0:
            result = 11
        else:
            result = None

    with open('detection_result.txt', 'w') as out:
        out.write(f"Detected target: {result}\n")
        out.write(f"Expected: 15\n")
        out.write(f"Success: {result == 15}\n")
        out.write("\nDetails:\n")
        for v in sorted(net.keys(), key=lambda x: abs(net[x]), reverse=True)[:8]:
            s = dir_scores[v]
            out.write(f"  {v}: Δ{s['net']:+d}, init={s['init']}, final={s['final']}, " +
                     f"dec_ratio={s['dec_ratio']:.2f}, inc_ratio={s['inc_ratio']:.2f}\n")
    print("Wrote detection_result.txt")
else:
    print("Not enough frames")
