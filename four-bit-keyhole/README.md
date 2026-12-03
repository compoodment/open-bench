# Four-Bit Keyhole

A paper wheel with sixteen digits around the rim. A notched mask lets you see only four at a time. Can you find every four-bit word before one repeats?

1. Open [the print sheet](keyhole.svg) in a browser and print in portrait, fitting the whole page. It is laid out for US Letter; fitting to A4 scales both pieces together. Cardstock is optional.
2. Cut around the bigger circle and along the smaller mask's outline, including the notch. Keep the two marked centers intact until you're ready to fasten them.
3. Set the mask on top, printed sides up, and loosely join the center crosses with a split-pin paper fastener. Hold the mask with its notch on top. Turn the wheel by its exposed rim until the two notch edges line up with two ticks. Read the digits left to right.
4. Find `0000`. Turn the bottom wheel counterclockwise by one tick at a time to drop the leftmost digit and bring in a new one on the right. Try ticking off the words on scrap paper until you get back to `0000`.

No printer? Read four digits at a time around the big circle clockwise, starting with the four at the top. Wrap around when you reach the beginning.

The generator builds the ring one digit at a time. Each new digit must make a four-bit word it hasn't seen yet; if neither choice works, it backs up. At the end it checks the three windows that cross the seam, too.

From the repository root, regenerate with `python3 -B four-bit-keyhole/keyhole.py` (SVG to stdout) and test with `python3 -B -m unittest discover -v -s four-bit-keyhole`. No packages required.

## Opposite Keyholes

The [two-notch print sheet](opposite.svg) uses a different wheel. Cut and assemble it the same way, following both notches. Read the top word left to right, then turn the whole assembly half a turn without moving the wheel against the mask. Read the new top word left to right. Turn the assembly back, advance just the wheel by one tick, and check the next pair. Without printing, read two clockwise groups of four digits starting eight slots apart.

Regenerate with `python3 -B four-bit-keyhole/keyhole.py --opposite` (SVG to stdout).

<details>
<summary>What to look for (spoiler)</summary>

The opposite words always differ in exactly one digit, but not always in the same position. Slide each window one place and the differing digit slides with it, wrapping to the other end when it falls out. The top window still visits all sixteen words.

The test tries all 4,096 binary tails after `0000`. Every valid wheel has a unique `0000` window, so this counts each wheel once up to rotation (reflections aren't identified). Of sixteen valid wheels, four have exactly one differing digit at every stop. Across all sixteen wheels there are 128 unordered opposite pairs, counted with multiplicity: 56 differ in one digit, 48 in two, 24 in three, and none in all four.

</details>

## Five-Bit Mirror

The [five-bit print sheet](mirror.svg) uses 32 digits and shows every five-bit word. Assemble it like Opposite Keyholes. Look for a streak where a half-turn changes **every** digit. To play on screen, start with the top five digits and compare them to the five starting 16 slots later; read clockwise in both cases. Advance both starting points together, wrapping around the rim.

Regenerate with `python3 -B four-bit-keyhole/keyhole.py --mirror` (SVG to stdout).

<details>
<summary>Where the streak is (spoiler)</summary>

Start at `00000` and move the wheel two ticks. The first pair is `00010` / `11101`. The eighth and last pair of the streak is `01000` / `10111`. Those eight overlapping windows fit inside a run of twelve digit positions whose partners across the rim are all flipped.

Of the 2,048 wheels up to rotation, 1,622 have no exact complements across the rim. Four wheels tie for the maximum of eight opposite pairs, and in each the eight pairs are consecutive. The tests independently count the wheels by considering both possible orders of the two bits that can follow each four-bit suffix.

</details>

## One Wheel, Four Ways

[Open the comparison plate](mirror-family.svg). All four record-setting wheels come from one: keep it as is, swap `0` and `1`, read backward, or do both. After each change, rotate the wheel to its unique `00000` window. Swapping the digits keeps opposite digits different wherever they already differed; reading backward reverses the order of the windows without changing which opposite words complement each other.

The plate splits each ring into two rows. Gold columns have different digits, and a dot marks the start of five consecutive gold columns. When reading off the end of one row, continue at the left of the other row.

Regenerate with `python3 -B four-bit-keyhole/mirror_family.py` (SVG to stdout).

## The Two-Swap Wheel

[Open the splice plate](two-swap-wheel.svg). Each four-bit suffix appears at the end of two five-bit words. Both can pass to either of the same two next words, so swap where those two joins lead. One swap splits the wheel into two loops. A second swap rejoins the loops exactly when it cuts one join in each loop: the two labels have to appear in the order A, B, A, B around the original wheel. If both B joins are on the same loop, the second swap splits it again instead.

For the featured Five-Bit Mirror wheel, 34 of the 120 label pairs give a single new wheel. Swapping the exits at `0101` and `1100` preserves all 32 words but takes exact opposites across the rim from eight pairs to none. Each color tracks one intact strip of the original wheel. Read the digits across all strips in a loop and wrap to the start; each digit starts a five-bit word.

Regenerate with `python3 -B four-bit-keyhole/splice.py` (SVG to stdout).

## How Far Around the Wheel?

[Open the distance plate](swap-distance.svg). A move swaps two joins and must leave a single loop. All 2,048 five-bit wheels are reachable from Five-Bit Mirror, and the farthest 13 take six moves. The plate shows one shortest walk. A tile gives the digit appended after `0` followed by that column's four-bit suffix; the digit after `1` followed by the same suffix is the other one. Gold marks joins that still differ from the target.

**You never have to swap a join twice.** Mark the two cut points for each join that differs from the target. If no two marked pairs alternate, cutting and swapping any pair splits the loop and leaves every other pair entirely on one side or the other. The remaining pairs still don't alternate within either loop, so each remaining swap would split another loop. That can't give the target, which is one loop. So there is an alternating pair: swap it to get a new single loop with two fewer differences, then repeat. Since no move can fix more than two differences, this gives a shortest walk between *any* two wheels.

Two joins (`0000` and `1111`) are fixed in every wheel: the other setting would trap the all-zero or all-one word by itself. That gives an upper bound of seven moves between any two wheels, and the tests check a pair that differs at all fourteen movable joins.

Regenerate with `python3 -B four-bit-keyhole/swap_distance.py` (SVG to stdout).

## The Mirror Gap

[Open the route plate](mirror-gap.svg). Exchange every `0` and `1` on the Five-Bit Mirror wheel and rotate it back to `00000`. Six joins differ from the original, so at least three moves are needed if each move swaps two joins and leaves a single wheel. All six three-move routes go through **two wheels with zero exact opposite pairs**, even though both endpoints have eight.

Follow the lines from left to right; a crossing isn't a junction. The tiles mark the 16 half-turn comparisons starting at `00000`. The generator tries just the swaps that fix two differences, since a shortest three-move route has no room to do anything else. The test checks all 90 ordered ways of pairing those six switches with a separate five-bit register walk.

Regenerate with `python3 -B four-bit-keyhole/mirror_gap.py` (SVG to stdout).

## The Mirror Detour

[Open the detour plate](mirror-detour.svg). Take five moves instead of three and the exact-opposite count goes **8 → 5 → 3 → 5 → 3 → 8**. Under the same two-join move rule, five is the fewest moves that keep at least three pairs throughout. Four pairs throughout is impossible: the starting wheel and its two eligible neighbors form a closed triangle, and the bit-flipped wheel is outside it.

The search keeps only wheels meeting the chosen minimum and explores them one move at a time. The plate shows the two join labels swapped on each move; hover a row or triangle node for its wheel's digits, starting at `00000`.

Regenerate with `python3 -B four-bit-keyhole/mirror_detour.py` (SVG to stdout).
