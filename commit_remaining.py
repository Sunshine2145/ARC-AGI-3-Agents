#!/usr/bin/env python3
import subprocess
import os

os.chdir(r"C:\Users\pc\.openclaw\workspace\research\kaggle\competitions\arc-agi-3\data\ARC-AGI-3-Agents")

def run_git(args):
    result = subprocess.run(['git'] + args, capture_output=True, shell=False, timeout=15)
    return result.returncode, result.stdout, result.stderr

# Get modified files
code, out, err = run_git(['status', '--porcelain'])
if code == 0:
    lines = out.decode('utf-8', errors='replace').strip().split('\n')
    modified = [line.split()[1] for line in lines if line.strip() and line[0] in ' M?']
    print("Modified/untracked files to add:")
    for f in modified:
        print(f"  {f}")
else:
    print(f"Error: {err.decode('utf-8', errors='replace')}")
    modified = []

# Add all modified files
if modified:
    print("\nAdding files...")
    code, out, err = run_git(['add'] + modified)
    if code == 0:
        print(f"Added {len(modified)} files")
    else:
        print(f"Add failed: {err.decode('utf-8', errors='replace')}")

# Commit
commit_msg = "chore: finalize test scripts and analysis utilities\n\n- Add various validation and analysis scripts\n- Update __init__.py for agent exports\n- Maintain development utilities"
code, out, err = run_git(['commit', '-m', commit_msg])
if code == 0:
    print("\nCommitted additional files")
    print(out.decode('utf-8', errors='replace'))
else:
    print(f"Commit failed: {err.decode('utf-8', errors='replace')}")

# Show latest commit
code2, out2, err2 = run_git(['log', '-1', '--oneline'])
if code2 == 0:
    print("\nLatest commit:")
    print(out2.decode('utf-8', errors='replace'))
