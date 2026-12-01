#!/usr/bin/env python3
"""Draw where one extra space helps on the slowest half-full ring roads."""

from itertools import accumulate
from math import comb

from spare_slot import BG, FAST, INK, MUTED, SAME, clearing_tick, inserted

EXAMPLE = (3, 2, 0, 0, 1, 2, 0, 0)


def first_ledge(gaps):
    """Return the heights and first height-one car, starting at the unique low."""
    heights = tuple(accumulate((gap - 1 for gap in gaps), initial=0))
    if len(gaps) < 2 or heights[-1] != 0 or min(heights[1:-1]) < 1:
        raise ValueError('start at the unique lowest car of a half-full road')
    return heights, heights.index(1)


def catalan(n):
    return comb(2*n, n) // (n+1)


def counts(k):
    """Labeled worst-case roads, indexed by number of helpful gaps minus one."""
    # Encode each gap by that many up steps then one down step. Strip the
    # outer up/down from the positive walk. The first return of the remaining
    # walk corresponds to car j at height one. Its first component has j
    # down steps, followed by a free walk with k-1-j down steps.
    return tuple(2*k * catalan(k-a-1) * catalan(a-1) for a in range(1, k))


def render():
    heights, j = first_ledge(EXAMPLE)
    k = len(EXAMPLE)
    histogram = counts(k)
    x = lambda i: 96 + 90*i
    y = lambda h: 281 - 33*h
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="718" viewBox="0 0 920 718" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: The First Ledge</title>',
           '<desc id="desc">For a slowest-clearing half-full road, trace the heights gap minus one from the unique low car. An extra space helps after the first height-one car and after every remaining car before the low. The count of helpful gaps has a symmetric distribution.</desc>',
           f'<rect width="920" height="718" fill="{BG}"/>',
           f'<g font-family="monospace" fill="{INK}">',
           f'<text x="44" y="38" font-size="13" fill="{MUTED}">TRAFFIC ETCH / 8 CARS / SLOWEST STARTS ONLY</text>',
           '<text x="42" y="88" font-size="44" font-weight="bold">THE FIRST LEDGE</text>',
           '<text x="44" y="116" font-size="15">Where does a spare space help when a road takes the full seven ticks?</text>',
           '<text x="44" y="151" font-size="13">HEIGHT PROFILE: WALK FROM THE UNIQUE LOW, ADDING GAP SIZE MINUS ONE</text>',
           f'<path d="M {x(0)} {y(1)} H {x(k)}" stroke="{MUTED}" stroke-opacity=".35" stroke-dasharray="4 6"/>',
           f'<text x="44" y="{y(1)+4}" font-size="13" fill="{MUTED}">+1</text>',
           f'<polyline points="{" ".join(f"{x(i)},{y(h)}" for i,h in enumerate(heights))}" fill="none" stroke="{MUTED}" stroke-width="2"/>']
    for i, h in enumerate(heights):
        svg.append(f'<circle cx="{x(i)}" cy="{y(h)}" r="{7 if i == j else 5}" fill="{FAST if i == j else INK}"/>')
    svg += [f'<text x="{x(j)}" y="{y(1)-19}" text-anchor="middle" font-size="13" fill="{FAST}">FIRST +1</text>',
            '<text x="96" y="306" text-anchor="middle" font-size="13">LOW</text>',
            f'<text x="{x(k)}" y="306" text-anchor="middle" font-size="13">LOW AGAIN</text>']
    for i in range(k):
        tick = clearing_tick(inserted(EXAMPLE, i))
        cx = x(i) + 45
        color = FAST if i >= j else SAME
        svg.extend([f'<rect class="gap" data-gap="{i}" data-tick="{tick}" x="{cx-19}" y="320" width="38" height="27" rx="4" fill="{color}"><title>Add one space after car {i}: clears at tick {tick}</title></rect>',
                    f'<text x="{cx}" y="339" text-anchor="middle" font-size="14" fill="{BG}">{tick}</text>'])
    svg += [f'<text x="44" y="373" font-size="13" fill="{MUTED}">Boxes show the new clearing tick for each gap. Mint = sooner.</text>',
            f'<path d="M 44 394 H 876" stroke="{MUTED}" stroke-opacity=".35"/>',
            f'<text x="44" y="424" font-size="14">ALL {sum(histogram):,} SEVEN-TICK STARTS ON A 16-SLOT RING</text>',
            '<text x="44" y="453" font-size="12">HELPFUL GAPS</text>']
    for a, count in enumerate(histogram, 1):
        yy = 467 + 27*(a-1)
        width = 560 * count // max(histogram)
        svg.extend([f'<text x="112" y="{yy+13}" text-anchor="end" font-size="14">{a}</text>',
                    f'<rect class="bar" data-helpful="{a}" data-count="{count}" x="133" y="{yy}" width="{width}" height="16" rx="3" fill="{FAST}"/>',
                    f'<text x="{145+width}" y="{yy+13}" font-size="13">{count:,}</text>'])
    svg += [f'<text x="44" y="689" font-size="13" fill="{MUTED}">The counts mirror: a road with a helpful gaps is as common as one with 8 − a.</text>', '</g></svg>']
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(), end='')
