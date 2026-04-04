#!/usr/bin/env python3
"""
Quick multi-game test for ARC AGI-3: run heuristic agent on selected games with limited frames.
"""

import subprocess
import json
import time
from pathlib import Path
import sys

# Choose a sample of games to test (avoid all 21 at once to save time)
SAMPLE_GAMES = [
    "bp35", "cd82", "cn04",  # sample A
    "ft09", "g50t", "ka59",  # sample B
    "lf52", "lp85", "m0r0",  # sample C
]

# Alternatively: test ALL remaining (uncomment)
# SAMPLE_GAMES = [
#     "bp35","cd82","cn04","dc22","ft09","g50t","ka59","lf52","lp85",
#     "m0r0","r11l","re86","s5i5","sb26","sc25","sk48","sp80","su15",
#     "tn36","tr87","tu93","vc33","wa30"
# ]

MAX_ACTIONS = 80  # limit agent steps per game

def run_game_limited(game_id, max_actions=MAX_ACTIONS):
    """Run agent and stop after max_actions, return yellow stats."""
    print(f"\nTesting {game_id}...", flush=True)
    cmd = [
        "uv", "run", "main.py",
        "--agent=heuristic",
        f"--game={game_id}",
    ]
    # We don't pass max_actions directly; rely on agent's MAX_ACTIONS=80
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120,  # 2 min per game max
            encoding='utf-8',
            errors='ignore'
        )
        output = result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        print(f"  TIMEOUT")
        return {"game": game_id, "error": "timeout"}
    except Exception as e:
        print(f"  ERROR: {e}")
        return {"game": game_id, "error": str(e)}

    # Find the recording file created (most recent)
    recordings_dir = Path("recordings")
    recs = list(recordings_dir.glob(f"{game_id}-*.heuristic.heuristic.*.recording.jsonl"))
    if not recs:
        print(f"  No recording found")
        return {"game": game_id, "error": "no_recording"}

    rec_file = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
    try:
        with open(rec_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        if not lines:
            raise ValueError("Empty recording")
        # First frame
        first = json.loads(lines[0])
        grid0 = first["data"]["frame"][0]
        yellow_start = sum(row.count(11) for row in grid0)
        # Last valid frame
        last_valid = None
        for line in reversed(lines):
            try:
                d = json.loads(line)
                if "frame" in d["data"] and d["data"]["frame"]:
                    last_valid = d
                    break
            except:
                continue
        if last_valid:
            grid_last = last_valid["data"]["frame"][0]
            yellow_end = sum(row.count(11) for row in grid_last)
        else:
            yellow_end = None
        frames = len(lines)
        cleared = (yellow_end == 0) if yellow_end is not None else False

        print(f"  Yellow: {yellow_start} -> {yellow_end} in {frames} frames. Cleared: {cleared}")
        return {
            "game": game_id,
            "frames": frames,
            "yellow_start": yellow_start,
            "yellow_end": yellow_end,
            "cleared": cleared,
            "status": "pass"
        }
    except Exception as e:
        print(f"  Parse error: {e}")
        return {"game": game_id, "error": str(e), "status": "fail"}

def main():
    results = []
    for game in SAMPLE_GAMES:
        res = run_game_limited(game)
        results.append(res)

    # Summary
    print("\n\n=== SUMMARY ===")
    passed = [r for r in results if r.get("status") == "pass"]
    cleared = [r for r in results if r.get("cleared", False)]
    print(f"Tested: {len(results)}")
    print(f"Passed: {len(passed)}")
    print(f"Cleared yellow: {len(cleared)}")
    print("\nCleared games:")
    for r in cleared:
        print(f"  {r['game']}: {r['yellow_start']} yellow in {r['frames']} frames")

    # Save
    import csv
    with open("multi_game_test_summary.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["game","frames","yellow_start","yellow_end","cleared","status","error"])
        writer.writeheader()
        for r in results:
            writer.writerow(r)
    print("\nSaved to multi_game_test_summary.csv")

if __name__ == "__main__":
    main()
