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
