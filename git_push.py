#!/usr/bin/env python3
import subprocess
import os

os.chdir(r"C:\Users\pc\.openclaw\workspace\research\kaggle\competitions\arc-agi-3\data\ARC-AGI-3-Agents")

def run_git(args):
    result = subprocess.run(['git'] + args, capture_output=True, shell=False, timeout=30)
    return result.returncode, result.stdout, result.stderr

print("Pushing to remote...")
code, out, err = run_git(['push', 'origin', 'main'])
if code == 0:
    print("Push successful")
    print(out.decode('utf-8', errors='replace'))
else:
    print(f"Push failed: {err.decode('utf-8', errors='replace')}")
    print("\nNote: If authentication required, you may need to configure credentials")

# Verify
code2, out2, err2 = run_git(['status', '-sb'])
print("\nCurrent status:")
print(out2.decode('utf-8', errors='replace'))
