#!/usr/bin/env python3
import subprocess
import sys

def git_cmd(args):
    cmd = ['git'] + args
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, '', str(e)

code, out, err = git_cmd(['status'])
print(out if code == 0 else f"Error: {err}")
