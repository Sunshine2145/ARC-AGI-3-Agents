#!/usr/bin/env python3
"""Run actual AutoTarget test to validate adaptive observation."""
import subprocess
import sys
import json
import time
import re
from pathlib import Path

def run_game_test(game, expected_target, timeout=180):
    """Run AutoTarget on a single game and analyze results."""
    print(f"\n{'='*70}")
    print(f"TESTING: {game} (expected target: {expected_target})")
    print(f"{'='*70}")

    cmd = [sys.executable, '-B', 'main.py', '--agent=autotarget', f'--game={game}']

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            timeout=timeout,
            check=False
        )
    except subprocess.TimeoutExpired:
        print(f"TIMEOUT after {timeout}s")
        return {'game': game, 'detected': None, 'adaptive_triggered': False, 'success': False}

    # Decode output
    output = result.stdout.decode('utf-8', errors='replace')

    # Save output for inspection
    with open(f'{game}_adaptive_test.txt', 'w', encoding='utf-8', errors='replace') as f:
        f.write(output)

    # Check for adaptive observation message
    adaptive_triggered = 'Adaptive: ending observation early' in output

    # Parse detections
    detections = re.findall(r'Detected target \(weighted\): (\d+)', output)
    final_detected = int(detections[-1]) if detections else None

    # Check recording
    rec_dir = Path('recordings')
    recs = list(rec_dir.glob(f'{game}-*.autotarget.*.recording.jsonl'))
    rec_name = None
    rec_frames = 0
    if recs:
        latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
        rec_name = latest.name
        try:
            with open(latest, 'r', encoding='utf-8') as f:
                rec_frames = sum(1 for _ in f)
        except:
            pass

    success = final_detected == expected_target if final_detected else False

    print(f"\nResults:")
    print(f"  Detected target: {final_detected}")
    print(f"  Expected target: {expected_target}")
    print(f"  Adaptive observation triggered: {adaptive_triggered}")
    print(f"  Recording: {rec_name} ({rec_frames} frames)")
    print(f"  Status: {'PASS' if success else 'FAIL'}")

    return {
        'game': game,
        'expected': expected_target,
        'detected': final_detected,
        'adaptive_triggered': adaptive_triggered,
        'success': success,
        'recording': rec_name,
        'rec_frames': rec_frames,
        'exit_code': result.returncode
    }

def main():
    print("="*70)
    print("AUTOTARGET ADAPTIVE OBSERVATION TEST")
    print("Testing on bp35, ls20, ar25")
    print("="*70)

    results = []
    test_cases = [
        ('bp35', 15),
        ('ls20', 11),
        ('ar25', 11)
    ]

    for game, expected in test_cases:
        res = run_game_test(game, expected)
        results.append(res)
        time.sleep(5)  # pause between tests

    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    for r in results:
        status = "PASS" if r['success'] else "FAIL"
        adapt = "ADAPT" if r.get('adaptive_triggered') else "FIXED"
        print(f"{r['game']}: expected={r['expected']}, detected={r.get('detected')}, {status}, {adapt}")

    all_pass = all(r['success'] for r in results)
    all_adapt = all(r.get('adaptive_triggered', False) for r in results)
    print(f"\nOverall: {'ALL PASS' if all_pass else 'SOME FAIL'}")
    print(f"Adaptive observation: {'TRIGGERED ON ALL' if all_adapt else 'MISSING ON SOME'}")

    # Save detailed results
    summary = {
        'timestamp': time.time(),
        'results': results,
        'overall_success': all_pass,
        'adaptive_on_all': all_adapt
    }
    with open('adaptive_test_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    print("\nResults saved to adaptive_test_summary.json")
    print("="*70)

if __name__ == '__main__':
    main()
