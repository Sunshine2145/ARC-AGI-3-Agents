#!/usr/bin/env python3
import subprocess, sys, time
from pathlib import Path

def run_test(game):
    cmd = [sys.executable, "-m", "main", f"--agent=autotarget", f"--game={game}"]
    print(f"\n{'='*60}")
    print(f"Testing AutoTarget on {game} at {time.strftime('%H:%M:%S')}")
    print(f"{'='*60}")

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
    try:
        for line in iter(proc.stdout.readline, ''):
            if line:
                output_lines.append(line.rstrip())
        proc.wait(timeout=180)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
        print(f"TIMEOUT for {game}")
    except Exception as e:
        print(f"Error: {e}")

    # Save output
    out_file = f"{game}_autotarget_test.txt"
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output_lines))

    # Check for detection messages
    detection_lines = [l for l in output_lines if "[AutoTarget] Detected target" in l]
    if detection_lines:
        print(f"\n✅ Target detection occurred in {game}:")
        for l in detection_lines[-3:]:  # Show last 3 detections
            print(f"   {l.strip()}")
    else:
        print(f"\n⚠️ No target detection found in {game} output")

    # Find latest recording
    rec_dir = Path("recordings")
    if rec_dir.exists():
        recs = list(rec_dir.glob(f"{game}-*.autotarget.*.recording.jsonl"))
        if recs:
            latest = sorted(recs, key=lambda x: x.stat().st_mtime)[-1]
            print(f"Recording: {latest.name} ({latest.stat().st_size // 1024} KB)")
        else:
            print("No autotarget recording found")

    print(f"Completed {game}, exit code: {proc.returncode}")
    return proc.returncode

# Test both games
for game in ['ar25', 'ls20']:
    run_test(game)

print("\n" + "="*60)
print("All tests completed")
print("="*60)
