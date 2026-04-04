#!/usr/bin/env python3
import subprocess, sys, time, os
from pathlib import Path

def quick_test(game, expected, max_frames=100):
    print(f"\n[TEST] {game} (target={expected})")
    # Use -B to avoid writing .pyc
    cmd = [sys.executable, '-B', 'main.py', '--agent=autotarget', f'--game={game}']

    # Start process and capture stdout/stderr
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        bufsize=1,
        universal_newlines=False  # Get bytes
    )

    # Read first lines to see early detection
    lines = []
    try:
        # Read up to max_frames lines or until process ends
        for _ in range(max_frames):
            line = proc.stdout.readline()
            if not line:
                break
            lines.append(line)
            # Early exit if we see final scorecard closing
            if b'Finishing:' in line or b'Closed scorecard' in line:
                break
        # Wait for process to finish (with timeout)
        try:
            proc.wait(timeout=180)
        except subprocess.TimeoutExpired:
            proc.kill()
            print(f"  TIMEOUT")
            return {'game': game, 'detected': None, 'success': False}
    except Exception as e:
        proc.kill()
        print(f"  ERROR: {e}")
        return {'game': game, 'detected': None, 'success': False}

    # Decode lines (some may be partial; join then decode)
    output_bytes = b''.join(lines)
    try:
        output = output_bytes.decode('utf-8', errors='replace')
    except:
        output = str(output_bytes)

    # Save raw bytes
    with open(f'{game}_raw_output.bin', 'wb') as f:
        f.write(output_bytes)

    # Find detections
    import re
    detections = re.findall(r'Detected target \(weighted\): (\d+)', output)
    final_target = int(detections[-1]) if detections else None

    # Check recording
    rec_dir = Path('recordings')
    recs = list(rec_dir.glob(f'{game}-*.autotarget.*.recording.jsonl'))
    if recs:
        latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
        print(f"  Recording: {latest.name}")
        # Count frames quickly
        try:
            with open(latest, 'rb') as f:
                frame_count = sum(1 for _ in f)
            print(f"  Frames: {frame_count}")
        except:
            pass

    success = final_target == expected if final_target is not None else False
    print(f"  Detected: {final_target}, Success: {success}")
    return {'game': game, 'expected': expected, 'detected': final_target, 'success': success}

# Run tests
results = []
for game, expected in [('bp35', 15), ('ls20', 11), ('ar25', 11)]:
    res = quick_test(game, expected)
    results.append(res)
    time.sleep(5)  # pause between tests

print("\n=== FINAL RESULTS ===")
for r in results:
    print(f"{r['game']}: expected={r['expected']}, detected={r['detected']}, {'PASS' if r['success'] else 'FAIL'}")

all_pass = all(r['success'] for r in results)
print(f"Overall: {'ALL PASS' if all_pass else 'SOME FAIL'}")

import json
with open('quick_test_results.json', 'w') as f:
    json.dump({'results': results, 'ts': time.time()}, f, indent=2)
