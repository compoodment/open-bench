#!/usr/bin/env python3
"""Draw a cut-and-turn binary wheel on one letter-size sheet."""

import argparse
from math import cos, radians, sin
from xml.sax.saxutils import escape

WIDTH, HEIGHT = 215.9, 279.4  # mm
X, WHEEL_Y, MASK_Y = WIDTH / 2, 76, 188
RADIUS, MASK_RADIUS, NOTCH = 50, 47, 29
SLOTS, WINDOW = 16, 4
STEP = 360 / SLOTS


def windows(ring, width=WINDOW):
    wrapped = ring + ring[:width - 1]
    return [wrapped[i:i + width] for i in range(len(ring))]


def rings(width=WINDOW):
    """Generate every ring starting at its unique all-zero window."""
    slots = 1 << width
    zero = '0' * width

    def search(prefix, seen):
        if len(prefix) == slots:
            if len(set(windows(prefix, width))) == slots:
                yield prefix
            return
        for bit in '01':
            word = (prefix + bit)[-width:]
            if word not in seen:
                yield from search(prefix + bit, seen | {word})

    yield from search(zero, {zero})


def opposite_distances(ring, width=WINDOW):
    words = windows(ring, width)
    half = len(ring) // 2
    return tuple(sum(a != b for a, b in zip(words[i], words[i + half]))
                 for i in range(half))


def mirror_pairs(ring):
    """Indices of opposite five-bit pairs in which every digit changes."""
    return tuple(i for i, d in enumerate(opposite_distances(ring, 5)) if d == 5)


def mirror_ring():
    return max(rings(5), key=lambda ring: len(mirror_pairs(ring)))


def make_ring(opposite=False):
    """Take the first ring with the requested property."""
    return next(r for r in rings() if not opposite or set(opposite_distances(r)) == {1})


def point(y, radius, angle):
    a = radians(angle)
    return X + radius * sin(a), y - radius * cos(a)


def coords(y, radius, angle):
    return ' '.join(f'{v:.3f}' for v in point(y, radius, angle))


def text(x, y, label, size, weight=400, extra=''):
    return (f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" '
            f'font-weight="{weight}"{extra}>{escape(label)}</text>')


def cross(y):
    return (f'<path d="M {X-1.6} {y} h 3.2 M {X} {y-1.6} v 3.2" '
            'fill="none" stroke="currentColor" stroke-width="0.25"/>')


def mask_outline(left, right, opposite):
    if opposite:
        path = [f'M {coords(MASK_Y, MASK_RADIUS, right)}']
        for offset in (180, 360):
            path.extend([
                f'A {MASK_RADIUS} {MASK_RADIUS} 0 0 1 {coords(MASK_Y, MASK_RADIUS, left + offset)}',
                f'L {coords(MASK_Y, NOTCH, left + offset)}',
                f'A {NOTCH} {NOTCH} 0 0 1 {coords(MASK_Y, NOTCH, right + offset)}',
                f'L {coords(MASK_Y, MASK_RADIUS, right + offset)}',
            ])
        return ' '.join(path) + ' Z'
    return (f'M {coords(MASK_Y, MASK_RADIUS, right)} '
            f'A {MASK_RADIUS} {MASK_RADIUS} 0 1 1 {coords(MASK_Y, MASK_RADIUS, left)} '
            f'L {coords(MASK_Y, NOTCH, left)} '
            f'A {NOTCH} {NOTCH} 0 0 1 {coords(MASK_Y, NOTCH, right)} Z')


def sheet(opposite=False, *, mirror=False):
    opposite = opposite or mirror
    step = STEP / 2 if mirror else STEP
    half = step * (5 if mirror else WINDOW) / 2
    left, right = -half, half
    mask = mask_outline(left, right, opposite)
    title = 'Five-Bit Mirror' if mirror else ('Opposite Keyholes' if opposite else 'Four-Bit Keyhole')
    desc = ('A printable wheel with two five-digit notches. Find where every bit changes '
            'across a half-turn.' if mirror else
            'A printable wheel with two opposite notches. Compare the four-bit words '
            'a half-turn apart.' if opposite else 'A printable paper wheel and notched mask. '
            'Spin the wheel to read every four-bit word once through the notch.')
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}mm" '
           f'height="{HEIGHT}mm" viewBox="0 0 {WIDTH} {HEIGHT}" '
           'role="img" aria-labelledby="title desc">',
           f'<title id="title">{title}</title>',
           f'<desc id="desc">{desc}</desc>',
           '<rect width="100%" height="100%" fill="white"/>',
           '<g fill="#172a32" color="#172a32" font-family="sans-serif" text-anchor="middle">',
           text(X, 13, title.upper(), 6.5, 800, ' letter-spacing="1"'),
           text(X, 20, 'A half-turn puzzle in sixteen pairs' if mirror else
                'A half-turn puzzle in eight pairs' if opposite else
                'A cut-and-turn puzzle in sixteen stops', 3.5),
           f'<circle id="wheel-cut" cx="{X}" cy="{WHEEL_Y}" r="{RADIUS}" '
           'fill="white" stroke="currentColor" stroke-width="0.35"/>']
    for i, bit in enumerate(mirror_ring() if mirror else make_ring(opposite)):
        boundary = left + i * step
        center = boundary + step / 2
        x, y = point(WHEEL_Y, 39, center)
        svg.extend([
            f'<path class="tick" d="M {coords(WHEEL_Y, 32, boundary)} '
            f'L {coords(WHEEL_Y, RADIUS, boundary)}" stroke="#71868b" stroke-width="0.3"/>',
            text(x, y, bit, 5.2 if mirror else 7.3, 700,
                 f' class="bit" dominant-baseline="central" '
                 f'transform="rotate({center:g} {x:.3f} {y:.3f})"'),
        ])
    svg.extend([
        cross(WHEEL_Y),
        text(X, WHEEL_Y + 9, '01 / WHEEL', 3.5, 700),
        f'<path id="mask-cut" d="{mask}" fill="white" stroke="currentColor" stroke-width="0.35"/>',
        text(X, MASK_Y - 20, 'READ LEFT TO RIGHT', 2.9, 700),
        f'<path d="M {X-13} {MASK_Y-16} h 26 m -2 -1.5 l 2 1.5 -2 1.5" '
        'fill="none" stroke="currentColor" stroke-width="0.35"/>',
        cross(MASK_Y),
        text(X, MASK_Y + 11, '02 / MASK', 3.5, 700),
        text(X, MASK_Y + 18, 'HOLD BOTH PIECES TO TURN' if opposite else 'Hold me still.', 3,
             extra=f' transform="rotate(180 {X} {MASK_Y + 18})"' if opposite else ''),
        text(X, 248, 'Print on one sheet. Cut out the wheel and the notched mask.', 3.35),
        text(X, 254, 'Lay the mask on top, printed sides up; pin the two crosses with a paper fastener.', 3.35),
        text(X, 260, 'Align the notches with the ticks. Read the top word, then turn both pieces to read the other.'
             if opposite else 'Align the notch edges with two ticks. Start at 0000; turn the rim one tick at a time.', 3.35),
        text(X, 266, 'How many stops in a row can you change every digit with a half-turn?'
             if mirror else 'What stays true about the pair as you advance the wheel one tick at a time?'
             if opposite else 'Can you find all sixteen words before you see a repeat?', 3.65, 700),
        '</g>', '</svg>',
    ])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    editions = parser.add_mutually_exclusive_group()
    editions.add_argument('--opposite', action='store_true', help='draw the two-notch half-turn puzzle')
    editions.add_argument('--mirror', action='store_true', help='draw the five-bit complement puzzle')
    args = parser.parse_args()
    print(sheet(args.opposite, mirror=args.mirror), end='')
