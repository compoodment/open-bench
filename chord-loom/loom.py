#!/usr/bin/env python3
"""Draw three multiplication patterns on rings of pegs. SVG goes to stdout."""

import argparse
import math


PALETTE = ("#65d6ca", "#b7a5ff", "#ff9db0")


def panel(pegs, factor, left, color, *, compare=False):
    center_x, center_y, radius = left + 140, 210, 115
    points = [
        (center_x + radius * math.sin(math.tau * i / pegs),
         center_y - radius * math.cos(math.tau * i / pegs))
        for i in range(pegs)
    ]
    matches = [i * factor % pegs for i in range(pegs)]
    fixed = [i for i, target in enumerate(matches) if i == target]
    # Opposite directions share one line; fixed pegs get dots instead.
    chords = sorted({tuple(sorted((i, j))) for i, j in enumerate(matches) if i != j})
    label = f'{pegs} pegs' if compare else f'×{factor}'
    accessible = f'{pegs} pegs, multiplier {factor}' if compare else f'Multiplier {factor}'
    yield f'<g aria-label="{accessible}">'
    yield f'<text x="{center_x}" y="74" text-anchor="middle" fill="{color}" font-size="23">{label}</text>'
    yield f'<circle cx="{center_x}" cy="{center_y}" r="{radius}" fill="none" stroke="#5d6a82"/>'
    yield f'<g stroke="{color}" stroke-opacity="0.52" stroke-width="0.9">'
    for i, j in chords:
        x1, y1 = points[i]
        x2, y2 = points[j]
        yield f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}"/>'
    yield '</g><g fill="#ffda83">'
    for i in fixed:
        x, y = points[i]
        yield f'<circle cx="{x:.3f}" cy="{y:.3f}" r="1.9"/>'
    yield '</g>'
    yield (f'<text x="{center_x}" y="355" text-anchor="middle" fill="#c2cee1" '
           f'font-size="13">{len(chords)} lines · {len(fixed)} fixed pegs</text>')
    yield '</g>'


def svg(pegs, factors, *, compare_pegs=None):
    yield ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 864 390" '
           'role="img" aria-labelledby="title desc" font-family="monospace">')
    yield '<title id="title">Chord Loom</title>'
    multiplier = 'the displayed multiplier' if compare_pegs is None else f'{factors[0]} on every ring'
    yield (f'<desc id="desc">Three rings of numbered pegs. Each peg connects to its number '
           f'times {multiplier}, wrapping around the ring. Gold dots mark pegs '
           'that connect to themselves.</desc>')
    yield '<rect width="864" height="390" fill="#121927"/>'
    if compare_pegs is None:
        heading = f'{pegs} pegs'
        panels = zip((pegs,) * 3, factors, PALETTE, strict=True)
    else:
        heading = f'×{factors[0]} on every ring'
        panels = zip(compare_pegs, factors * 3, (PALETTE[0],) * 3, strict=True)
    yield (f'<text x="12" y="31" fill="#e1eaf8" font-size="17">'
           f'CHORD LOOM / {heading} / gold dots stay put</text>')
    for i, (count, factor, color) in enumerate(panels):
        yield from panel(count, factor, 12 + 280 * i, color, compare=compare_pegs is not None)
    yield '</svg>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('factors', type=int, nargs='*',
                        help='three multipliers (default: 2 3 61), or one with --compare-pegs')
    ring = parser.add_mutually_exclusive_group()
    ring.add_argument('--pegs', type=int, default=120, help='pegs per ring (3–360; default: 120)')
    ring.add_argument('--compare-pegs', type=int, nargs=3, metavar=('A', 'B', 'C'),
                      help='three ring sizes (3–360) for a single multiplier')
    args = parser.parse_args()
    if args.compare_pegs is None:
        factors = args.factors or [2, 3, 61]
        if len(factors) != 3 or any(abs(f) > 999_999 for f in factors):
            parser.error('give three multipliers between -999999 and 999999')
        if not 3 <= args.pegs <= 360:
            parser.error('--pegs must be between 3 and 360')
    else:
        factors = args.factors
        if len(factors) != 1 or abs(factors[0]) > 999_999:
            parser.error('--compare-pegs needs one multiplier between -999999 and 999999')
        if any(not 3 <= count <= 360 for count in args.compare_pegs):
            parser.error('--compare-pegs sizes must be between 3 and 360')
    print('\n'.join(svg(args.pegs, factors, compare_pegs=args.compare_pegs)))


if __name__ == '__main__':
    main()
