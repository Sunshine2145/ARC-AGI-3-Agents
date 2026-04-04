#!/usr/bin/env python3
"""Deployment test for improved AutoTarget."""
import subprocess, sys, time, json, re
from pathlib import Path

def test_game(game, expected, timeout=180):
    print(f"\n=== {game} (target={expected}) ===")
    cmd = [sys.executable, 'main.py', '--agent=autotarget', f'--game={game}']
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        out, _ = proc.communicate(timeout=timeout)
        out = out.decode('utf-8', errors='replace')
    except subprocess.TimeoutExpired:
        proc.kill()
        out, _ = proc.communicate()
        out = out.decode('utf-8', errors='replace')
        print("TIMEOUT")

    # Save log
    with open(f'{game}_improved_log.txt', 'wb') as f:
        f.write(out.encode('utf-8'))

    # Extract last detection
    detections = re.findall(r'Detected target \(weighted\): (\d+)', out)
    detected = int(detections[-1]) if detections else None
    success = (detected == expected)

    # Recording?
    recs = list(Path('recordings').glob(f'{game}-*.autotarget.*.recording.jsonl'))
    rec = sorted(recs, key=lambda x: x.stat().st_mtime)[-1].name if recs else 'None'

    print(f"Detected: {detected}, success: {success}")
    print(f"Recording: {rec}")
    return {'game': game, 'expected': expected, 'detected': detected, 'success': success, 'recording': rec, 'exit': proc.returncode}

results = []
for g, exp in [('bp35', 15), ('ls20', 11), ('ar25', 11)]:
    res = test_game(g, exp)
    results.append(res)
    time.sleep(2)

print("\n" + "="*60)
for r in results:
    print(f"{r['game']}: expected={r['expected']}, detected={r['detected']}, {'PASS' if r['success'] else 'FAIL'}")
all_pass = all(r['success'] for r in results)
print(f"Overall: {'ALL PASS' if all_pass else 'SOME FAIL'}")

with open('improved_deploy_results.json', 'w') as f:
    json.dump({'results': results, 'ts': time.time()}, f, indent=2)
