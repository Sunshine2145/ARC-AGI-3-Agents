#!/usr/bin/env python3
"""Test improved AutoTarget detection on ar25, ls20, bp35."""
import json, math
from pathlib import Path

def simulate_detection(recording_path, observation_frames=30):
    with open(recording_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    def count_vals(grid):
        c = {}
        for row in grid:
            for v in row:
                c[v] = c.get(v, 0) + 1
        return c

    # Build color history
    hist = []
    for i in range(min(observation_frames, len(lines))):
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
    net_changes = {v: last.get(v,0)-first.get(v,0) for v in all_vals}

    # Direction scores
    dir_scores = {}
    for v in all_vals:
        values = [h[1].get(v,0) for h in hist]
        dec = sum(1 for i in range(1,len(values)) if values[i] < values[i-1])
        inc = sum(1 for i in range(1,len(values)) if values[i] > values[i-1])
        dir_scores[v] = {
            'dec_ratio': dec/(len(values)-1),
            'inc_ratio': inc/(len(values)-1),
            'net_change': net_changes[v],
            'final_count': last.get(v,0),
            'initial_count': first.get(v,0)
        }

    # Candidate selection
    candidates = []
    for v, s in dir_scores.items():
        if abs(s['net_change']) < 2:
            continue
        trend = max(s['decrease_ratio'], s['increase_ratio'])
        if trend >= 0.6:
            candidates.append((v, trend, s['net_change']))

    if not candidates:
        return None, "No candidates"

    # Improved scoring with direction bonus
    scored = []
    for v, trend, change in candidates:
        s = dir_scores[v]
        init = s['initial_count']
        rel_change = abs(change) / max(init, 1)
        rel_change = min(rel_change, 1.0)
        dec_ratio = s['decrease_ratio']
        inc_ratio = s['increase_ratio']
        direction_bonus = 0.2 if dec_ratio > inc_ratio else 0.0
        score = 0.4 * trend + 0.4 * rel_change + direction_bonus
        scored.append((v, score, trend, change, rel_change, direction_bonus))

    scored.sort(key=lambda x: x[1], reverse=True)
    best = scored[0]

    # Tie-breaker: if gap < 0.02 and best has no direction bonus, switch to decreasing candidate
    if len(scored) >= 2:
        second = scored[1]
        if (best[1] - second[1]) < 0.02 and best[5] == 0.0:
            if second[5] > 0:
                best = second

    return best[0], dir_scores, scored

# Test on ar25
rec_ar25 = Path("recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl")
detected, dir_scores, scored = simulate_detection(rec_ar25, 30)
print("ar25 (expected 11):")
print(f"  Detected: {detected}")
print(f"  Expected: 11")
print(f"  Success: {detected == 11}")
print("\nAll candidates (sorted by final score):")
for v, score, trend, change, rel, bonus in scored[:5]:
    s = dir_scores[v]
    dir_str = f"dec:{s['decrease_ratio']:.2f}" if s['decrease_ratio'] > s['increase_ratio'] else f"inc:{s['increase_ratio']:.2f}"
    print(f"  {v}: score={score:.3f}, trend={trend:.2f}, Δ{change:+d}, rel={rel:.3f}, dir_bonus={bonus:.1f}, {dir_str}")

# Test on ls20
rec_ls20 = Path("recordings/ls20-9607627b.heuristic.heuristic.18235094-eeb4-4163-b733-5e19e45ad4fd.recording.jsonl")
detected2, dir_scores2, scored2 = simulate_detection(rec_ls20, 30)
print("\n\nls20 (expected 11):")
print(f"  Detected: {detected2}")
print(f"  Success: {detected2 == 11}")

# Test on bp35 autotarget recording
rec_bp35 = Path("recordings/bp35-0a0ad940.autotarget.autotarget.bec8eb4d-3ab3-4bd1-bbe8-39df01a3784e.recording.jsonl")
detected3, dir_scores3, scored3 = simulate_detection(rec_bp35, 30)
print("\nbp35 (expected 15):")
print(f"  Detected: {detected3}")
print(f"  Success: {detected3 == 15}")

print("\n=== SUMMARY ===")
for game, det, exp in [('ar25', detected, 11), ('ls20', detected2, 11), ('bp35', detected3, 15)]:
    status = 'PASS' if det == exp else 'FAIL'
    print(f"{game}: expected {exp}, got {det} => {status}")
