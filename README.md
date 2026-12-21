# maze-shortest-path-v5

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/tungviperls-rgb/maze-shortest-path-v5/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/tungviperls-rgb/maze-shortest-path-v5/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fastest Python 3.13 maze shortest-path solver. For every maze in the
input file it writes the number of moves in a shortest path from `S` to
`E`, or `-1` when `E` cannot be reached.

Two searches share the work, chosen per maze by size, wall density and
Manhattan distance: a level-by-level BFS over one big integer used as a
bitset (one bit per cell, the newline bit kept 0 so moves never wrap),
for large low-density mazes, with a level cap and a thin-frontier abort
that hand over to the other search; and a bidirectional BFS over a
padded bytearray that always expands the smaller frontier, for
everything else. Adjacent `S`/`E`, wall-free grids and walled-in
endpoints are answered directly.

## Run

```sh
python3 -P -s main.py
```

It reads the single `<id>.in` file in `/input` (or
`$MAKEFUN_INPUT_DIR`) — one or more mazes separated by an empty line —
and writes one answer per line to `<id>.out` in `/output` (or
`$MAKEFUN_OUTPUT_DIR`).

<sub>Entered on [make.fun](https://make.fun/?ref=hvyk3bng&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
