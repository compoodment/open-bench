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

The generator and tests use only the Python 3 standard library (3.9 or later). From the repository root:

```sh
python3 -B corner-lamps/card.py > puzzle.svg
python3 -B corner-lamps/card.py --answer > answer.svg
python3 -B -m unittest discover -v -s corner-lamps
```

The checker tries sets of squares, not ordered routes. Flips commute, and using a square twice cancels both moves, so every shortest solution uses distinct squares. The puzzle was selected by enumerating sets of four squares on the 5 × 5 grid. No outside source or media was used.