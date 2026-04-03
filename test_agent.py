#!/usr/bin/env python
"Test if heuristic agent is discoverable"

from agents import AVAILABLE_AGENTS

print("Available agents:")
for name in sorted(AVAILABLE_AGENTS.keys()):
    print(f"  - {name}")

if 'heuristic' in AVAILABLE_AGENTS:
    print("\n[OK] Heuristic agent is registered!")
else:
    print("\n[FAIL] Heuristic agent NOT found")
