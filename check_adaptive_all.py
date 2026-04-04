#!/usr/bin/env python3
import json, math
from pathlib import Path

def check_adaptive_potential(rec_path, game_name):
    with open(rec_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    def count_vals(grid):
        c = {}
        for row in grid:
            for v in row:
                c[v] = c.get(v,0)+1
        return c
    for N in range(10, 31):
        hist = []
        for i in range(min(N, len(lines))):
            try:
                d = json.loads(lines[i])
                if "frame" in d["data"] and d["data"]["frame"]:
                    hist.append(count_vals(d["data"]["frame"][0]))
            except:
                continue
        if len(hist) < 3:
            continue
        first = hist[0]
        last = hist[-1]
        all_vals = set(first.keys()) | set(last.keys())
        net = {v: last.get(v,0)-first.get(v,0) for v in all_vals}
        dir_scores = {}
        for v in all_vals:
            vals = [h.get(v,0) for h in hist]
            dec = sum(1 for i in range(1,len(vals)) if vals[i] < vals[i-1])
            inc = sum(1 for i in range(1,len(vals)) if vals[i] > vals[i-1])
            dir_scores[v] = {'decrease_ratio': dec/(len(vals)-1), 'increase_ratio': inc/(len(vals)-1), 'net': net[v], 'init': first.get(v,0)}
        cand = []
        for v, s in dir_scores.items():
            if abs(s['net']) < 2: continue
            trend = max(s['decrease_ratio'], s['increase_ratio'])
            if trend >= 0.6:
                cand.append((v, trend, s['net']))
        if not cand:
            continue
        scored = []
        for v, trend, change in cand:
            s = dir_scores[v]
            rel = abs(change) / max(s['init'],1)
            rel = min(rel, 1.0)
            dir_bonus = 0.2 if s['decrease_ratio'] > s['increase_ratio'] else 0.0
            score = 0.4*trend + 0.4*rel + dir_bonus
            scored.append((v, score, trend, change, rel, dir_bonus))
        scored.sort(key=lambda x: x[1], reverse=True)
        best = scored[0]
        gap = best[1] - scored[1][1] if len(scored) >= 2 else 1.0
        meets = (best[1] > 0.75 or gap > 0.15) and N >= 10
        if meets:
            print(f"{game_name}: adaptive_end at N={N}, detected={best[0]}, score={best[1]:.3f}, gap={gap:.3f}")
            return True
    print(f"{game_name}: no adaptive_end up to N=30")
    return False

# Test bp35 and ls20 latest recordings
bp35_rec = sorted(Path('recordings').glob('bp35-*.autotarget.*.recording.jsonl'))[-1]
ls20_rec = sorted(Path('recordings').glob('ls20-*.autotarget.*.recording.jsonl'))[-1]

check_adaptive_potential(bp35_rec, 'bp35')
check_adaptive_potential(ls20_rec, 'ls20')

print("\nAll games should satisfy adaptive condition by N=20 at latest.")
