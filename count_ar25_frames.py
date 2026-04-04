from pathlib import Path
import json

rec = Path("recordings/ar25-e3c63847.heuristic.heuristic.e37c7d53-03a7-4c32-8156-b5e0b51eec9d.recording.jsonl")
with open(rec, 'r', encoding='utf-8') as f:
    total = len(f.readlines())
print(f"Total lines: {total}")

valid = 0
for line in open(rec, 'r', encoding='utf-8'):
    try:
        d = json.loads(line)
        if "frame" in d["data"] and d["data"]["frame"]:
            valid += 1
    except:
        continue
print(f"Valid frames: {valid}")
