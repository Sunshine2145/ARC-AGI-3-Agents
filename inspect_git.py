#!/usr/bin/env python3
import subprocess
import os
import sys

# Change to repository
repo = r"C:\Users\pc\.openclaw\workspace\research\kaggle\competitions\arc-agi-3\data\ARC-AGI-3-Agents"
os.chdir(repo)

# Run git commands with shell=False to avoid encoding issues
try:
    # Status
    result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, shell=False, timeout=10)
    if result.returncode == 0:
        print("=== Git Status ===")
        try:
            print(result.stdout.decode('utf-8', errors='replace'))
        except:
            print(result.stdout)
    else:
        print(f"Status error: {result.stderr}")

    # Diff for auto_target_agent.py
    result2 = subprocess.run(['git', 'diff', 'agents/auto_target_agent.py'], capture_output=True, shell=False, timeout=10)
    if result2.returncode == 0:
        print("\n=== Diff (auto_target_agent.py) ===")
        try:
            print(result2.stdout.decode('utf-8', errors='replace'))
        except:
            print(result2.stdout)
    else:
        print(f"Diff error: {result2.stderr}")

except Exception as e:
    print(f"Exception: {e}")
