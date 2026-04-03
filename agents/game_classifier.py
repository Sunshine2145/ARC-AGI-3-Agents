#!/usr/bin/env python3
"""
Game Type Classifier for ARC AGI-3

Analyzes color distribution to infer game mechanics and adjust agent strategy.
"""

import numpy as np
from typing import Dict, Tuple


class GameClassifier:
    """Classify game type based on grid color statistics."""

    # Known game signatures (from analyzed data)
    SIGNATURES = {
        "ls20": {
            "wall_ratio": 0.63,  # value 4 occupies ~64%
            "wall_value": 4,
            "bg_value": 4,  # walls dominate
            "yellow_initial": 82,
            "yellow_rate": 2.0,
            "agent_value": 5,
            "type": "maze"
        },
        "ar25": {
            "wall_ratio": 0.011,  # walls ~1%
            "bg_value": 9,  # blue background
            "yellow_initial": 108,
            "yellow_rate": 1.0,
            "agent_value": 5,
            "type": "open"
        }
    }

    def __init__(self):
        self.current_type = "unknown"
        self.confidence = 0.0
        self.diagnostics: Dict = {}

    def extract_features(self, grid: np.ndarray) -> Dict:
        """Extract color distribution features from grid."""
        total = grid.size
        values, counts = np.unique(grid, return_counts=True)
        ratios = {int(v): c / total for v, c in zip(values, counts)}

        # Compute entropy
        probs = np.array([c/total for c in counts])
        entropy = -np.sum(probs * np.log2(probs + 1e-10))

        features = {
            "value_ratios": ratios,
            "wall_ratio": ratios.get(4, 0.0),
            "blue_ratio": ratios.get(9, 0.0),
            "yellow_count": int(np.sum(grid == 11)),
            "dominant_value": int(values[np.argmax(counts)]),
            "entropy": float(entropy),
            "unique_values": len(values)
        }
        return features

    def classify(self, grid: np.ndarray) -> str:
        """
        Classify game based on current grid.

        Returns:
            Game type string: "ls20", "ar25", or "unknown"
        """
        features = self.extract_features(grid)
        self.diagnostics = features

        wall_ratio = features["wall_ratio"]
        bg_value = features["dominant_value"]
        yellow_count = features["yellow_count"]

        # Score matches
        scores = {}
        for name, sig in self.SIGNATURES.items():
            score = 0
            # wall ratio check
            expected_wall = sig["wall_ratio"]
            wall_diff = abs(wall_ratio - expected_wall)
            score += max(0, 1.0 - wall_diff)  # 1 point for close match

            # dominant background check
            if bg_value == sig["bg_value"]:
                score += 1

            # yellow count sanity check (within ±50%)
            yellow_expected = sig["yellow_initial"]
            yellow_ratio = min(yellow_count / yellow_expected, yellow_expected / yellow_count) if yellow_count > 0 else 0
            score += yellow_ratio

            scores[name] = score

        # Pick best
        best = max(scores, key=scores.get)
        self.confidence = scores[best] / 3.0  # normalize to 0-1

        if self.confidence > 0.6:
            self.current_type = best
        else:
            self.current_type = "unknown"

        return self.current_type

    def get_strategy_hint(self) -> Dict:
        """Return recommended strategy parameters based on classification."""
        if self.current_type in self.SIGNATURES:
            sig = self.SIGNATURES[self.current_type]
            return {
                "use_bfs": sig["type"] == "maze",  # BFS for maze-type games
                "expected_yellow_rate": sig["yellow_rate"],
                "agent_value": sig["agent_value"],
                "confidence": self.confidence
            }
        else:
            # Default conservative: use BFS to handle unknown mazes
            return {
                "use_bfs": True,
                "expected_yellow_rate": 1.5,
                "agent_value": 5,
                "confidence": 0.0
            }
