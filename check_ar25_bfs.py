#!/usr/bin/env python3
"""Check if ar25 BFS agent recording exists and analyze its yellow reduction."""

import json, glob

# Find BFS recording for ar25
recordings = glob.glob('recordings/ar25*.heuristic.heuristic*.recording.jsonl')
if not recordings:
    print("No ar25 heuristic recordings found.")
else:
    # Get the most recent
    rec = sorted(recordings, key=lambda x: glob.glob(x)[0].split('.')[-2] if len(glob.glob(x))>0 else '')[-1]
    print(f"Analyzing: {rec.split('/')[-1]}")
    with open(rec) as f:
        lines = f.readlines()
    yellows = []
    for line in lines:
        fdata = json.loads(line)['data']
        if 'frame' in fdata and fdata['frame']:
            grid = fdata['frame'][0]
            yellows.append(sum(row.count(11) for row in grid))
    if yellows:
        print(f"Frames: {len(yellows)}")
        print(f"Yellow: {yellows[0]} -> {yellows[-1]}")
        print(f"Reduction: {yellows[0]-yellows[-1]}")
        if len(yellows) >= 30:
            rate30 = (yellows[0] - yellows[29]) / 30
            print(f"Reduction rate (first 30): {rate30:.2f}/frame")
        # Check for completion
        if yellows[-1] == 0:
            print("✅ All yellow collected!")
        else:
            remaining = yellows[-1]
            print(f"Remaining: {remaining} yellow")