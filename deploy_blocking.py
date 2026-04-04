#!/usr/bin/env python3
import subprocess, sys, json, time, re
from pathlib import Path

def run_game_blocking(game, expected, timeout=180):
    """Run game and wait for completion. Returns result dict."""
    print(f"\n=== {game} (target={expected}) ===")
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
        return {'game': game, 'expected': expected, 'detected': None, 'success': False, 'timeout': True}
    except Exception as e:
        print(f"ERROR: {e}")
        return {'game': game, 'expected': expected, 'detected': None, 'success': False, 'error': str(e)}

    # Save output
    raw_file = f'{game}_raw stdout.bin'
    with open(raw_file, 'wb') as f:
        f.write(result.stdout)

    # Decode for parsing
    output = result.stdout.decode('utf-8', errors='replace')

    # Parse detections
    detections = re.findall(r'Detected target \(weighted\): (\d+)', output)
    detected = int(detections[-1]) if detections else None

    # Check recording
    rec_dir = Path('recordings')
    recs = list(rec_dir.glob(f'{game}-*.autotarget.*.recording.jsonl'))
    rec_name = None
    if recs:
        latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
        rec_name = latest.name

    success = detected == expected if detected is not None else False
    print(f"Detected: {detected}, Expected: {expected} => {'PASS' if success else 'FAIL'}")
    print(f"Exit code: {result.returncode}")
    print(f"Recording: {rec_name}")

    return {
        'game': game,
        'expected': expected,
        'detected': detected,
        'success': success,
        'recording': rec_name,
        'exit_code': result.returncode,
        'timeout': False
    }

def main():
    print("="*70)
    print("AUTOTARGET DEPLOYMENT TEST - BLOCKING MODE")
    print("="*70)

    results = []
    for game, expected in [('bp35', 15), ('ls20', 11), ('ar25', 11)]:
        res = run_game_blocking(game, expected, timeout=180)
        results.append(res)
        time.sleep(3)  # brief pause

    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    for r in results:
        status = "PASS" if r['success'] else "FAIL"
        print(f"{r['game']}: expected={r['expected']}, detected={r.get('detected')}, {status}")

    all_pass = all(r['success'] for r in results)
    print(f"\nOverall: {'ALL TESTS PASSED' if all_pass else 'SOME TESTS FAILED'}")

    # Save results
    summary = {
        'timestamp': time.time(),
        'results': results,
        'overall_success': all_pass
    }
    with open('deployment_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    print("\nSaved deployment_summary.json")

if __name__ == '__main__':
    main()
