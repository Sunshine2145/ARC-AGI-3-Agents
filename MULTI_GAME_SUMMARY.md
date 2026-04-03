# Multi-Game Exploration Summary

## Games Discovered
23 games available in environment_files: ls20, ar25, bp35, cd82, cn04, dc22, ft09, g50t, ka59, lf52, lp85, m0r0, r11l, re86, s5i5, sb26, sc25, sk48, sp80, su15, tn36, tr87, tu93, vc33, wa30.

Tested: ls20, ar25.

## ar25 Mechanics (vs ls20)

| Value | ls20 Meaning | ar25 Meaning |
|-------|--------------|--------------|
| 4     | Wall (63.7%) | Minor (45) |
| 5     | Agent (439)  | Agent trace (104, growing) |
| 9     | Blue (45)    | Background mass (3645) |
| 11    | Yellow (82)  | Collectible (108) |
| 10    | -            | Static (189) |

## Yellow Dynamics

- ls20: rate 2/frame, yellow -> gray (3)
- ar25: rate 1/frame, yellow -> black (5)
- Both show conservation: yellow loss equals target color gain

## Agent Performance

BFS agent works on ar25 without modification.
Reduction rate matches greedy (~0.97/frame).

## Conclusion

Yellow (11) appears universal as collectible target across games.
Game-specific parameters vary; agent may need per-game calibration.
