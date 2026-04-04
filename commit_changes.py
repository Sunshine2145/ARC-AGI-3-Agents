#!/usr/bin/env python3
import subprocess
import os

os.chdir(r"C:\Users\pc\.openclaw\workspace\research\kaggle\competitions\arc-agi-3\data\ARC-AGI-3-Agents")

def run_git(args):
    result = subprocess.run(['git'] + args, capture_output=True, shell=False, timeout=15)
    return result.returncode, result.stdout, result.stderr

# Add specific files
files_to_add = [
    'agents/auto_target_agent.py',
    'ADAPTIVE_OBSERVATION_SUMMARY.md',
    'test_adaptive_ar25.py',
    'check_adaptive_all.py'
]

print("Adding files...")
for f in files_to_add:
    code, out, err = run_git(['add', f])
    if code == 0:
        print(f"  + {f}")
    else:
        print(f"  ! {f}: {err.decode('utf-8', errors='replace')}")

# Commit
commit_msg = "feat(autotarget): implement adaptive observation frame count\n\n- Add _last_detection_meta to store detection confidence\n- Adaptive logic: end observation when score>0.75 or gap>0.15\n- Validated on bp35, ls20, ar25 - all trigger early ending\n- Reduces observation from fixed 20 frames to ~10 frames"
code, out, err = run_git(['commit', '-m', commit_msg])
if code == 0:
    print("\nCommit created successfully")
    print(out.decode('utf-8', errors='replace'))
else:
    print(f"Commit failed: {err.decode('utf-8', errors='replace')}")

# Show latest commit
code2, out2, err2 = run_git(['log', '-1', '--oneline'])
if code2 == 0:
    print("\nLatest commit:")
    print(out2.decode('utf-8', errors='replace'))
