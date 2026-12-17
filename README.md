# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/stevencau55552-svg/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447-anspeldam/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/stevencau55552-svg/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447-anspeldam/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Entry for the [make.fun bounty](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447):
for every maze in the input file, print the number of moves in a shortest
path from `S` to `E`, or `-1` when `E` cannot be reached.

## Approach

`main.py` (Python 3.13, standard library only) reads the whole input file as
bytes and splits it into mazes on the blank line between them. Each maze is
solved with a bidirectional breadth-first search, one level at a time,
always expanding the smaller frontier:

- The row-separating newline bytes are translated to `#`, which turns them
  into a wall column; one extra wall row above and below the grid means no
  move can ever wrap around an edge, so the inner loop needs no bounds
  checks.
- A single signed distance list marks both searches (`+(d+1)` from `S`,
  `-(d+1)` from `E`, `0` unvisited), so meeting the other search is one
  sign test and the exact path length is recovered from the stored values.
- Frontier buffers are reused between levels instead of allocating a new
  list per level, which keeps long narrow corridors cheap.
- When a level first touches the other search, the whole level is finished
  and the smallest meeting total is taken, so the answer is exact.

Answers are written one per line, in maze order.
