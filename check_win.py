#!/usr/bin/env python3
"""Check final frame state of heuristic v2."""

import json

rec = 'recordings/ls20-9607627b.heuristic.heuristic.e01711f4-8b6e-4a07-b6f4-3a799d44feb8.recording.jsonl'

with open(rec) as f:
    lines = f.readlines()

last = json.loads(lines[-1])['data']
print("Final frame:")
print(f"  State: {last['state']}")
print(f"  Levels completed: {last['levels_completed']}")
print(f"  Win levels: {last['win_levels']}")
print(f"  Action count: {last['action_input']['id']} (should be last action taken)")

# Check if WIN condition met
is_win = last['levels_completed'] >= last['win_levels']
print(f"\nWIN condition achieved: {is_win} (completed {last['levels_completed']}/{last['win_levels']})")
