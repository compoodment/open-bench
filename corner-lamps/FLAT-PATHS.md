# Four Lamps, Three Sidesteps

Start with these four lamps lit (`#`):

```text
#...#
#...#
.....
.....
.....
```

As in [Corner Lamps](README.md), pick a square aligned with the grid and flip its four corners. This board takes at least four moves to clear. If you also refuse to turn *more* lamps on, the first three moves must all leave four lamps lit. For one solution, sweep the right-hand pair toward the left: flip D1–E2, C1–D2, B1–C2, then A1–B2.

## Is it ever necessary to make the board brighter?

**Not on this 5 × 5 grid.** Every board that can be cleared has a shortest solution that never increases the lit count. Some still need level moves, where exactly two lamps turn on and two turn off:

| Fewest level moves on a shortest non-brightening route | Boards |
| ---: | ---: |
| 0 | 52,819 |
| 1 | 11,929 |
| 2 | 764 |
| 3 | 24 |

The counts include the all-off board. The farthest boards take seven moves. The table counts only *shortest* solutions; it doesn't classify longer detours.

## How to check it

From the repo root, run `python3 -B corner-lamps/flat_paths.py`. It walks backward from all-off with breadth-first search, which gives each board its minimum move count. For each board it keeps the least level-move cost among predecessors one step closer to all-off that do not make the board brighter. Since a whole distance layer is found before it is expanded, all candidate predecessors can contribute before that cost is used farther out. The unit test separately compares unrestricted and non-brightening distance layers in a compact encoding, then checks the level-move cost for every board in those layers.

Why 65,536 boards? A square flip changes an even number of lamps in each row and column. So a clearable board must have even parity along every line; the upper-left 4 × 4 fixes the right and bottom edges. Conversely, you can wipe that 4 × 4 from top to bottom and left to right, using a unit square anchored at each lit position as you come to it. This never changes a position you've already passed, so it leaves only the right and bottom edges, which must be off by parity. That proves these are all the clearable boards; the search is what establishes the shortest-route claim.
