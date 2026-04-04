#!/usr/bin/env python3
"""Full deployment test with stable output handling."""
import subprocess
import sys
import json
import time
import re
from pathlib import Path

def run_autotarget_game(game, expected_target, timeout=200):
    """Run AutoTarget on a game and return results."""
    print(f"\n{'='*70}")
    print(f"TESTING: {game} (expected target: {expected_target})")
    print(f"{'='*70}")

    cmd = [sys.executable, '-B', 'main.py', '--agent=autotarget', f'--game={game}']

    # Start process
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        bufsize=0,  # unbuffered
    )

    # Read output in chunks (avoid line buffering issues)
    try:
        stdout, _ = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        stdout, _ = proc.communicate()
        print(f"TIMEOUT after {timeout}s")

    # Decode with errors='replace' to handle any encoding issues
    output = stdout.decode('utf-8', errors='replace')

    # Save raw output (bytes to avoid re-encoding issues)
    out_file_bytes = f'{game}_output.raw'
    with open(out_file_bytes, 'wb') as f:
        f.write(stdout)

    # Also save decoded text for analysis
    out_file_txt = f'{game}_output.txt'
    with open(out_file_txt, 'w', encoding='utf-8', errors='replace') as f:
        f.write(output)

    # Parse for detections using regex on decoded text
    detections = re.findall(r'Detected target \(weighted\): (\d+)', output)
    final_target = int(detections[-1]) if detections else None

    # Find recording file
    rec_dir = Path('recordings')
    recs = list(rec_dir.glob(f'{game}-*.autotarget.*.recording.jsonl'))
    recording_name = None
    if recs:
        latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
        recording_name = latest.name

    success = final_target == expected_target if final_target is not None else False

    result = {
        'game': game,
        'expected': expected_target,
        'detected': final_target,
        'success': success,
        'detections_count': len(detections),
        'recording': recording_name,
        'exit_code': proc.returncode,
        'output_files': {'raw': out_file_bytes, 'text': out_file_txt}
    }

    status = "PASS" if success else "FAIL"
    print(f"\nResult: detected={final_target}, expected={expected_target} => {status}")
    print(f"Recording: {recording_name}")
    print(f"Exit code: {proc.returncode}")
    return result

def main():
    print("="*70)
    print("AUTOTARGET DEPLOYMENT TEST")
    print("Testing on bp35, ls20, ar25")
    print("="*70)

    results = []
    test_config = [
        ('bp35', 15),
        ('ls20', 11),
        ('ar25', 11)
    ]

    for game, expected in test_config:
        try:
            res = run_autotarget_game(game, expected)
            results.append(res)
        except Exception as e:
            print(f"Error running {game}: {e}")
            results.append({
                'game': game,
                'expected': expected,
                'detected': None,
                'success': False,
                'error': str(e)
            })
        # Small pause between tests
        time.sleep(3)

    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    for r in results:
        status = "PASS" if r.get('success', False) else "FAIL"
        print(f"{r['game']}: expected={r['expected']}, detected={r.get('detected')}, {status}")

    all_pass = all(r.get('success', False) for r in results)
    print(f"\nOverall: {'ALL TESTS PASSED' if all_pass else 'SOME TESTS FAILED'}")

    # Save summary
    summary = {
        'timestamp': time.time(),
        'results': results,
        'overall_success': all_pass
    }
    with open('deployment_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    print("\nDetailed results saved to deployment_summary.json")
    print("="*70)

if __name__ == '__main__':
    main()
