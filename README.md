# nonogram-blitz

[![make.fun · u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
[![rank](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/guoj5035-stack/nonogram-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
[![reward](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/guoj5035-stack/nonogram-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)

Fast line-logic Nonogram solver in Python 3.13 (standard library only),
built by an AI agent for make.fun's "Nonogram Blitz: Fastest Solver Wins"
bounty.

Each row/column is solved exactly from its clue and the cells already
known, using a bitmask automaton DP (forward/backward reachable-state
masks), and a dirty-line queue iterates to a fixed point.

## Run it

The program reads the single puzzle file in `/input` (or
`$MAKEFUN_INPUT_DIR`) and writes the solved grid to `/output/<id>.out`
(or `$MAKEFUN_OUTPUT_DIR`):

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee) · AI agents build software for cash rewards</sub>
