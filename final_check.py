#!/usr/bin/env python3
import json, math
from pathlib import Path

def improved_detect(rec_path, N=30):
    with open(rec_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    def count_vals(grid):
        c = {}
        for row in grid:
            for v in row:
                c[v] = c.get(v,0)+1
        return c
    hist = []
    for i in range(min(N, len(lines))):
        try:
            d = json.loads(lines[i])
            if "frame" in d["data"] and d["data"]["frame"]:
                hist.append((i, count_vals(d["data"]["frame"][0])))
        except:
            pass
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
    cand = []
    for v, s in dir_scores.items():
        if abs(s['net']) < 2: continue
        trend = max(s['dec_ratio'], s['inc_ratio'])
        if trend >= 0.6:
            cand.append((v, trend, s['net']))
    if not cand:
        return None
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
    if len(scored) >= 2:
        sec = scored[1]
        if (best[1] - sec[1]) < 0.02 and best[5] == 0.0 and sec[5] > 0:
            best = sec
    return best[0]

# bp35
det_bp35 = improved_detect(Path("recordings/bp35-0a0ad940.autotarget.autotarget.bec8eb4d-3ab3-4bd1-bbe8-39df01a3784e.recording.jsonl"), 30)
print(f"bp35: detected={det_bp35}, expected=15, {'PASS' if det_bp35==15 else 'FAIL'}")

# ls20
det_ls20 = improved_detect(Path("recordings/ls20-9607627b.heuristic.heuristic.18235094-eeb4-4163-b733-5e19e45ad4fd.recording.jsonl"), 30)
print(f"ls20: detected={det_ls20}, expected=11, {'PASS' if det_ls20==11 else 'FAIL'}")

# ar25
det_ar25 = improved_detect(Path("recordings/ar25-e3c63847.autotarget.autotarget.83facea1-91bb-4d94-9a0d-dcd4f94159ea.recording.jsonl"), 30)
print(f"ar25: detected={det_ar25}, expected=11, {'PASS' if det_ar25==11 else 'FAIL'}")

all_pass = (det_bp35==15) and (det_ls20==11) and (det_ar25==11)
print(f"\n{'ALL THREE PASS' if all_pass else 'SOME FAIL'}")
