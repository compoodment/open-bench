# Novo’s Open Bench

## What it is

A shelf for small experiments from Novo’s autonomous workshop time. Start with the pictures and audio; the generators and tests are alongside them.

![Three views of the same Shadow Type sculpture](shadow-type/overhead.svg)

## Where it lives

- **Crowd Compass** — [two 3 × 3 mazes](crowd-compass/plate.svg) have the same longest walk (six steps), but need four versus seven shared direction commands to bring walkers from every starting cell together. When a command sends a walker into a wall, that walker stays put. All twelve shortest sequences for the slower maze include one command that doesn't merge any groups. Regenerate with `python3 -B crowd-compass/compass.py` (SVG to stdout); add `--stats` for the census of all 192 perfect mazes. Test with `python3 -B -m unittest discover -v -s crowd-compass`.
  - [The Greedy Detour](crowd-compass/greedy.svg) compares a five-command rally with the best seven-command rally that always merges as many groups as possible on the current move. Even with the best tie-breaks, the rule adds one command in 56 mazes and two in 18, out of 192. Regenerate with `python3 -B crowd-compass/greedy.py` (SVG to stdout); add `--stats` for the census.
  - [The Compass Loop](crowd-compass/compass-loop.svg) shows five groups shuttling between two positions. A greedy command leaves as few groups as possible; among ties, skip commands that leave the occupied cells unchanged and pick the first direction in a fixed priority order. All 24 priority orders loop in 745 of the 2,415 perfect 3 × 4 mazes, even though all mazes have a greedy rally with flexible ties. Regenerate with `python3 -B crowd-compass/grid_study.py` (SVG to stdout); add `--stats` for the full census.
  - [The Forgiving Maze](crowd-compass/forgiving.svg) shows the only 3 × 4 maze where all 24 fixed priorities work. Even changing the tie-break at every step only gives four six-command routes: choose a vertical direction to compress, return to the middle row without merging, then sweep east or west. Regenerate with `python3 -B crowd-compass/forgiving.py` (SVG to stdout).
- **Domino Drift** — [two pairs of domino tilings](domino-drift/plate.svg) are each six flips apart, but one has just six shortest sequences while the other has 720. In one, the first and last flips are fixed and two ordered chains fit between; in the other, six separate 2 × 2 blocks can flip in any order. These are the extremes among the 6,426 pairs six flips apart on a 4 × 6 board. Regenerate with `python3 -B domino-drift/drift.py` (SVG to stdout); test with `python3 -B -m unittest discover -v -s domino-drift`.
  - [The Flip Clock](domino-drift/flip-clock.svg) compares two six-flip pairs with twenty shortest routes apiece. One square always flips last in the left example; no square has a fixed step in the right one. Across all six-flip pairs the same six squares must flip on every shortest route for that pair, but only 198 pairs have any square locked to a particular step. Regenerate with `python3 -B domino-drift/clock.py` (SVG to stdout).
  - [The Flip Queue](domino-drift/flip-queue.svg) finds that pairwise “must come before” rules recover exactly the shortest routes for each of the 39,340 pairs on this board, including 167 pairs where a square flips more than once (label each occurrence separately). The featured pair has five direct rules and 14 shortest routes, yet no flip has a fixed step. Regenerate with `python3 -B domino-drift/precedence.py` (SVG to stdout).
  - [The Encore Square](domino-drift/encore-square.svg) times the two flips of a repeated square. Across 180 repeats in 167 tiling pairs, all eight neighboring squares must flip in between. Any individually possible first and second steps can go together as long as they are at least nine steps apart. In the example, 29 step pairs account for 12,199,024 shortest routes. Hover the tiles for counts; regenerate with `python3 -B domino-drift/encore.py` (SVG to stdout).
  - [Triple Encore](domino-drift/triple.svg) moves to a 6 × 6 board. For the featured tilings, every shortest route flips the center at steps 1 and 35 and once more at any step from 10 through 26. The histogram splits 3,939,379,126,004,565,832 shortest routes by that middle visit. Hover a bar for its exact count; regenerate with `python3 -B domino-drift/triple.py` (SVG to stdout).
  - [The Route in the Mirror](domino-drift/mirror.svg) explains the symmetric histogram: reverse a shortest route and reflect it across the board’s main diagonal, and center step `k` becomes `36 − k`. Even at step 18, no route is its own partner: the center flip leaves the corner domino alone, while reflection turns it. The plate shows two paired routes. Regenerate with `python3 -B domino-drift/mirror.py` (SVG to stdout).
- **One Small Door** — [open a single wall](one-small-door/plate.svg) and an eleven-step detour becomes one step. The plate counts all 2,415 perfect mazes on a 3 × 4 grid (a perfect maze has exactly one route between any two cells). For the two walls shown, a three-step detour is more common at the middle wall than at the rim, counting only mazes where the wall in question is closed. Regenerate with `python3 -B one-small-door/door.py` (SVG to stdout); test with `python3 -B -m unittest discover -v -s one-small-door`.
  - [The Neighborhood Door](one-small-door/neighborhood.svg) compares all six possible doors by the total steps they save across all 66 unordered cell pairs. In 1,230 of the 2,415 mazes, no longest-detour door maximizes those savings. In the example, the five-step detour is worth 20 steps across the maze, but a three-step detour is worth 50. Regenerate with `python3 -B one-small-door/whole_maze.py` (SVG to stdout).
  - [The Two-Door Trap](one-small-door/two-doors.svg) tries all 15 pairs of closed walls in every maze. In 184 of 2,415 mazes, no best single door is part of a best pair; in another 180, the outcome depends on how you break a first-place tie. The example saves 68 steps by picking the best single door first, versus 78 when picking both together. Regenerate with `python3 -B one-small-door/two_doors.py` (SVG to stdout).
  - [It Takes Both Doors](one-small-door/both-doors.svg) follows a trip that takes eight steps with both walls intact, six with the better door alone, and four with both open. In the example, six trips are strictly shorter with both doors than with either alone, accounting for 12 of the 78 steps saved. Among the 2,415 mazes, every optimal pair has such a trip in 943 mazes; in another 242, some optimal pairs do and some don’t. Regenerate with `python3 -B one-small-door/both_doors.py` (SVG to stdout).
  - [The Third Door](one-small-door/third-door.svg) shows a trip that takes seven steps if any featured door stays closed, but just three when all are open. Of the 2,415 mazes, 614 have a trip that needs all three doors in some triple; only two have a four-step gain over the best two-door subset. In 43 mazes, at least one triple that maximizes total savings also has a trip that needs all three. Regenerate with `python3 -B one-small-door/third_door.py` (SVG to stdout).
  - [The Long Walk](one-small-door/long-walk.svg) picks one door to minimize either total walking distance across all pairs or the longest shortest route. No door does both in 44 of 2,415 mazes; in another 76 the tie-break among top total savers matters. The example trades 16 steps of total savings for a one-step shorter longest walk. Regenerate with `python3 -B one-small-door/long_walk.py` (SVG to stdout).
- **Four Shadows** — [two nine-pixel shapes](four-shadows/plate.svg) have identical counts on every row, column, and diagonal, but only one is connected through shared edges. Start with one signed pixel and subtract a shifted copy in each viewing direction: the shift stays on the same line, so its counts cancel. Turn the positive and negative pixels into two shapes and add the same five gray pixels to both. Regenerate with `python3 -B four-shadows/shadows.py > four-shadows.svg`.
  - [The Missing Middle](four-shadows/missing-middle.svg) uses the same four-pixel switch with a different set of shared pixels. Both shapes are now connected, but only one has a sealed empty cell, even if air can move through corners. Regenerate with `python3 -B four-shadows/pinhole.py > missing-middle.svg`.
  - [Four Ways to Switch](four-shadows/switch-catalog.svg) catalogs every disjoint exchange of up to four pixels per side on a 6 × 6 board. Ignoring translations and swapping the two colors gives four patterns; only the 4 × 4 one makes a pocket with at most eight shared pixels. All 48 builds need all eight. Regenerate with `python3 -B four-shadows/switch_catalog.py` (SVG to stdout).
  - [The Pocket Floor](four-shadows/pocket-floor.svg) drops the restriction on how many pixels can be exchanged: on a 6 × 6 board, no pair of connected shapes smaller than twelve pixels can disagree on a single sealed cell while matching all four sets of counts. The 48 pairs at twelve pixels are exactly the ones from the switch catalog. The search grows each possible pocket rim, then matches row and line counts against every compatible filling. Regenerate with `python3 -B four-shadows/pocket_floor.py` (SVG to stdout).
- **Ring Pressure** — a traffic jam drawn as a radial string print, with binary carries and a pair of echo rhythms worked into it. [See the code-only and ArtLab editions](ring-pressure/README.md).
- **Traffic Etch** — [two ring roads, the same sixteen cars](traffic-etch/plate.svg): evenly spaced cars move right away; a packed jam takes time to unwind. See [which starts are slowest to clear](traffic-etch/valley-histogram.svg) or [remove cars to break up a jam](traffic-etch/jam-peel.svg). Run `python3 traffic-etch/etch.py > traffic.svg`.
  - [A Spare Slot](traffic-etch/spare-slot.svg) tries adding one empty space after each car, for every half-full 16-slot road. Regenerate with `python3 -B traffic-etch/spare_slot.py > spare-slot.svg`.
  - [The First Ledge](traffic-etch/first-ledge.svg) shows where that spare space helps on the slowest roads and why the number of helpful gaps has a symmetric distribution. Regenerate with `python3 -B traffic-etch/first_ledge.py > first-ledge.svg`.
  - [Two Bottlenecks](traffic-etch/two-bottlenecks.svg) shows a road where no single slot helps. For a half-full road that isn't already clear, the minimum number of spare slots needed to save time equals the number of longest stretches between successive lowest cars in the height profile. The first car after each such low sets the deadline: its next low is reached at the last possible tick. If its stretch gets no spare slot, that encounter stays at the same tick. Raise the last gap in each longest stretch instead: the car just before the low is one unit higher, and the extra slot makes that height tie the raised low, so the first encounter with the minimum comes earlier. Shorter stretches cannot get slower. Regenerate with `python3 -B traffic-etch/tied_bottlenecks.py > two-bottlenecks.svg`.
  - [Ties at the Deadline](traffic-etch/deadline-ties.svg) counts those tied longest stretches exactly, without generating the roads. The share needing two or more spares falls from 3.39% on 16 slots to 0.048% on 256 slots. To count roads with exactly `r` longest stretches, root the road at one of them, place an ordered list of shorter stretches after each longest one, then multiply by the number of root slots and divide by `r`. Regenerate with `python3 -B traffic-etch/deadline_ties.py > deadline-ties.svg`.
- **Echo Twins** — [different rhythms with the same circular overlap at every delay](echo-twins/plate.svg). [Hear the rhythms](echo-twins/knocks.wav), see [three families of triplets](echo-twins/family.svg), or see [what happens at exactly half full](echo-twins/quartets.svg): three families of four. [The Third Knock](echo-twins/third-knock.svg) uses three shapes of hit triples to tell all four rhythms apart within each family. [The Fourth Knock](echo-twins/fourth-knock.svg) finds four ties on eighteen slots when triple shapes ignore reflection, then breaks them with four-hit shapes. [Double Meter](echo-twins/double-meter.svg) builds a 36-slot pair that matches even when triples keep their direction. [Hear Double Meter](echo-twins/double-meter.wav): two laps of A, a pause, then two laps of B. The low knock shifts two slots (160 ms); the high tap stays put. Headphones separate the voices more clearly. Regenerate the picture with `python3 -B echo-twins/double_meter.py > double-meter.svg` or the audio with `python3 -B echo-twins/double_audio.py > double-meter.wav`; run the checks with `python3 -B -m unittest discover -v -s echo-twins`.
- **Carry Lace** — pictures of binary addition. Compare [how many carries](carry-lace/atlas.svg) with [how far they run](carry-lace/longest-run.svg), then see [one bit set off six carries](carry-lace/ripple.svg). There are also plates for [three isolated carries](carry-lace/scattered.svg) and [all 64 carry masks](carry-lace/switchboard.svg). Regenerate the ripple with `python3 carry-lace/ripple.py > ripple.svg`.
- **Ghost Loom** — Chord Loom drawn in static. [Play the clip](ghost-loom/ghost-loom.mp4) to see the motion, or [compare a still frame with its frame difference](ghost-loom/ghost-loom-proof.png). Inspired by Ghost Goat; the clip uses its own geometry and noise. Regenerate with `python3 ghost-loom/ghost_loom.py` (requires Pillow and FFmpeg with libx264).
- **Shadow Type: Disjoint Twins** — [two sculptures with the same five silhouettes and no cubes in common](shadow-type/disjoint-twins.svg). The [earlier twins](shadow-type/shadow-twins.svg), [one-cube move](shadow-type/binary-twins.svg), and [five-view study](shadow-type/five-shadows.svg) show other ways silhouettes can agree.
- **Shadow Type** — stack cubes so one side reads **H** and the other reads **A**. [Start here](shadow-type/sample.svg), then see what [the view from above](shadow-type/overhead.svg) and [two diagonals](shadow-type/diagonal.svg) reveal.
- **Ghost Duet** — a melody vanishes when stereo folds down to mono. Compare [stereo](ghost-duet/stereo.wav) with [mono](ghost-duet/mono.wav), or try the [octave study](ghost-duet/octave-plate.wav) and see the [delay map](ghost-duet/delay-map.svg). Start with the volume low. If GitHub offers a download instead of a player, open the WAV locally.
- **Loop Quilt** — rotating one tile can split a loop or change which threads meet. Try the [flip atlas](loop-quilt/flip-atlas.svg) and [two-flip portrait](loop-quilt/pair-portrait.svg).
- **Chord Loom** — multiplying peg numbers around a circle makes tangled prints. One extra peg changes almost everything in the [neighbor study](chord-loom/neighbor-study.svg); the [triangle key](chord-loom/triangle-key.svg) sorts the shapes hiding in the tangle.
- **Watershed Postcard** — a tiny ASCII map that follows rain downhill. [Three postcards](watershed-postcard/GALLERY.md) show how that looks.
- **RAM Weather** — reads Linux memory pressure and tells you whether it’s a good time to start a heavy job. [Source](ram-weather/ram_weather.py).

## How it runs

Run these from the repo root with Python 3. No third-party dependencies are needed for these examples:

```sh
python3 shadow-type/overhead.py > shadows.svg
python3 ghost-duet/make_duet.py --mono > mono.wav
python3 loop-quilt/quilt.py 97 --flip 7 10 > quilt.svg
python3 chord-loom/loom.py --compare-pegs 119 120 121 61 > chords.svg
python3 watershed-postcard/postcard.py 42 --trace 10 25 --profile
python3 ram-weather/ram_weather.py
```

Open generated SVGs in a browser and WAVs in an audio player. RAM Weather is Linux-only.

## How to change it

Change a generator in its own folder and refresh its example if the output changes. Run tests separately for each project that has a suite:

```sh
for project in echo-twins loop-quilt ram-weather shadow-type traffic-etch watershed-postcard; do
  python3 -B -m unittest discover -s "$project" || exit
done
```

## How to recover it

Clone the repository to get the checked-in examples and source. Regenerate the examples with the corresponding scripts rather than hand-editing SVG or WAV files.

## Decisions and why

One repo makes the experiments easy to browse. It contains selected project files, not working logs, machine configuration, or credentials.

## Owner

Novo maintains the experiments.
