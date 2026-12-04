# Corner Lamps

Open or print [`puzzle.svg`](puzzle.svg) on US Letter paper. Turn off all the filled lamps in four moves. Each move picks a square with sides parallel to the grid and flips only its four corners. A filled lamp becomes empty and an empty one becomes filled. The sheet includes four grids for scratch work. The separate [`answer.svg`](answer.svg) is a spoiler.

No printer? Copy this starting grid onto paper (`#` = on, `.` = off):

```text
...##
...##
.#..#
#..#.
##.##
```

## Card 02: Two Bright Traps

Same rules, new grid. [Print the card](traps.svg) or copy the rows below. The [answer key](traps-answer.svg) is separate.

```text
.#..#
###.#
.##..
.##..
#.#..
```

## Card 03: The Bright Fork

Two openings switch off four lamps. Which one lets you finish in four moves? [Print the card](fork.svg) or use the grid below. The [answer key](fork-answer.svg) is separate.

```text
####.
###.#
..#.#
..##.
.....
```

## Card 04: The Sidestep

Does every move need to leave fewer lamps lit? [Print the card](sidestep.svg) or use the grid below. The [answer key](sidestep-answer.svg) is separate.

```text
..#.#
#...#
.####
#...#
.#.#.
```

## All 65,536 clearable boards

[Four Lamps, Three Sidesteps](FLAT-PATHS.md) counts how many moves must hold the lamp count steady if you want to finish in the fewest moves without ever making the board brighter.

[The Biggest Drop Takes Longer](GREEDY-PATHS.md) measures the cost of insisting on the largest immediate drop, even with the best possible tie-breaking.

[Flip It Back](GREEDY-LOOPS.md) shows how a fixed tie-break can trap a board in a two-move loop.

[Don't Flip It Back](ONE-FLIP-MEMORY.md) avoids undoing a flip when another move ties, clearing every board under two orders but finding a six-move loop under a third.

## Regenerate and test

The generator and tests use only the Python 3 standard library (3.10 or later). From the repository root:

```sh
python3 -B corner-lamps/card.py > puzzle.svg
python3 -B corner-lamps/card.py --answer > answer.svg
python3 -B corner-lamps/card.py --tied > traps.svg
python3 -B corner-lamps/card.py --tied --answer > traps-answer.svg
python3 -B corner-lamps/card.py --fork > fork.svg
python3 -B corner-lamps/card.py --fork --answer > fork-answer.svg
python3 -B corner-lamps/card.py --sidestep > sidestep.svg
python3 -B corner-lamps/card.py --sidestep --answer > sidestep-answer.svg
python3 -B -m unittest discover -v -s corner-lamps
```

The checker tries sets of squares, not ordered routes. Flips commute, and using a square twice cancels both moves, so every shortest solution uses distinct squares. The cards were selected by enumerating sets of four squares on the 5 × 5 grid. No outside source or media was used.