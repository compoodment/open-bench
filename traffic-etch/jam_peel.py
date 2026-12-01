#!/usr/bin/env python3
"""Draw a traffic forecast using only adjacent pairs. SVG to stdout."""

START = '10100010100010001111111010101010'
N, TICKS = len(START), 10
X, Y, DX, DY = 115, 177, 22, 30
INK, MUTED = '#f0f3f9', '#bbc6d6'
CAR, GAP, CROSS = '#f7a868', '#9eb6ff', '#fdfbf4'


def pairs(bits):
    n = len(bits)
    return tuple({i for i in range(n) if bits[i] == bits[(i+1) % n] == value}
                 for value in '10')


def advance(cars, gaps, n):
    """Move 11 left and 00 right; omit both arrivals where they meet."""
    left = {(i-1) % n for i in cars}
    right = {(i+1) % n for i in gaps}
    collision = left & right
    return left - collision, right - collision, collision


def forecast(bits, ticks):
    cars, gaps = pairs(bits)
    erased = set()
    for _ in range(ticks):
        yield cars, gaps, erased
        cars, gaps, erased = advance(cars, gaps, len(bits))


def mark(kind, x, y, extra=''):
    if kind == '11':
        return f'<rect {extra} x="{x-5}" y="{y-5}" width="10" height="10" rx="1" fill="{CAR}"/>'
    if kind == '00':
        return f'<circle {extra} cx="{x}" cy="{y}" r="5" fill="{GAP}"/>'
    return (f'<path {extra} d="M{x-4} {y-4}l8 8m0 -8l-8 8" '
            f'fill="none" stroke="{CROSS}" stroke-width="2.5" stroke-linecap="round"/>')


def render():
    rows = list(forecast(START, TICKS))
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="594" viewBox="0 0 920 594" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: A Jam in Six Bites</title>',
           '<desc id="desc">Adjacent car pairs travel left, adjacent empty pairs travel right, and both disappear where their paths meet. The jam loses six pairs and clears at tick nine.</desc>',
           '<rect width="920" height="594" fill="#101824"/>',
           f'<g fill="{INK}" font-family="monospace">',
           f'<text x="45" y="39" font-size="13" fill="{MUTED}">TRAFFIC ETCH / PAIR FORECAST</text>',
           '<text x="43" y="83" font-size="36" font-weight="bold">A JAM IN SIX BITES</text>',
           f'<text x="45" y="112" font-size="14" fill="{MUTED}">16 cars on a 32-space ring. Once you mark the pairs, forget the individual cars.</text>',
           '<rect x="99" y="160" width="714" height="304" rx="8" fill="#162233"/>',
           f'<text x="854" y="151" text-anchor="middle" font-size="11" fill="{MUTED}">11 LEFT</text>']
    for col in range(0, N, 4):
        x = X + DX*col
        svg.extend([f'<text x="{x}" y="151" text-anchor="middle" font-size="11" fill="{MUTED}">{col:02}</text>',
                    f'<path d="M{x} 160V464" stroke="#26354a"/>'])
    for t, (cars, gaps, erased) in enumerate(rows):
        y = Y + DY*t
        svg.extend([f'<path d="M99 {y}H813" stroke="#26354a"/>',
                    f'<text x="80" y="{y+4}" text-anchor="end" font-size="12" fill="{MUTED}">t{t:02}</text>',
                    f'<text x="854" y="{y+4}" text-anchor="middle" font-size="13" fill="{CAR if cars else MUTED}">{len(cars)}</text>'])
        if t+1 < TICKS:
            for movers, direction, color in ((cars, -1, CAR), (gaps, 1, GAP)):
                for i in sorted(movers):
                    # No path crosses the seam in the featured example.
                    if 0 <= i+direction < N:
                        svg.append(f'<path d="M{X+DX*i} {y}l{DX*direction} {DY}" stroke="{color}" stroke-opacity=".54" stroke-width="1.5"/>')
    for t, (cars, gaps, erased) in enumerate(rows):
        svg.append(f'<g data-tick="{t}">')
        for kind, indices in (('11', cars), ('00', gaps), ('meet', erased)):
            for i in sorted(indices):
                svg.append(mark(kind, X+DX*i, Y+DY*t, f'data-kind="{kind}" data-slot="{i}"'))
        svg.append('</g>')
    for kind, x, label in (('11', 47, '11  car pair, left'), ('00', 291, '00  empty pair, right'), ('meet', 566, 'Both vanish on arrival')):
        svg.extend([mark(kind, x, 496), f'<text x="{x+15}" y="501" font-size="14">{label}</text>'])
    svg.extend([f'<text x="45" y="545" font-size="13" fill="{MUTED}">A marker sits at the first space of its pair. The road wraps; time runs down.</text>',
                f'<text x="45" y="567" font-size="13" fill="{MUTED}">Each 0011 wipes out one marker of each kind: neither arrives at the middle bond.</text>',
                '</g></svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(), end='')
