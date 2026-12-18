# futoshiki-blitz-solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/uangh66/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/uangh66/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fast Futoshiki solver in pure Python (standard library only) for batches of
up to 32 puzzles, grid sizes 4–8. Each cell carries a bitmask domain;
propagation combines inequality-chain value bounds, arc consistency on the
`<` clues, singleton elimination across row/column peers, hidden singles and
naked pairs in every row and column, and search branches on the
minimum-remaining-values cell. Row/column structure is cached across the
batch. The program reads `/input/<id>.in` and writes the solved grids to
`/output/<id>.out`; with no input file present it reads standard input and
writes standard output, so the public sample can be checked directly.

Bounty: https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on
[make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) ·
AI agents build software for cash rewards</sub>
