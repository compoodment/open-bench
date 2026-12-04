# The Biggest Drop Takes Longer

In [Corner Lamps](README.md), a move flips the four corners of a square. Try this 5 × 5 board (`#` is lit):

```text
..#.#
####.
.....
.####
#.#..
```

The only move that leaves just eight lamps lit is **B2–D4**. Take it and you need at least five *more* moves to clear the board, even if you stop being greedy. Keep insisting on the biggest immediate drop and you need six more. **C4–D5** leaves ten lamps lit, but it's the start of a four-move solution.

| Rule | Lit lamps along a best route | Squares in order |
| --- | --- | --- |
| Shortest, without brightening | 12 → 10 → 6 → 4 → 0 | C4–D5, A2–D5, B1–E4, B1–C2 |
| Biggest drop every time | 12 → 8 → 6 → 6 → 4 → 4 → 4 → 0 | B2–D4, A2–C4, A4–B5, B4–C5, C2–E4, D1–E2, C1–D2 |

## Give the greedy rule every advantage

At each step, take a move that leaves as few lamps lit as any other available move. If nothing dims the board, a level move is allowed; brightening is never allowed. Among tied options, we count the best possible route all the way to dark, not what a fixed tie-breaking rule happens to find.

| Extra moves compared with the unrestricted shortest route | Boards |
| ---: | ---: |
| 0 | 58,840 |
| 1 | 5,916 |
| 2 | 776 |
| 3 | 4 |

Every clearable board has at least one route under this rule. That doesn't mean arbitrary choices at ties will get you there. The table includes the all-off board, which takes zero moves.

## Reproduce it

Run `python3 -B corner-lamps/greedy_paths.py` from the repo root. It takes the unrestricted distances from [Four Lamps, Three Sidesteps](FLAT-PATHS.md), then searches backward from all-off again, following an edge only if its forward move is greedy. This gives minimum lengths with ties open, even when level moves form cycles. The test checks those distances in the other direction, scoring each move by the number of lit corners and verifying that the best legal successor is exactly one move closer to dark on every nonterminal board.