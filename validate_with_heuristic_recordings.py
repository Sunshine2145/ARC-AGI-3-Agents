#!/usr/bin/env python3
"""
Validate AutoTarget detection algorithm on existing heuristic recordings.
Simulates what AutoTarget would detect if it were running on these games.
"""
import json
from pathlib import Path
import sys

# Games and their expected target values
# Based on analysis: ls20 and ar25 both have yellow (11) as collectible target
GAME_TARGETS = {
    'ls20': 11,
    'ar25': 11,
}

def simulate_detection(recording_path, observation_frames=20):
    """Simulate AutoTarget detection algorithm on recording."""
    with open(recording_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    def count_vals(grid):
        c = {}
        for row in grid:
            for v in row:
                c[v] = c.get(v, 0) + 1
        return c

    # Build color history from first N frames
    N = min(observation_frames, len(lines))
    hist = []
    for i in range(N):
        try:
            d = json.loads(lines[i])
            if "frame" in d["data"] and d["data"]["frame"]:
                hist.append((i, count_vals(d["data"]["frame"][0])))
        except:
            continue

    if len(hist) < 3:
        return None, "Not enough valid frames"

    first = hist[0][1]
    last = hist[-1][1]
    all_vals = set(first.keys()) | set(last.keys())
    net = {v: last.get(v,0) - first.get(v,0) for v in all_vals}

    dir_scores = {}
    for v in all_vals:
        vals = [h[1].get(v,0) for h in hist]
        dec = sum(1 for i in range(1,len(vals)) if vals[i] < vals[i-1])
        inc = sum(1 for i in range(1,len(vals)) if vals[i] > vals[i-1])
        dir_scores[v] = {
            'dec_ratio': dec/(len(vals)-1),
            'inc_ratio': inc/(len(vals)-1),
            'net': net[v],
            'final': last.get(v,0),
            'init': first.get(v,0)
        }

    # Candidate selection (same as in fixed agent)
    candidates = []
    for v, s in dir_scores.items():
        if abs(s['net']) < 2:
            continue
        trend = max(s['dec_ratio'], s['inc_ratio'])
        if trend >= 0.6:
            candidates.append((v, trend, s['net']))

    if not candidates:
        return None, "No candidates"

    import math
    scored = []
    for v, trend, change in candidates:
        init = dir_scores[v]['init']
        rel = abs(change) / max(init, 1)
        rel = min(rel, 1.0)
        score = 0.5 * trend + 0.5 * rel
        scored.append((v, score, trend, change, rel))
    scored.sort(key=lambda x: x[1], reverse=True)

    detected = scored[0][0]
    return detected, scored[0]

# Test each game
results = []
rec_dir = Path("recordings")
for game, expected in GAME_TARGETS.items():
    print(f"\n{'='*60}")
    print(f"Analyzing {game} (expected target: {expected})")
    print(f"{'='*60}")

    # Find heuristic recording for this game
    recs = list(rec_dir.glob(f"{game}-*.heuristic.*.recording.jsonl"))
    if not recs:
        print(f"No heuristic recordings for {game}")
        results.append((game, expected, None, False, "No recording"))
        continue

    rec = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
    print(f"Using: {rec.name}")

    detected, details = simulate_detection(rec)

    if detected is not None:
        success = (detected == expected)
        print(f"Detected: {detected}")
        print(f"Success: {success}")
        score, trend, change, rel = details[1], details[2], details[3], details[4]
        print(f"  score={score:.3f}, trend={trend:.2f}, Δ{change:+d}, rel={rel:.3f}")
        results.append((game, expected, detected, success, details))
    else:
        print(f"Detection failed: {details}")
        results.append((game, expected, None, False, details))

# Summary
print("\n" + "="*60)
print("VALIDATION SUMMARY")
print("="*60)
for game, expected, detected, success, _ in results:
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{game}: expected={expected}, detected={detected} {status}")

all_pass = all(r[3] for r in results)
print(f"\nResult: {'ALL TESTS PASSED' if all_pass else 'SOME TESTS FAILED'}")
