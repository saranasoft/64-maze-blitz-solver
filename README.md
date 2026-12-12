# 64-Maze Blitz Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/saranasoft/64-maze-blitz-solver/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/saranasoft/64-maze-blitz-solver/reward.svg)

Entry for the [make.fun "64-Maze Blitz: Fastest Python Solver Wins" bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).

`main.py` (Python 3.13, standard library only) reads a batch of up to 64
grid mazes from `/input/<id>.in` and writes the exact shortest-path length
from `S` to `E` (or `-1`) for each maze to `/output/<id>.out`. With no
`/input` file it falls back to stdin/stdout.

## Approach

Hybrid exact BFS, dispatched per maze:

- **Bitboard bidirectional BFS** (default): the whole grid is one Python
  big int with stride `C+1`, so the padding column absorbs left/right
  wrap. Each BFS layer is four shifts and two ANDs. The grid graph is
  bipartite, so layer `d+1` only excludes layer `d-1` — no cumulative
  visited mask. Both ends expand in strict alternation; meetings are
  detected against the other side's current/previous layer, chosen by
  colour parity (one AND per layer). Bit order flips when `S` is in the
  first half so frontiers start at low bit positions. A boxed-in `E`
  exhausts its side in a few layers, so pocket mazes answer `-1` fast.
- **Cell BFS** for large low-density corridor mazes (perfect/serpentine,
  density ≈ 0.5, answers in the thousands of layers): level BFS over a
  padded `bytearray`, where a cell step beats a bitboard layer.

Parsing is bytes-level: rows are joined with the padding column,
translated to `0`/`1`, and parsed as one binary integer per maze.

## Verification

- Passes all three public examples (`ex1-brief`, `ex2-edges`,
  `p1-practice`) exactly.
- Fuzzed against a plain cell BFS on thousands of random mazes
  (sizes 2×2 to 120×120, wall densities 0–0.6): no mismatches.
- Practice test (40 mazes, ~212k cells): ~9 ms locally, versus the
  reference program's ~0.2 s on make.fun's graders.

## License

MIT
