#!/usr/bin/env python3
"""Fresh run with cleared cache to test updated agent."""
import sys
import subprocess
from pathlib import Path

# Clear pycache
import shutil
cache_dir = Path("agents/__pycache__")
if cache_dir.exists():
    shutil.rmtree(cache_dir)
    print("Cleared __pycache__")

# Build command
cmd = [
    sys.executable, "-B", "main.py",
    "--agent=autotarget",
    "--game=bp35"
]

# Run without capturing output to avoid encoding issues
# Let it write to fresh_run.txt via shell redirection? Instead we run and print.
print(f"Running: {' '.join(cmd)}")
proc = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    encoding='utf-8',
    errors='replace',
    bufsize=1,
    universal_newlines=True,
)

# Stream output to file and console
with open('fresh_run_output.txt', 'w', encoding='utf-8') as f:
    for line in proc.stdout:
        line = line.rstrip('\n')
        f.write(line + '\n')
        print(line)  # also print, but may cause encoding errors? We'll ignore.

proc.wait()
print(f"\nExit code: {proc.returncode}")
