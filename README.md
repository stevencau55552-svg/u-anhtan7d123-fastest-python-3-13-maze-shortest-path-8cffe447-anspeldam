# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/stevencau55552-svg/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447-anspeldam/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/stevencau55552-svg/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447-anspeldam/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Entry for the [make.fun bounty](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447):
for every maze in the input file, print the number of moves in a shortest
path from `S` to `E`, or `-1` when `E` cannot be reached.

## Approach

`main.py` (Python 3.13, standard library only) reads the whole input file as
bytes and splits it into mazes on the blank line between them. The search
strategy is picked per maze from its measured shape, because no single
search wins everywhere:

- A maze with no walls is answered directly with the Manhattan distance.
- A large maze with low wall density (open grids, pillar lattices, rooms,
  sparse random walls) is searched level by level over Python integers used
  as bit sets — one bit per cell, the whole frontier widened with a few
  shifts. The translated row separators act as a wall column, so shifts
  never wrap around an edge. If the frontier is still tiny after 16–32
  steps the maze is really a corridor, where bit sets would rescan the
  whole grid at every step, so the search falls back to the per-cell search.
- Other mazes use a bidirectional breadth-first search, one level at a
  time, always expanding the smaller frontier. It runs on a padded byte
  grid (row-separating newlines translated to `#`, plus one wall row above
  and below, so no move can wrap and the inner loop needs no bounds checks)
  with a single signed distance list for both sides (`+(d+1)` from `S`,
  `-(d+1)` from `E`, `0` unvisited), so meeting the other search is one
  sign test. Frontier buffers are reused between levels, and when a level
  first touches the other search the whole level is finished and the
  smallest meeting total is taken, so the answer is exact.
- If both bidirectional frontiers are still tiny after 1000 levels the maze
  is a perfect maze or long corridor, where a plain queue BFS visits far
  fewer cells, so the search is restarted that way.

Answers are written one per line, in maze order.
