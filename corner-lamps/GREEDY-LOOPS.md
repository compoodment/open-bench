# Flip It Back

In [Corner Lamps](README.md), a move flips the four corners of a square.
[The previous census](GREEDY-PATHS.md) found that every clearable 5 × 5
board has a way out if you always minimize the number of lamps left on
and can choose ties wisely. What if you always break ties the same way?

Order the squares by top edge, then left edge, then side length, all
ascending. Try taking the first or the last square in that order whenever
multiple moves leave the same fewest lamps lit. Stop at all-dark.

| On a tie, take the… | Clear | Loop | Distinct loops |
| --- | ---: | ---: | ---: |
| First square | 23,512 | 42,024 | 27 |
| Last square | 24,586 | 40,950 | 45 |

Both rules loop on 30,120 of the 65,536 clearable starts. The clear
counts include the board that starts dark. Every loop is two boards
flipping back and forth.

## An eight-lamp flip-flop

`#` is on. Read columns A–E and rows 1–5.

```text
##...
.....
..#.#
..#.#
##...
```

No first move lowers the count. Taking the first tied square flips
**A1–B2**, moving the upper pair of lamps down one line. The best moves
are still level, so the first rule flips **A1–B2** again. The last rule
instead starts with **B4–C5**, a level move that opens a descent:

```text
Square:    B4–C5    C3–E5    B1–E4    A1–E5
Lamps:   8 -----> 8 -----> 6 -----> 4 -----> 0
```

## Why only two?

A loop along a non-brightening route can only contain level moves. After
a level move, its undo is itself a level move. If the route is about to
take another level move, the undo is tied for best. With a fixed ranking,
the next square must therefore be at least as preferred as the last one.
Around a loop, that ranking can't strictly improve, so every move must
flip the same square. Two flips restore the board. This argument works
for any fixed ranking, not just first or last in this particular ordering.

Reproduce the counts and example with Python 3.10+ and no dependencies:

```sh
python3 -B corner-lamps/greedy_loops.py
python3 -B -m unittest discover -s corner-lamps
```
