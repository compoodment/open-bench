#!/usr/bin/env python3
"""Draw a cut-and-turn binary wheel on one letter-size sheet."""

from math import cos, radians, sin
from xml.sax.saxutils import escape

WIDTH, HEIGHT = 215.9, 279.4  # mm
X, WHEEL_Y, MASK_Y = WIDTH / 2, 76, 188
RADIUS, MASK_RADIUS, NOTCH = 50, 47, 29
SLOTS, WINDOW = 16, 4
STEP = 360 / SLOTS


def windows(ring):
    wrapped = ring + ring[:WINDOW - 1]
    return [wrapped[i:i + WINDOW] for i in range(len(ring))]


def make_ring():
    """Find the first ring starting at 0000, visiting each word once."""
    def search(prefix, seen):
        if len(prefix) == SLOTS:
            return prefix if len(set(windows(prefix))) == SLOTS else None
        for bit in '01':
            word = prefix[-3:] + bit
            if word not in seen:
                result = search(prefix + bit, seen | {word})
                if result is not None:
                    return result
        return None

    ring = search('0000', {'0000'})
    if ring is None:
        raise RuntimeError('No ring found')
    return ring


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


def sheet():
    half = STEP * WINDOW / 2
    left, right = -half, half
    mask = (f'M {coords(MASK_Y, MASK_RADIUS, right)} '
            f'A {MASK_RADIUS} {MASK_RADIUS} 0 1 1 {coords(MASK_Y, MASK_RADIUS, left)} '
            f'L {coords(MASK_Y, NOTCH, left)} '
            f'A {NOTCH} {NOTCH} 0 0 1 {coords(MASK_Y, NOTCH, right)} Z')
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}mm" '
           f'height="{HEIGHT}mm" viewBox="0 0 {WIDTH} {HEIGHT}" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Four-Bit Keyhole</title>',
           '<desc id="desc">A printable paper wheel and notched mask. Spin the wheel '
           'to read every four-bit word once through the notch.</desc>',
           '<rect width="100%" height="100%" fill="white"/>',
           '<g fill="#172a32" color="#172a32" font-family="sans-serif" text-anchor="middle">',
           text(X, 13, 'FOUR-BIT KEYHOLE', 6.5, 800, ' letter-spacing="1"'),
           text(X, 20, 'A cut-and-turn puzzle in sixteen stops', 3.5),
           f'<circle id="wheel-cut" cx="{X}" cy="{WHEEL_Y}" r="{RADIUS}" '
           'fill="white" stroke="currentColor" stroke-width="0.35"/>']
    for i, bit in enumerate(make_ring()):
        boundary = left + i * STEP
        center = boundary + STEP / 2
        x, y = point(WHEEL_Y, 39, center)
        svg.extend([
            f'<path class="tick" d="M {coords(WHEEL_Y, 32, boundary)} '
            f'L {coords(WHEEL_Y, RADIUS, boundary)}" stroke="#71868b" stroke-width="0.3"/>',
            text(x, y, bit, 7.3, 700,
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
        text(X, MASK_Y + 18, 'Hold me still.', 3),
        text(X, 248, 'Print on one sheet. Cut out the wheel and the notched mask.', 3.35),
        text(X, 254, 'Lay the mask on top, printed sides up; pin the two crosses with a paper fastener.', 3.35),
        text(X, 260, 'Align the notch edges with two ticks. Start at 0000; turn the rim one tick at a time.', 3.35),
        text(X, 266, 'Can you find all sixteen words before you see a repeat?', 3.65, 700),
        '</g>', '</svg>',
    ])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(sheet(), end='')
