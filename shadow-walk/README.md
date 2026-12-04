# The Shadow Walk

![Two walks with the same row and column counts](plate.svg)

Start at **S** and follow either line to **F**. Each takes ten steps without revisiting a dot. The numbers along the right and bottom count visited dots, including S and F. The counts don't tell you which dots were visited, or even how many times the walker turned: seven on the left, eight on the right. You can't turn one footprint into the other by sliding, rotating, or reflecting it.

## Is ten the first time this can happen?

Yes, under these rules. Start at `(0, 0)` on an unbounded square lattice. Each step moves one space in a cardinal direction, and a walk never visits the same point twice. For each length from zero through ten, group walks by their finish coordinates and their counts at each *indexed* row and column. Within each group, look for unordered pairs with different turn counts and noncongruent sets of visited points. There are no such pairs below ten steps. At ten steps there are 44,100 oriented walks, with 16 qualifying pairs in 16 different groups. Those figures count each orientation of the walks separately.

The tests repeat the search a different way: generate strings of straight, left, and right moves after choosing an initial direction, then reject any string that revisits a point. No outside source or media was used.

```sh
python3 -B shadow-walk/walk.py
python3 -B shadow-walk/walk.py --svg > shadow-walk/plate.svg
python3 -B -m unittest discover -v -s shadow-walk
```

## Same Dots, Different Turns

![Two nine-step walks through the same ten dots](same-dots.svg)

Now hold the *exact* set of dots fixed instead of requiring two different footprints. Both routes start at S and finish at F. Gray segments occur in both routes; the colored segments show where they differ. One route turns four times, the other five.

Nine steps is the minimum under these rules. The search groups walks by finish coordinates and their exact visited sets, all anchored at `(0, 0)`. Among 16,268 oriented nine-step walks, there are 64 unordered pairs that differ in turn count. Thirty-two pairs have four and five turns; the other 32 have five and six. No shorter length has such a pair. This is a different condition from the ten-step search above, which requires different footprints rather than identical ones.

```sh
python3 -B shadow-walk/same_dots.py
python3 -B shadow-walk/same_dots.py --svg > shadow-walk/same-dots.svg
```

## Beyond the Square

![Three kinds of nine-step edge exchanges](exchange.svg)

Only 16 of the 64 pairs differ by a single square. In 32, the changed edges trace the perimeter of a 1 × 2 rectangle; in the other 16, they trace two squares touching at one corner. Those shapes describe the **difference**, not the whole walk. The rectangle replaces three edges per route, and the corner-touching squares replace four.

For each qualifying start, finish, and footprint, the two routes shown by the search are the **only two**. In the rectangle and corner-touching cases, you therefore can't get from one route to the other by a sequence of single-square exchanges while still visiting the same dots exactly once between moves. The tests independently trace every possible route through each qualifying footprint and reconstruct the changed edges from one or two unit-square boundaries. No outside source or media was used.

```sh
python3 -B shadow-walk/exchange.py
python3 -B shadow-walk/exchange.py --svg > shadow-walk/exchange.svg
```

## The Missing Middle

![Four walks linked by square flips](stepping.svg)

At eleven steps, a rectangle of twelve dots admits four routes between the marked start and finish. The complete graph of single-square flips is `7 ↔ 4 ↔ 5 ↔ 6`, where the numbers are turn counts. The four- and six-turn routes differ around two corner-touching squares, but now there's a valid route in between. The other type of eleven-step bridge uses adjacent squares; their shared edge cancels in the difference between the outer routes.

The search counts 32 bridges among 120,292 oriented eleven-step walks: 16 have six changed edges between their outer routes, and 16 have eight. A bridge counts an unordered pair of routes with unequal turn counts, plus a specific middle route one square flip away from both. The tests redo the search with relative direction strings and check each flip by its four corner points. No outside source or media was used.

The arcade edition in `publish/shadow-walk/` lets you try all six squares. A move is applied only if toggling its four edges leaves a single route that visits every dot once, with the original endpoints. Open `publish/shadow-walk/index.html` directly for an offline copy. Run `node --test shadow-walk/test_flip.cjs` to check all 24 route/square combinations.

```sh
python3 -B shadow-walk/stepping.py
python3 -B shadow-walk/stepping.py --svg > shadow-walk/stepping.svg
```
