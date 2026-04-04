#!/usr/bin/env python3
"""Simple sequential test of AutoTarget on three games."""
import subprocess, sys, json, time
from pathlib import Path

games = ['bp35', 'ls20', 'ar25']
results = []

for game in games:
    print(f"\n=== Testing {game} ===")
    cmd = [sys.executable, "-B", "main.py", "--agent=autotarget", f"--game={game}"]
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding='utf-8',
        errors='replace',
        bufsize=1,
        universal_newlines=True,
    )

    lines = []
    detections = []
    try:
        for line in iter(proc.stdout.readline, ''):
            lines.append(line.rstrip())
            if "[AutoTarget] Detected target" in line:
                detections.append(line.strip())
                print(line.strip())
        proc.wait(timeout=180)
    except Exception as e:
        print(f"Error: {e}")
        proc.kill()

    # Save output
    with open(f'{game}_deploy_log.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    # Parse final detection
    final_target = None
    if detections:
        import re
        m = re.search(r'Detected target \(weighted\): (\d+)', detections[-1])
        if m:
            final_target = int(m.group(1))

    # Find recording
    recs = list(Path("recordings").glob(f"{game}-*.autotarget.*.recording.jsonl"))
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
        'exit_code': proc.returncode
    })

    print(f"Completed {game}: detected={final_target}, success={success}")
    time.sleep(3)

# Summary
print("\n=== SUMMARY ===")
for r in results:
    print(f"{r['game']}: expected={r['expected']}, detected={r['detected']}, {'PASS' if r['success'] else 'FAIL'}")
all_pass = all(r['success'] for r in results)
print(f"\nOverall: {'ALL PASS' if all_pass else 'SOME FAIL'}")

with open('deploy_summary.json', 'w') as f:
    json.dump({'results': results, 'timestamp': time.time()}, f, indent=2)
