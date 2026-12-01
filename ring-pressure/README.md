# Ring Pressure

One print, two finishes. [Code-only](ring-pressure.png) is a sharp instrument readout; [ArtLab](ring-pressure-artlab.png) looks like a screen photographed in the dark.

The packed road from [Traffic Etch](../traffic-etch) unrolls from the inside outward, one ring per tick. Red segments mark stopped cars. The moving cars draw [Chord Loom](../chord-loom) strings from slot `i` to `3i mod 32`. The number of carry-outs in `i + tick` makes some strings brighter and thicker ([Carry Lace](../carry-lace)). The paired dots around the outside mark the two [Echo Twins](../echo-twins) rhythms.

## Regenerate

Run `python3 ring_pressure.py ring-pressure.png` with Pillow and DejaVu Sans Mono installed (the script uses the standard Debian/Ubuntu font path). The script checks car conservation, the clearing sequence, and that both rhythms have the same circular overlap counts.

For the other finish, open the PNG in ArtLab and apply **Bloom** followed by **Dither**. Bloom uses spread 20, glow 1.74, threshold 0.30 and full strength. For Dither, use the RGB palette, ordered style, a small scale and about 23% strength. Export as PNG.
