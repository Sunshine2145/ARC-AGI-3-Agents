#!/usr/bin/env python3
import subprocess, sys, json, time
from pathlib import Path

GAMES = ['ar25', 'ls20']  # Focus on these two
RESULTS = []

def analyze_recording(rec_path, expected_target):
    """Analyze if autotarget would detect the correct target."""
    try:
        with open(rec_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        if len(lines) < 10:
            return None, "Too few frames"

        # Use first 30 frames for detection simulation
        def count_vals(grid):
            c = {}
            for row in grid:
                for v in row:
                    c[v] = c.get(v, 0) + 1
            return c

        hist = []
        for i in range(min(30, len(lines))):
            d = json.loads(lines[i])
            if "frame" in d["data"] and d["data"]["frame"]:
                hist.append((i, count_vals(d["data"]["frame"][0])))

        if len(hist) < 3:
            return None, "Not enough valid frames"

        first = hist[0][1]
        last = hist[-1][1]
        all_vals = set(first.keys()) | set(last.keys())
        net = {v: last.get(v,0)-first.get(v,0) for v in all_vals}

        dir_scores = {}
        for v in all_vals:
            vals = [h[1].get(v,0) for h in hist]
            dec = sum(1 for i in range(1,len(vals)) if vals[i] < vals[i-1])
            inc = sum(1 for i in range(1,len(vals)) if vals[i] > vals[i-1])
            dir_scores[v] = {
                'dec_ratio': dec/(len(vals)-1),
                'inc_ratio': inc/(len(vals)-1),
                'net': net[v],
                'final': last.get(v,0),
                'init': first.get(v,0)
            }

        candidates = []
        for v, s in dir_scores.items():
            if abs(s['net']) < 2:
                continue
            trend = max(s['dec_ratio'], s['inc_ratio'])
            if trend >= 0.6:
                candidates.append((v, trend, s['net']))

        if not candidates:
            return None, "No candidates"

        import math
        scored = []
        for v, trend, change in candidates:
            init = dir_scores[v]['init']
            rel = abs(change) / max(init, 1)
            rel = min(rel, 1.0)
            score = 0.5 * trend + 0.5 * rel
            scored.append((v, score, trend, change, rel))
        scored.sort(key=lambda x: x[1], reverse=True)

        detected = scored[0][0]
        success = (detected == expected_target)
        return detected, success, scored[0]

    except Exception as e:
        return None, str(e)

for game in GAMES:
    print(f"\n{'='*60}")
    print(f"Testing AutoTarget on {game}")
    print(f"{'='*60}")

    # Determine expected target based on prior analysis
    # ls20 and ar25 both have yellow (11) as target
    expected = 11

    # Run the agent
    cmd = [sys.executable, "-m", "main", "--agent=autotarget", f"--game={game}"]
    print(f"Starting test at {time.strftime('%H:%M:%S')}...")

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding='utf-8',
        errors='replace',
        bufsize=1,
        universal_newlines=True,
    )

    # Stream output (limited)
    line_count = 0
    detection_count = 0
    try:
        for line in iter(proc.stdout.readline, ''):
            line_count += 1
            if "[AutoTarget] Detected target" in line:
                detection_count += 1
                print(f"DETECTION #{detection_count}: {line.strip()}")
            # Only print first 50 lines to avoid clutter
            if line_count <= 50:
                print(line.rstrip())
        proc.wait(timeout=180)
    except subprocess.TimeoutExpired:
        proc.kill()
        print("TIMEOUT")

    print(f"\nTest complete. Exit code: {proc.returncode}")

    # Find and analyze recording
    rec_dir = Path("recordings")
    recs = list(rec_dir.glob(f"{game}-*.autotarget.*.recording.jsonl"))
    if recs:
        latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
        print(f"Recording: {latest.name}")

        detected, success, details = analyze_recording(latest, expected)

        if detected is not None:
            print(f"Analysis: Detected={detected}, Expected={expected}, Success={success}")
            if isinstance(details, tuple) and len(details) >= 5:
                score, trend, change, rel = details[1], details[2], details[3], details[4]
                print(f"  Score={score:.3f}, trend={trend:.2f}, Δ{change:+d}, rel={rel:.3f}")
        else:
            print(f"Analysis failed: {success}")  # success field contains error

        RESULTS.append({
            'game': game,
            'expected': expected,
            'detected': detected,
            'success': success if isinstance(success, bool) else False,
            'recording': latest.name
        })
    else:
        print("No recording found")
        RESULTS.append({'game': game, 'expected': expected, 'detected': None, 'success': False})

print("\n" + "="*60)
print("SUMMARY")
print("="*60)
for r in RESULTS:
    status = "✅ PASS" if r['success'] else "❌ FAIL"
    print(f"{r['game']}: Expected={r['expected']}, Detected={r['detected']} {status}")

all_pass = all(r['success'] for r in RESULTS)
print(f"\nOverall: {'ALL TESTS PASSED' if all_pass else 'SOME TESTS FAILED'}")
