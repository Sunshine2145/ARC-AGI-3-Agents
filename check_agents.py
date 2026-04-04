#!/usr/bin/env python3
import sys
sys.path.insert(0, '')
from agents import AVAILABLE_AGENTS
print("Available agents:")
for name in sorted(AVAILABLE_AGENTS.keys()):
    print(f"  {name}")
print(f"\n'autotarget' in AVAILABLE_AGENTS: {'autotarget' in AVAILABLE_AGENTS}")
print(f"AutoTarget class: {AVAILABLE_AGENTS.get('autotarget')}")
