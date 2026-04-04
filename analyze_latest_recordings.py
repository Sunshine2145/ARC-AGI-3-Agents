#!/usr/bin/env python3
"""Analyze latest AutoTarget recordings for bp35, ls20, ar25 to verify detection."""
import json, re, math
from pathlib import Path

def analyze_recording(rec_path, expected_target, N=30):
    """Simulate detection on recording."""
    with open(rec_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    def count_vals(grid):
        c = {}
        for row in grid:
            for v in row:
                c[v] = c.get(v, 0) + 1
        return c

    hist = []
    for i in range(min(N, len(lines))):
        try:
            d = json.loads(lines[i])
            if "frame" in d["data"] and d["data"]["frame"]:
                hist.append((i, count_vals(d["data"]["frame"][0])))
        except:
            continue
    if len(hist) < 3:
        return None, "Not enough frames"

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
        return None, "No candidates"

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
    best = scored[0]
    if len(scored) >= 2:
        sec = scored[1]
        if (best[1] - sec[1]) < 0.02 and best[5] == 0.0 and sec[5] > 0:
            best = sec
    return best[0], dir_scores

# Find latest recordings
rec_dir = Path('recordings')
games = {
    'bp35': 15,
    'ls20': 11,
    'ar25': 11
}

results = []
for game, expected in games.items():
    recs = list(rec_dir.glob(f'{game}-*.autotarget.*.recording.jsonl'))
    if not recs:
        print(f"{game}: No recording found")
        results.append((game, expected, None, False, 'No recording'))
        continue
    latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
    print(f"\nAnalyzing {game}: {latest.name}")
    detected, dir_scores = analyze_recording(latest, expected)
    success = detected == expected if detected is not None else False
    print(f"  Detected: {detected}, Expected: {expected} => {'PASS' if success else 'FAIL'}")
    if detected and dir_scores:
        top2 = sorted(dir_scores.items(), key=lambda v_s: (0.4*max(v_s[1]['dec_ratio'],v_s[1]['inc_ratio']) + 0.4*(abs(v_s[1]['net'])/max(v_s[1]['init'],1)) + (0.2 if v_s[1]['dec_ratio']>v_s[1]['inc_ratio'] else 0)), reverse=True)[:2]
        if len(top2) > 1:
            gap = abs(top2[0][1]['init'] - top2[1][1]['init'])  # not accurate but indicates separation
            print(f"  Top two: {top2[0][0]}, {top2[1][0]}")
    results.append((game, expected, detected, success, latest.name))

print("\n" + "="*60)
print("DEPLOYMENT TEST RESULTS (from latest recordings)")
print("="*60)
all_pass = True
for game, exp, det, succ, rec in results:
    status = "PASS" if succ else "FAIL"
    print(f"{game}: expected={exp}, detected={det}, {status}")
    if not succ:
        all_pass = False
print(f"\nOverall: {'ALL TESTS PASSED' if all_pass else 'SOME TESTS FAILED'}")
