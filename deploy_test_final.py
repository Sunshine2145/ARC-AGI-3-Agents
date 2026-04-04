#!/usr/bin/env python3
"""Run AutoTarget once per game and capture output via file."""
import sys, subprocess, os
from pathlib import Path

games = ['bp35', 'ls20', 'ar25']
results = []

for game in games:
    print(f"\n[TEST] {game} starting...")
    cmd = [sys.executable, 'main.py', '--agent=autotarget', f'--game={game}']

    # Use Popen with pipes, but don't stream lines (avoid encoding issues)
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )

    try:
        stdout, _ = proc.communicate(timeout=200)
        # Decode with replacement for any invalid chars
        output = stdout.decode('utf-8', errors='replace')
    except subprocess.TimeoutExpired:
        proc.kill()
        stdout, _ = proc.communicate()
        output = stdout.decode('utf-8', errors='replace')
        print(f"TIMEOUT for {game}")

    # Save output
    outfile = f'{game}_deploy_full.txt'
    with open(outfile, 'wb') as f:  # write raw bytes to avoid re-encoding
        f.write(stdout)

    # Parse for detection lines by scanning text (not using decode for that)
    detection_lines = []
    for line in output.split('\n'):
        if 'Detected target (weighted):' in line:
            detection_lines.append(line.strip())

    final_target = None
    if detection_lines:
        import re
        m = re.search(r'Detected target \(weighted\): (\d+)', detection_lines[-1])
        if m:
            final_target = int(m.group(1))

    # Find recording
    rec_dir = Path('recordings')
    recs = list(rec_dir.glob(f'{game}-*.autotarget.*.recording.jsonl'))
    rec_name = None
    if recs:
        latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
        rec_name = latest.name

    expected = {'bp35':15, 'ls20':11, 'ar25':11}[game]
    success = (final_target == expected)

    results.append({
        'game': game,
        'expected': expected,
        'detected': final_target,
        'success': success,
        'recording': rec_name,
        'exit_code': proc.returncode,
        'detections_found': len(detection_lines)
    })

    print(f"[RESULT] {game}: detected={final_target}, expected={expected}, success={success}, rec={rec_name}")
    print(f"Output saved to {outfile}")

# Summary
print("\n" + "="*60)
print("FINAL SUMMARY")
for r in results:
    print(f"{r['game']}: expected={r['expected']}, detected={r['detected']}, {'PASS' if r['success'] else 'FAIL'}")
all_pass = all(r['success'] for r in results)
print(f"Overall: {'ALL PASS' if all_pass else 'SOME FAIL'}")

import json
with open('deploy_results.json', 'w') as f:
    json.dump({'results': results, 'ts': time.time()}, f, indent=2)
print("Saved JSON to deploy_results.json")
