#!/usr/bin/env python3
"""
Comprehensive AutoTarget deployment test.
Run AutoTarget on all three target games and collect results.
"""
import subprocess
import sys
import json
import time
from pathlib import Path

GAMES = ['bp35', 'ls20', 'ar25']
EXPECTED_TARGETS = {'bp35': 15, 'ls20': 11, 'ar25': 11}
RESULTS = []

def run_autotarget_test(game, timeout=180):
    """Run AutoTarget agent on a specific game."""
    print(f"\n{'='*70}")
    print(f"TESTING: {game} (expected target: {EXPECTED_TARGETS[game]})")
    print(f"{'='*70}")

    cmd = [sys.executable, "-m", "main", "--agent=autotarget", f"--game={game}"]

    start_time = time.time()
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding='utf-8',
        errors='replace',
        bufsize=1,
        universal_newlines=True,
    )

    output_lines = []
    detections = []
    try:
        for line in iter(proc.stdout.readline, ''):
            output_lines.append(line.rstrip())
            # Real-time detection alerts
            if "[AutoTarget] Detected target" in line:
                detections.append(line.strip())
                print(f"[DETECTION] {line.strip()}")
        proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
        print(f"TIMEOUT after {timeout}s")

    elapsed = time.time() - start_time

    # Save full output
    out_file = f"{game}_test_output.txt"
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output_lines))

    # Extract score from JSON lines near end
    score = None
    card_id = None
    for line in reversed(output_lines[-100:]):
        try:
            data = json.loads(line)
            if isinstance(data, dict) and 'score' in data:
                score = data.get('score')
                card_id = data.get('card_id')
                break
        except:
            pass

    # Find latest recording
    rec_dir = Path("recordings")
    recs = list(rec_dir.glob(f"{game}-*.autotarget.*.recording.jsonl"))
    if recs:
        latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
        rec_size_kb = latest.stat().st_size // 1024
        rec_frames = 0
        try:
            with open(latest, 'r', encoding='utf-8') as f:
                rec_frames = sum(1 for _ in f)
        except:
            pass
    else:
        latest = None
        rec_size_kb = 0
        rec_frames = 0

    # Analyze detection stability (from agent logs)
    detection_count = len(detections)
    final_target = None
    if detections:
        # Parse last detection
        last_det = detections[-1]
        # Extract target value from "Detected target (weighted): X (score=..., Δ...)"
        import re
        m = re.search(r'Detected target \(weighted\): (\d+)', last_det)
        if m:
            final_target = int(m.group(1))

    success = (final_target == EXPECTED_TARGETS[game]) if final_target is not None else False

    result = {
        'game': game,
        'expected': EXPECTED_TARGETS[game],
        'final_detected': final_target,
        'detection_count': detection_count,
        'score': score,
        'card_id': card_id,
        'elapsed_seconds': elapsed,
        'exit_code': proc.returncode,
        'recording': latest.name if latest else None,
        'rec_size_kb': rec_size_kb,
        'rec_frames': rec_frames,
        'output_file': out_file
    }
    RESULTS.append(result)

    print(f"\n--- Results for {game} ---")
    print(f"Detected target: {final_target}")
    print(f"Score: {score}")
    print(f"Recording: {latest.name if latest else 'None'} ({rec_size_kb} KB, {rec_frames} frames)")
    print(f"Elapsed: {elapsed:.1f}s")
    print(f"Status: {'PASS' if success else 'FAIL'}")
    print(f"{'-'*70}")

def main():
    print("="*70)
    print("AUTOTARGET DEPLOYMENT TEST")
    print("Testing on bp35, ls20, ar25")
    print("="*70)

    for game in GAMES:
        run_autotarget_test(game)
        # Small pause between tests
        time.sleep(2)

    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    for r in RESULTS:
        status = "PASS" if r['success'] else "FAIL"
        print(f"{r['game']}: expected={r['expected']}, detected={r['final_detected']}, score={r['score']}, status={status}")

    all_pass = all(r['success'] for r in RESULTS)
    print(f"\nOverall: {'ALL TESTS PASSED' if all_pass else 'SOME TESTS FAILED'}")
    print("="*70)

    # Save summary JSON
    with open('test_summary.json', 'w', encoding='utf-8') as f:
        json.dump({'results': RESULTS, 'timestamp': time.time()}, f, indent=2)
    print("Detailed results saved to test_summary.json")

if __name__ == '__main__':
    main()
