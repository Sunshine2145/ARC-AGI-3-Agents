#!/usr/bin/env python3
"""Test the improved AutoTarget detection on historical bp35 data."""

import json
from pathlib import Path
import numpy as np

# Load the recording
rec_path = Path("recordings/bp35-0a0ad940.autotarget.autotarget.d8623422-0ce6-493e-9ac4-ea69e6c8ab72.recording.jsonl")
with open(rec_path) as f:
    lines = f.readlines()

print(f"Testing improved detection on {rec_path.name}")
print(f"Total frames available: {len(lines)}")

# Simulate the agent's observation period
def count_values(grid):
    counts = {}
    for row in grid:
        for v in row:
            counts[v] = counts.get(v, 0) + 1
    return counts

# Use first 20 frames as observation period
observation_frames = min(20, len(lines))
color_history = []

print(f"\n=== Simulating {observation_frames}-frame observation ===")
for i in range(observation_frames):
    try:
        d = json.loads(lines[i])
        if "frame" in d["data"] and d["data"]["frame"]:
            counts = count_values(d["data"]["frame"][0])
            color_history.append((i, counts))
    except:
        continue

print(f"Collected {len(color_history)} frames of data")

# Implement the new detection logic (copied from updated agent)
def detect_target_color(color_history):
    if len(color_history) < 3:
        return None

    mid_idx = len(color_history) // 2
    first_counts = color_history[0][1]
    mid_counts = color_history[mid_idx][1]
    last_counts = color_history[-1][1]

    all_vals = set(first_counts.keys()) | set(last_counts.keys())
    net_changes = {}
    for v in all_vals:
        delta = last_counts.get(v, 0) - first_counts.get(v, 0)
        net_changes[v] = delta

    direction_scores = {}
    for v in all_vals:
        values = [ch[1].get(v, 0) for ch in color_history]
        decreases = sum(1 for i in range(1, len(values)) if values[i] < values[i-1])
        increases = sum(1 for i in range(1, len(values)) if values[i] > values[i-1])
        direction_scores[v] = {
            'decrease_ratio': decreases / (len(values)-1),
            'increase_ratio': increases / (len(values)-1),
            'net_change': net_changes[v],
            'final_count': last_counts.get(v, 0),
            'initial_count': first_counts.get(v, 0)
        }

    print("\n[Color Analysis]")
    sorted_by_abs = sorted(net_changes.items(), key=lambda x: abs(x[1]), reverse=True)[:5]
    for v, delta in sorted_by_abs:
        scores = direction_scores[v]
        print(f"  {v}: Δ{delta:+d}, init={scores['initial_count']}, final={scores['final_count']}, " +
              f"dec_ratio={scores['decrease_ratio']:.2f}, inc_ratio={scores['increase_ratio']:.2f}")

    # Heuristic 1: Trend-based detection
    candidates = []
    for v, scores in direction_scores.items():
        if abs(scores['net_change']) < 2:
            continue
        trend_strength = max(scores['decrease_ratio'], scores['increase_ratio'])
        if trend_strength >= 0.6:
            candidates.append((v, trend_strength, scores['net_change']))

    if candidates:
        candidates.sort(key=lambda x: (x[1], abs(x[2])), reverse=True)
        best = candidates[0]
        print(f"[Result] Trend-based: {best[0]} (trend={best[1]:.2f}, Δ{best[2]:+d})")
        return best[0]

    # Fallback: largest absolute change (filter background)
    valid_changes = [(v, d) for v, d in net_changes.items()
                    if abs(d) >= 3 and direction_scores[v]['final_count'] < 1000]
    if valid_changes:
        valid_changes.sort(key=lambda x: abs(x[1]), reverse=True)
        print(f"[Result] Fallback (largest change): {valid_changes[0][0]} Δ{valid_changes[0][1]:+d}")
        return valid_changes[0][0]

    if 11 in net_changes and net_changes[11] != 0:
        print(f"[Result] Last resort: yellow 11 Δ{net_changes[11]:+d}")
        return 11

    print("[Result] No target detected")
    return None

detected = detect_target_color(color_history)

print("\n=== FINAL RESULT ===")
print(f"Expected target: 15")
print(f"Detected target: {detected}")
print(f"Success: {'YES' if detected == 15 else 'NO'}")

# Also test with more frames (full history)
print("\n\n=== Testing with FULL history (79 frames) ===")
full_history = []
for line in lines:
    try:
        d = json.loads(line)
        if "frame" in d["data"] and d["data"]["frame"]:
            counts = count_values(d["data"]["frame"][0])
            full_history.append((len(full_history), counts))
    except:
        continue

detected_full = detect_target_color(full_history)
print(f"\nWith {len(full_history)} frames: detected = {detected_full}, success = {'YES' if detected_full == 15 else 'NO'}")
