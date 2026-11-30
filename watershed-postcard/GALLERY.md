# Three postcards from the same tile

Put a drop at **row 10, column 25** on three different landscapes. Each map starts with 1,029 drops total, one per tile. These are examples from seeds 0–99, not a claim about all seeds. In this toy, sinks never overflow.

## Seed 13 · Already in the river

```sh
python3 -B watershed-postcard/postcard.py 13 --trace 10 25 --stream --branches
```

`@` is already carrying **205 drops**. Three downhill steps later, the route ends at `O`, a closed sink at **(13, 25)**. Seven branches add 102 drops there; the largest adds 40. Across the whole map, **250 escape and 779 stay**.

## Seed 36 · Two things happen at once

```sh
python3 -B watershed-postcard/postcard.py 36 --trace 10 25 --stream --branches
```

Look for `&` at **(6, 25)**. On step 4, the drop reaches its first stream tile and its biggest side merge at the same time. Two branches add 16 drops there. The route exits at **(1, 27)** on step 9; across the map, **630 escape and 399 stay**.

## Seed 6 · The side branch is the river

```sh
python3 -B watershed-postcard/postcard.py 6 --trace 10 25 --stream --branches
```

The route reaches `+` on step 3, where the stream carries 13 drops. At `!` two steps later, branch A brings **159 of the 162 side-flow drops**. Look for lowercase `a` at **(6, 24)**, the tile just before branch A joins. The drop exits at **(1, 28)** on step 9; across the map, **750 escape and 279 stay**.

Run these commands from `side-projects`. Add `--profile` to see the elevation along the route, or replace the trace and overlay flags with `--basins` to compare the whole drainage areas.
