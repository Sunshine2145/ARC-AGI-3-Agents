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

with open('ar25_frame_sweep.txt', 'w', encoding='utf-8') as out:
    out.write("Observation frames, Detected, Score, Δ, rel_change, trend\n")
    for N in range(10, min(200, len(lines)), 10):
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
            dir_scores[v] = {'dec_ratio': dec/(len(vals)-1), 'inc_ratio': inc/(len(vals)-1), 'net': net[v], 'init': first.get(v,0), 'final': last.get(v,0)}

        candidates = []
        for v, s in dir_scores.items():
            if abs(s['net']) < 2: continue
            trend = max(s['dec_ratio'], s['inc_ratio'])
            if trend >= 0.6:
                candidates.append((v, trend, s['net'], s['init']))

        if not candidates:
            out.write(f"{N}, None, -, -, -, -\n")
            continue

        scored = []
        for v, trend, change, init in candidates:
            rel = abs(change) / max(init, 1)
            rel = min(rel, 1.0)
            score = 0.5*trend + 0.5*rel
            scored.append((v, score, trend, change, rel))
        scored.sort(key=lambda x: x[1], reverse=True)
        top = scored[0]
        out.write(f"{N}, {top[0]}, {top[1]:.4f}, {top[3]:+d}, {top[4]:.4f}, {top[2]:.2f}\n")

print("Wrote ar25_frame_sweep.txt")
