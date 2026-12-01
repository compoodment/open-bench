#!/usr/bin/env python3
"""Draw two longest bottlenecks that need separate spare slots."""

from collections import Counter
from itertools import accumulate, combinations

from spare_slot import BG, FAST, INK, MUTED, SAME, clearing_tick, gaps, inserted

EXAMPLE = (3, 1, 0, 0, 2, 2, 0, 0)


def heights(road):
    return tuple(accumulate((gap - 1 for gap in road), initial=0))


def minimum_spares(road):
    """Minimum insertions to clear sooner, or zero if already clear."""
    h = heights(road)
    if h[-1]:
        raise ValueError('expected a half-full road')
    lows = [i for i, v in enumerate(h[:-1]) if v == min(h[:-1])]
    if not lows:
        return 0
    lengths = [b-a for a, b in zip(lows, lows[1:] + [lows[0] + len(road)])]
    longest = max(lengths)
    # Each first car after a low in a longest stretch must reach its
    # first minimum sooner. It cannot if its stretch is untouched.
    # Add one slot in the last gap of each such stretch: the preceding
    # car is exactly one above the low, so that earlier minimum ties it.
    return lengths.count(longest) if longest > 1 else 0


def census(k):
    return Counter(minimum_spares(gaps(cars, 2*k))
                   for cars in combinations(range(2*k), k))


def render():
    before = clearing_tick(EXAMPLE)
    tally = census(len(EXAMPLE))
    x = lambda i: 85 + 95*i
    y = lambda h: 248 - 34*h
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="930" height="704" viewBox="0 0 930 704" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: Two Bottlenecks</title>',
           '<desc id="desc">Two equally long stretches between the lowest cars make this road clear at tick three. One spare slot cannot help both stretches. Three pairs of spare slots bring the clearing tick down to two.</desc>',
           f'<rect width="930" height="704" fill="{BG}"/>',
           f'<g font-family="monospace" fill="{INK}">',
           f'<text x="44" y="36" font-size="13" fill="{MUTED}">TRAFFIC ETCH / 8 CARS / 16 → 18 SLOTS</text>',
           '<text x="41" y="83" font-size="43" font-weight="bold">TWO BOTTLENECKS</text>',
           '<text x="44" y="113" font-size="15">One spare slot does nothing. Put two in the right places and the road clears sooner.</text>',
           f'<text x="44" y="154" font-size="13" fill="{MUTED}">HEIGHT PROFILE: ADD THE GAP SIZE MINUS ONE AT EACH STEP</text>',
           f'<path d="M {x(0)} {y(0)} H {x(8)}" stroke="{MUTED}" stroke-opacity=".35" stroke-dasharray="4 6"/>',
           f'<polyline points="{" ".join(f"{x(i)},{y(h)}" for i,h in enumerate(heights(EXAMPLE)))}" fill="none" stroke="{MUTED}" stroke-width="2"/>']
    for i, h in enumerate(heights(EXAMPLE)):
        svg.append(f'<circle cx="{x(i)}" cy="{y(h)}" r="5" fill="{INK if h else SAME}"/>')
    for i in range(8):
        svg.append(f'<text x="{x(i)+47}" y="275" font-size="13" text-anchor="middle">{i+1}</text>')
    svg += [f'<text x="{x(8)}" y="275" text-anchor="end" font-size="12" fill="{MUTED}">GAP #</text>',
            '<text x="44" y="321" font-size="14">CLEARING TICK BY PAIR OF GAPS</text>']
    for i in range(8):
        gx, gy = 85 + 33*i, 363 + 33*i
        svg.extend([f'<text x="{gx+14}" y="353" text-anchor="middle" font-size="13">{i+1}</text>',
                    f'<text x="67" y="{gy+19}" text-anchor="middle" font-size="13">{i+1}</text>'])
        for j in range(i, 8):
            px = 85 + 33*j
            tick = clearing_tick(inserted(inserted(EXAMPLE, i), j))
            color = FAST if tick < before else '#384b62'
            svg.extend([f'<rect class="pair" data-a="{i+1}" data-b="{j+1}" data-tick="{tick}" x="{px}" y="{gy}" width="28" height="28" rx="4" fill="{color}"><title>Insert after gaps {i+1} and {j+1} as marked: tick {tick}</title></rect>',
                        f'<text x="{px+14}" y="{gy+19}" text-anchor="middle" font-size="14" fill="{BG if tick < before else INK}">{tick}</text>'])
    svg += [f'<text x="399" y="371" font-size="16" fill="{FAST}">Gap 4 + any of 6, 7, 8 saves one tick.</text>',
            '<text x="399" y="401" font-size="14">Each longest stretch needs its own slot.</text>',
            f'<text x="399" y="429" font-size="13" fill="{MUTED}">The diagonal puts both slots in the same gap.</text>',
            f'<path d="M 399 461 H 886" stroke="{MUTED}" stroke-opacity=".35"/>',
            f'<text x="399" y="493" font-size="13">ALL {sum(tally.values()):,} LABELED HALF-FULL ROADS ON 16 SLOTS</text>']
    for spares, roads in sorted(tally.items()):
        label = 'already clear' if not spares else f'need {spares} spare slot' + ('s' if spares != 1 else '')
        svg.append(f'<text x="399" y="{520 + 25*spares}" font-size="14" fill="{FAST if spares >= 2 else MUTED}">{roads:6,}  {label}</text>')
    svg.extend(['</g></svg>', ''])
    return '\n'.join(svg)


if __name__ == '__main__':
    print(render(), end='')
