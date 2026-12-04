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
