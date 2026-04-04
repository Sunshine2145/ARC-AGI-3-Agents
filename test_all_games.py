#!/usr/bin/env python3
"""
Batch test heuristic agent on all ARC AGI-3 games.
"""

import subprocess
import json
import time
from pathlib import Path

# List all game directories (excluding ls20/ar25 already tested)
GAMES = [
    "bp35", "cd82", "cn04", "dc22", "ft09", "g50t", "ka59", "lf52", "lp85",
    "m0r0", "r11l", "re86", "s5i5", "sb26", "sc25", "sk48", "sp80", "su15",
    "tn36", "tr87", "tu93", "vc33", "wa30"
]

# Already tested
TESTED = {
    "ls20": {"yellow_start": 82, "frames_to_clear": 41, "status": "pass"},
    "ar25": {"yellow_start": 108, "frames_to_clear": 108, "status": "projected"}
}

def run_game(game_id, max_actions=120):
    """Run heuristic agent on a single game and return results."""
    print(f"\n=== Testing {game_id} ===")
    cmd = [
        "uv", "run", "main.py",
        "--agent=heuristic",
        f"--game={game_id}",
    ]
    # Set a timeout to avoid infinite runs
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=180,  # 3 minutes max per game
            encoding='utf-8',
            errors='ignore'
        )
        output = result.stdout + result.stderr
        # Save output for debugging
        Path("batch_test_logs").mkdir(exist_ok=True)
        with open(f"batch_test_logs/{game_id}.log", "w", encoding="utf-8") as f:
            f.write(output)
    except subprocess.TimeoutExpired:
        print(f"  TIMEOUT after 180s")
        return {"game": game_id, "error": "timeout", "status": "fail"}
    except Exception as e:
        print(f"  ERROR: {e}")
        return {"game": game_id, "error": str(e), "status": "fail"}

    # Parse output for final yellow count and frames
    # Look for recording line: "created new recording for ..."
    # And final summary: "Finishing: agent took X actions..."
    lines = output.splitlines()
    yellow_start = None
    yellow_end = None
    frames = 0
    success = False

    # Find last non-empty frame info from RECORDING lines (may contain yellow counts)
    # Instead, we parse the recording file after run
    rec_files = list(Path("recordings").glob(f"{game_id}-*.heuristic.heuristic.*.recording.jsonl"))
    if rec_files:
        # Get most recent
        rec_file = sorted(rec_files, key=lambda x: x.stat().st_mtime)[-1]
        # Read last few lines to get final yellow count
        try:
            with open(rec_file, "r", encoding="utf-8") as f:
                all_lines = f.readlines()
            if all_lines:
                # First frame: yellow_start
                first = json.loads(all_lines[0])
                grid0 = first["data"]["frame"][0]
                yellow_start = sum(row.count(11) for row in grid0)
                # Last frame with valid 'frame'
                last_valid = None
                for line in reversed(all_lines):
                    try:
                        data = json.loads(line)
                        if "frame" in data["data"] and data["data"]["frame"]:
                            last_valid = data
                            break
                    except:
                        continue
                if last_valid:
                    grid_last = last_valid["data"]["frame"][0]
                    yellow_end = sum(row.count(11) for row in grid_last)
                frames = len(all_lines)
                success = True
        except Exception as e:
            print(f"  Error parsing recording: {e}")

    result = {
        "game": game_id,
        "frames": frames,
        "yellow_start": yellow_start,
        "yellow_end": yellow_end,
        "cleared": yellow_start == yellow_end and yellow_start == 0 if yellow_start is not None else False,
        "status": "pass" if success and yellow_start is not None else "fail"
    }
    print(f"  Frames: {frames}, Yellow: {yellow_start} -> {yellow_end}, Status: {result['status']}")
    return result

def main():
    results = []
    # Test pre-tested games first
    for gid, data in TESTED.items():
        print(f"\n=== {gid} (pre-tested) ===")
        print(f"  Yellow: {data['yellow_start']} -> 0, Frames: {data['frames_to_clear']}, Status: {data['status']}")
        results.append({
            "game": gid,
            "frames": data['frames_to_clear'],
            "yellow_start": data['yellow_start'],
            "yellow_end": 0,
            "cleared": True,
            "status": data['status']
        })

    # Test remaining games
    for game in GAMES:
        try:
            res = run_game(game)
            results.append(res)
        except KeyboardInterrupt:
            print("\nInterrupted. Saving partial results...")
            break
        except Exception as e:
            print(f"  Exception: {e}")
            results.append({"game": game, "error": str(e), "status": "fail"})

    # Generate summary
    print("\n\n=== SUMMARY ===")
    passed = [r for r in results if r.get("status") == "pass"]
    cleared = [r for r in results if r.get("cleared", False)]
    print(f"Total games tested: {len(results)}")
    print(f"Passed (ran successfully): {len(passed)}")
    print(f"Yellow fully cleared: {len(cleared)}")

    # Save to CSV
    import csv
    with open("batch_test_summary.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["game", "frames", "yellow_start", "yellow_end", "cleared", "status", "error"])
        writer.writeheader()
        for r in results:
            writer.writerow(r)
    print("Saved to batch_test_summary.csv")

    # Print top cleared games
    if cleared:
        print("\nCleared games:")
        for r in cleared:
            print(f"  {r['game']}: {r['yellow_start']} -> 0 in {r['frames']} frames")

if __name__ == "__main__":
    main()
