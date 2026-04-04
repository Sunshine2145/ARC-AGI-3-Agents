#!/usr/bin/env python3
import subprocess
import os

os.chdir(r"C:\Users\pc\.openclaw\workspace\research\kaggle\competitions\arc-agi-3\data\ARC-AGI-3-Agents")

def run_git(args):
    result = subprocess.run(['git'] + args, capture_output=True, shell=False, timeout=10)
    return result.returncode, result.stdout, result.stderr

# Show recent commits
code, out, err = run_git(['log', '-2', '--oneline'])
print("=== Recent Commits (Local) ===")
if code == 0:
    print(out.decode('utf-8', errors='replace'))
else:
    print(f"Error: {err.decode('utf-8', errors='replace')}")

# Show commit details of latest
code2, out2, err2 = run_git(['show', '--stat', 'HEAD'])
print("\n=== Latest Commit Details ===")
if code2 == 0:
    print(out2.decode('utf-8', errors='replace'))
else:
    print(f"Error: {err2.decode('utf-8', errors='replace')}")

print("\n=== Push Instructions ===")
print("To publish these changes to GitHub, run:")
print("  git push origin main")
print("\nIf authentication is required, ensure you have:")
print("  - Git Credential Manager configured, OR")
print("  - Personal Access Token stored for https://github.com")
