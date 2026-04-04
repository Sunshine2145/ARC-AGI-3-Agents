#!/usr/bin/env python3
import subprocess
import os

os.chdir(r"C:\Users\pc\.openclaw\workspace\research\kaggle\competitions\arc-agi-3\data\ARC-AGI-3-Agents")

def run_git(args):
    result = subprocess.run(['git'] + args, capture_output=True, text=False)
    return result.returncode, result.stdout, result.stderr

# Git status
code, out, err = run_git(['status', '--porcelain'])
if code == 0:
    print("Modified files:")
    print(out.decode('utf-8', errors='replace'))
else:
    print(f"Git error: {err.decode('utf-8', errors='replace')}")
