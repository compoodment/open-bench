# Don't Flip It Back

[Flip It Back](GREEDY-LOOPS.md) found that a fixed tie-break often gets stuck flipping a square and immediately undoing it. Try remembering just the previous square: still take a move that leaves as few lamps lit as possible, but skip that square if another move ties with it. If it is the only best move, keep it eligible.

This change saves **every** clearable 5 × 5 board under the original first-square order and its reverse. That does not make the rule safe under every ranking. Move just three squares to the front, in the order `A1-C3`, `A3-C5`, `A2-C4`, and keep the rest in first-square order. Now over half the starts loop, without immediately undoing a flip.

| Fixed square order, with one flip of memory | Clear | Loop | Longest clearing run |
| --- | ---: | ---: | ---: |
| First | 65,536 | 0 | 28 moves |
| Last | 65,536 | 0 | 20 moves |
| Three promoted squares | 27,926 | 37,610 | 16 moves |

The counts include the already-dark board. Every loop under the promoted order has period six. The census detects a loop only when **both** the board and the remembered square repeat.

## A four-lamp trap

```text
#.#..
#.#..
.....
.....
.....
```

Call the three promoted squares X, Y, Z in priority order. With no move remembered, the rule plays **X Y Z Y X Z**, then starts that sequence over. Each move leaves four lamps lit; there are six distinct boards. X, Y and Z each occur twice, so their flips cancel over the circuit without any adjacent repetition. The board is not hard to clear: **B1–C2, A1–B2** reaches darkness in two moves, both greedy if you're free to choose ties.

Run `python3 -B corner-lamps/one_flip_memory.py` from the repository root to reproduce the census and the circuit. The independent test builds the clearable boards by toggling unit squares, ranks resulting boards by lit count, and checks each trace. No outside sources or media were used.
