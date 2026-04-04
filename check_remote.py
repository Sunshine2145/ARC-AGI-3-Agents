#!/usr/bin/env python3
import subprocess
import os

os.chdir(r"C:\Users\pc\.openclaw\workspace\research\kaggle\competitions\arc-agi-3\data\ARC-AGI-3-Agents")

def run_git(args):
    result = subprocess.run(['git'] + args, capture_output=True, shell=False, timeout=15)
    return result.returncode, result.stdout, result.stderr

# Check remote
code, out, err = run_git(['remote', '-v'])
print("=== Remotes ===")
if code == 0:
    print(out.decode('utf-8', errors='replace'))
else:
    print(f"Error: {err.decode('utf-8', errors='replace')}")

# Check if push is needed (compare local vs remote)
code2, out2, err2 = run_git(['status', '-uno'])
print("\n=== Status vs Remote ===")
if code2 == 0:
    print(out2.decode('utf-8', errors='replace'))
else:
    print(f"Error: {err2.decode('utf-8', errors='replace')}")
