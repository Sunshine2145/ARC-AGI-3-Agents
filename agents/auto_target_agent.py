#!/usr/bin/env python3
"""
Auto-targeting agent: identifies objective color by tracking changes across frames.
"""

import random
from typing import Any, List, Tuple
import numpy as np
from arcengine import FrameData, GameAction, GameState
from .agent import Agent


class AutoTarget(Agent):
    """Heuristic agent that auto-detects the target color by monitoring changes."""

    MAX_ACTIONS = 80

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.recent_positions: List[Tuple[int, int]] = []
        self.max_recent = 10
        self.target_color = None  # Will be detected after first few frames
        self.agent_value = 5
        self.wall_value = 4
        self.observation_frames = 20  # observe before committing to target (increased for better trend detection)
        self.color_history = []  # list of (frame_idx, value_counts)

    @property
    def name(self) -> str:
        return f"{super().name}.autotarget"

    def is_done(self, frames: List[FrameData], latest_frame: FrameData) -> bool:
        return any([
            latest_frame.state is GameState.WIN,
            len(frames) >= self.MAX_ACTIONS,
        ])

    def _find_agent(self, grid: np.ndarray) -> Tuple[int, int]:
        positions = np.where(grid == self.agent_value)
        if len(positions[0]) > 0:
            return (int(positions[0][0]), int(positions[1][0]))
        return (grid.shape[0] // 2, grid.shape[1] // 2)

    def _extract_color_counts(self, grid: np.ndarray) -> dict:
        values, counts = np.unique(grid, return_counts=True)
        return {int(v): int(c) for v, c in zip(values, counts)}

    def _detect_target_color(self) -> int | None:
        """Analyze color_history to find which color is the objective.

        Supports both decrease patterns (collectibles) and increase patterns (spawners).
        Uses multiple heuristics to identify the true target.
        """
        if len(self.color_history) < 3:
            return None

        # Use middle frame as baseline to detect directional changes
        mid_idx = len(self.color_history) // 2
        first_counts = self.color_history[0][1]
        mid_counts = self.color_history[mid_idx][1]
        last_counts = self.color_history[-1][1]

        # Compute net changes
        all_vals = set(first_counts.keys()) | set(last_counts.keys())
        net_changes = {}
        for v in all_vals:
            delta = last_counts.get(v, 0) - first_counts.get(v, 0)
            net_changes[v] = delta

        # Also compute directional consistency (is it consistently decreasing/increasing?)
        direction_scores = {}
        for v in all_vals:
            values = [ch[1].get(v, 0) for ch in self.color_history]
            # Count monotonic decreases
            decreases = sum(1 for i in range(1, len(values)) if values[i] < values[i-1])
            increases = sum(1 for i in range(1, len(values)) if values[i] > values[i-1])
            direction_scores[v] = {
                'decrease_ratio': decreases / (len(values)-1),
                'increase_ratio': increases / (len(values)-1),
                'net_change': net_changes[v],
                'final_count': last_counts.get(v, 0),
                'initial_count': first_counts.get(v, 0)
            }

        # Debug output
        print(f"\n[AutoTarget] Color analysis (history_len={len(self.color_history)}):")
        # Show top 5 most changed values
        sorted_by_abs = sorted(net_changes.items(), key=lambda x: abs(x[1]), reverse=True)[:5]
        for v, delta in sorted_by_abs:
            scores = direction_scores[v]
            print(f"  {v}: Δ{delta:+d}, init={scores['initial_count']}, final={scores['final_count']}, " +
                  f"dec_ratio={scores['decrease_ratio']:.2f}, inc_ratio={scores['increase_ratio']:.2f}")

        # Heuristic 1: Look for colors with strong directional trend (monotonic)
        candidates = []
        for v, scores in direction_scores.items():
            # Must have at least some change
            if abs(scores['net_change']) < 2:
                continue
            # Check for strong trend (decrease or increase)
            trend_strength = max(scores['decrease_ratio'], scores['increase_ratio'])
            if trend_strength >= 0.6:  # At least 60% of frames moving same direction
                candidates.append((v, trend_strength, scores['net_change']))

        if candidates:
            # Weighted scoring: 40% trend, 40% relative change, 20% direction bonus (decreasing favored)
            import math
            scored = []
            for v, trend, change in candidates:
                s = direction_scores[v]
                init = s['initial_count']
                rel_change = abs(change) / max(init, 1)
                rel_change = min(rel_change, 1.0)

                # Direction bonus: decreasing targets are more common; boost if dec_ratio > inc_ratio
                dec_ratio = s['decrease_ratio']
                inc_ratio = s['increase_ratio']
                direction_bonus = 0.2 if dec_ratio > inc_ratio else 0.0

                # Composite score: 40% trend + 40% rel_change + 20% direction_bonus
                score = 0.4 * trend + 0.4 * rel_change + direction_bonus
                scored.append((v, score, trend, change, rel_change, direction_bonus))
                print(f"  Candidate {v}: trend={trend:.2f}, rel={rel_change:.3f}, dir_bonus={direction_bonus:.1f}, score={score:.3f}")

            scored.sort(key=lambda x: x[1], reverse=True)
            best = scored[0]

            # Tie-breaker: if top two scores are very close (<0.02), and the leader has no direction bonus,
            # consider switching to the decreasing candidate (if exists)
            if len(scored) >= 2:
                second = scored[1]
                if (best[1] - second[1]) < 0.02 and best[5] == 0.0:
                    # Check if second has direction bonus
                    if second[5] > 0:
                        print(f"[AutoTarget] Tie-break: switching from {best[0]} to {second[0]} (decreasing, bonus)")
                        best = second

            detected_color = best[0]
            # Store metadata for adaptive observation
            self._last_detection_meta = {
                'color': detected_color,
                'score': best[1],
                'trend': best[2],
                'change': best[3],
                'rel_change': best[4],
                'dir_bonus': best[5],
                'gap': best[1] - scored[1][1] if len(scored) >= 2 else 1.0,
                'candidates': [(v, sc, tr, ch, rel, db) for v, sc, tr, ch, rel, db in scored[:3]]
            }

            print(f"[AutoTarget] Detected target (weighted): {detected_color} (score={best[1]:.3f}, trend={best[2]:.2f}, Δ{best[3]:+d})")
            return detected_color

        # Heuristic 2: Agent trace color (value 5 in bp35, often increasing) - ignore
        # Heuristic 3: Background colors (usually very common, slight change) - ignore

        # Fallback: largest absolute change (but filter out obviously background values)
        valid_changes = [(v, d) for v, d in net_changes.items()
                        if abs(d) >= 3 and  # At least 3 pixel change
                        direction_scores[v]['final_count'] < 1000]  # Not massive background
        if valid_changes:
            valid_changes.sort(key=lambda x: abs(x[1]), reverse=True)
            print(f"[AutoTarget] Fallback (largest change): {valid_changes[0][0]} Δ{valid_changes[0][1]:+d}")
            return valid_changes[0][0]

        # Last resort: yellow 11, but only if it exists and changed
        if 11 in net_changes and net_changes[11] != 0:
            print(f"[AutoTarget] Last resort: yellow 11 Δ{net_changes[11]:+d}")
            return 11

        return None

    def _manhattan_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def _choose_move_towards(self, agent: Tuple[int, int], target: Tuple[int, int]) -> GameAction:
        dy = target[0] - agent[0]
        dx = target[1] - agent[1]
        if abs(dy) >= abs(dx):
            return GameAction.ACTION2 if dy > 0 else GameAction.ACTION1
        else:
            return GameAction.ACTION4 if dx > 0 else GameAction.ACTION3

    def choose_action(
        self, frames: List[FrameData], latest_frame: FrameData
    ) -> GameAction:
        grid = np.array(latest_frame.frame[0])

        if latest_frame.state in [GameState.NOT_PLAYED, GameState.GAME_OVER]:
            # Reset internal state on game over or fresh start
            self.color_history.clear()
            self.target_color = None
            return GameAction.RESET

        # During observation phase, collect color stats
        if len(self.color_history) < self.observation_frames:
            counts = self._extract_color_counts(grid)
            self.color_history.append((len(frames), counts))
            # Keep only recent window
            if len(self.color_history) > self.observation_frames:
                self.color_history.pop(0)
            # If we have enough, try to detect target
            if len(self.color_history) >= 3:
                self.target_color = self._detect_target_color()
                if self.target_color is not None:
                    print(f"[AutoTarget] Detected target color: {self.target_color}")
                    # Adaptive observation: if confidence is high, reduce observation_frames to end phase early
                    meta = getattr(self, '_last_detection_meta', None)
                    if meta and len(self.color_history) >= 10:  # minimum frames
                        # Confidence criteria: high score (>0.75) or clear gap (>0.15)
                        if meta['score'] > 0.75 or meta.get('gap', 0) > 0.15:
                            self.observation_frames = len(self.color_history)
                            print(f"[AutoTarget] Adaptive: ending observation early at {self.observation_frames} frames (score={meta['score']:.3f}, gap={meta.get('gap',0):.3f})")
            # Still observing: move randomly to generate changes
            random_action = random.choice([
                GameAction.ACTION1, GameAction.ACTION2,
                GameAction.ACTION3, GameAction.ACTION4
            ])
            return random_action

        # After observation, target_color must be set
        if self.target_color is None:
            # Fallback to yellow if not detected
            self.target_color = 11

        agent_pos = self._find_agent(grid)

        # Find cells with target color
        targets = np.where(grid == self.target_color)
        if len(targets[0]) == 0:
            # No targets visible, explore randomly
            random_action = random.choice([
                GameAction.ACTION1, GameAction.ACTION2,
                GameAction.ACTION3, GameAction.ACTION4
            ])
            random_action.reasoning = f"No target color {self.target_color} visible"
            return random_action

        target_list = list(zip(targets[0].tolist(), targets[1].tolist()))
        nearest = min(target_list, key=lambda t: self._manhattan_distance(agent_pos, t))
        action = self._choose_move_towards(agent_pos, nearest)
        action.reasoning = {
            "strategy": "auto_target",
            "target_color": self.target_color,
            "target": nearest,
            "distance": self._manhattan_distance(agent_pos, nearest)
        }
        return action
