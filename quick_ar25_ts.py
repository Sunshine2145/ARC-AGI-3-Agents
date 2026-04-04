#!/usr/bin/env python3
import json, numpy as np, math
from pathlib import Path

rec = Path("recordings/ar25-e3c63847.autotarget.autotarget.83facea1-91bb-4d94-9a0d-dcd4f94159ea.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def get_counts_over_frames(lines, max_frames=None):
    counts = []
    for i, line in enumerate(lines):
        if max_frames and i >= max_frames:
            break
        try:
            d = json.loads(line)
            if "frame" in d["data"] and d["data"]["frame"]:
                grid = np.array(d["data"]["frame"][0])
                unique, counts_np = np.unique(grid, return_counts=True)
                count_dict = {int(v): int(c) for v, c in zip(unique, counts_np)}
                counts.append(count_dict)
        except:
            continue
    return counts

counts_history = get_counts_over_frames(lines, 100)
N_valid = len(counts_history)

# Extract time series for 5 and 11
vals_5 = [c.get(5, 0) for c in counts_history]
vals_11 = [c.get(11, 0) for c in counts_history]

with open('ar25_ts_analysis.txt', 'w') as out:
    out.write(f"Valid frames: {N_valid}\n\n")

    out.write("Initial counts (frame 0):\n")
    out.write(f"  5: {vals_5[0]}\n")
    out.write(f"  11: {vals_11[0]}\n\n")

    out.write("Final counts (last valid frame):\n")
    out.write(f"  5: {vals_5[-1]}\n")
    out.write(f"  11: {vals_11[-1]}\n\n")

    out.write("Absolute changes:\n")
    out.write(f"  5 Δ = {vals_5[-1] - vals_5[0]}\n")
    out.write(f"  11 Δ = {vals_11[-1] - vals_11[0]}\n\n")

    out.write("Relative changes (Δ/init):\n")
    out.write(f"  5 rel = {(vals_5[-1]-vals_5[0])/max(vals_5[0],1):.4f}\n")
    out.write(f"  11 rel = {(vals_11[-1]-vals_11[0])/max(vals_11[0],1):.4f}\n\n")

    out.write("Monotonicity:\n")
    inc_5 = sum(1 for i in range(1,len(vals_5)) if vals_5[i] > vals_5[i-1])
    dec_11 = sum(1 for i in range(1,len(vals_11)) if vals_11[i] < vals_11[i-1])
    out.write(f"  5 increasing steps: {inc_5}/{len(vals_5)-1}\n")
    out.write(f"  11 decreasing steps: {dec_11}/{len(vals_11)-1}\n\n")

    out.write("Relative gap over increasing window sizes:\n")
    out.write("N, rel_5, rel_11, gap (11-5)\n")
    for N in range(10, min(101, N_valid+1), 10):
        init_5 = vals_5[0]
        init_11 = vals_11[0]
        curr_5 = vals_5[N-1]
        curr_11 = vals_11[N-1]
        rel_5 = (curr_5 - init_5) / init_5 if init_5 else 0
        rel_11 = (curr_11 - init_11) / init_11 if init_11 else 0
        out.write(f"{N}, {rel_5:.4f}, {rel_11:.4f}, {rel_11-rel_5:.4f}\n")

print("Wrote ar25_ts_analysis.txt")
