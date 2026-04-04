#!/bin/bash
# Batch test all ARC AGI-3 games with heuristic agent
# Run from ARC-AGI-3-Agents directory

GAMES=(
  bp35 cd82 cn04 dc22 ft09 g50t ka59 lf52 lp85
  m0r0 r11l re86 s5i5 sb26 sc25 sk48 sp80 su15
  tn36 tr87 tu93 vc33 wa30
)

MAX_PER_GAME=120  # seconds

echo "Starting multi-game test..."
echo "Games: ${#GAMES[@]}"
echo ""

mkdir -p batch_logs
mkdir -p batch_recordings

for game in "${GAMES[@]}"; do
  echo "=== Testing $game ==="
  start=$(date +%s)

  uv run main.py --agent=heuristic --game=$game 2>&1 | tee "batch_logs/$game.log"

  # Check if recording created
  if ls recordings/${game}-*.recording.jsonl > /dev/null 2>&1; then
    latest=$(ls -t recordings/${game}-*.recording.jsonl | head -1)
    echo "Recording: $latest"
  else
    echo "No recording for $game"
  fi

  elapsed=$(( $(date +%s) - start ))
  echo "Time: ${elapsed}s"
  echo ""
done

echo "All done!"
echo "Logs in batch_logs/"
echo "Recordings in recordings/"
