#!/usr/bin/env python3
"""Cross-game analysis: ls20 vs ar25 mechanics."""

import json

def analyze(rec_path, name):
    with open(rec_path) as f:
        lines = f.readlines()

    # Collect first 30 frames with valid data
    frames = []
    for line in lines[:50]:
        fdata = json.loads(line)['data']
        if 'frame' in fdata and fdata['frame']:
            frames.append(fdata)
        if len(frames) >= 30:
            break

    if not frames:
        return None

    # Get initial counts
    grid0 = frames[0]['frame'][0]
    flat0 = [v for row in grid0 for v in row]
    counts0 = {}
    for v in flat0:
        counts0[v] = counts0.get(v, 0) + 1

    # Get final counts
    grid_last = frames[-1]['frame'][0]
    flat_last = [v for row in grid_last for v in row]
    counts_last = {}
    for v in flat_last:
        counts_last[v] = counts_last.get(v, 0) + 1

    # Compute changes
    changes = {}
    for v in set(counts0.keys()) | set(counts_last.keys()):
        changes[v] = counts_last.get(v, 0) - counts0.get(v, 0)

    # Yellow reduction rate
    yellows = []
    for f in frames:
        grid = f['frame'][0]
        yellows.append(sum(row.count(11) for row in grid))

    rate = (yellows[0] - yellows[-1]) / len(yellows) if len(yellows) > 1 else 0

    return {
        'name': name,
        'frames': len(frames),
        'initial': counts0,
        'final': counts_last,
        'changes': changes,
        'yellow_rate': rate,
        'yellow_start': yellows[0],
        'yellow_end': yellows[-1],
    }

ls20 = analyze('recordings/ls20-9607627b.heuristic.heuristic.cef372ab-b274-4580-8684-fde6e22c902d.recording.jsonl', 'ls20')
ar25 = analyze('recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl', 'ar25')

print("=== Cross-Game Comparison ===\n")
for game in [ls20, ar25]:
    if not game:
        continue
    print(f"{game['name']}:")
    print(f"  Analyzed frames: {game['frames']}")
    print(f"  Yellow: {game['yellow_start']} → {game['yellow_end']} (rate {game['yellow_rate']:.2f}/frame)")
    print(f"  Initial count top values: {sorted(game['initial'].items(), key=lambda x: -x[1])[:5]}")
    print(f"  Net changes (top): {sorted(game['changes'].items(), key=lambda x: -abs(x[1]))[:5]}")
    print()
