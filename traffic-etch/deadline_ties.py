#!/usr/bin/env python3
"""Count tied longest bottlenecks on half-full rings; emit an SVG to stdout."""

from collections import Counter
from math import comb, log10


SIZES = (16, 32, 64, 128, 256)
SERIES = ((2, '#6ee7d6'), (3, '#ffbc73'), (4, '#c2a9fa'))
BG, INK, MUTED = '#101824', '#edf2f7', '#b9c9dc'


def joint_counts(k):
    """Map (clearing tick, minimum spare slots to clear earlier) to counts."""
    if k < 1:
        raise ValueError('need at least one car')
    shapes = [0] + [comb(2*j - 2, j - 1) // j for j in range(1, k + 1)]
    counts = {(0, 0): 2}  # the two alternating roads, already free-flowing
    for length in range(2, k + 1):
        # S[m]: ordered lists of strictly shorter stretches totaling m cars.
        cap = k - length
        short = [1] + [0]*cap
        for m in range(1, cap + 1):
            short[m] = sum(shapes[j] * short[m-j] for j in range(1, min(length-1, m)+1))
        blocks = [1]  # coefficients of S^0; then one short list per longest stretch
        for r in range(1, k//length + 1):
            remaining = k - r*length
            blocks = [sum(blocks[i] * short[m-i] for i in range(min(m+1, len(blocks))))
                      for m in range(remaining+1)]
            # Root at the start of a longest stretch: 2k choices of slot,
            # r roots per labeled road, even if the road is periodic.
            rooted = 2*k * shapes[length]**r * blocks[remaining]
            count, remainder = divmod(rooted, r)
            if remainder:
                raise ArithmeticError('rooted count must be divisible by the number of roots')
            counts[length-1, r] = count
    return counts


def spare_counts(k):
    counts = Counter()
    for (_, spares), count in joint_counts(k).items():
        counts[spares] += count
    return counts


def render():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="532" viewBox="0 0 880 532" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: Ties at the Deadline</title>',
           '<desc id="desc">Log-scale plot of the share of half-full starting roads that need at least two, three, or four spare slots to clear sooner. The share falls as rings grow.</desc>',
           f'<rect width="880" height="532" fill="{BG}"/>',
           f'<g font-family="monospace" fill="{INK}">',
           f'<text x="42" y="34" font-size="13" fill="{MUTED}">TRAFFIC ETCH / EXACT COUNTS, NO ROAD ENUMERATION</text>',
           '<text x="40" y="80" font-size="42" font-weight="bold">TIES AT THE DEADLINE</text>',
           '<text x="42" y="110" font-size="15">What share of half-full roads need multiple spare slots to clear sooner?</text>']
    x = lambda i: 118 + i*173
    y = lambda p: 156 - 36*log10(p/10)
    for power in range(1, -8, -1):
        p = 10.0**power
        svg.extend([f'<path d="M 104 {y(p):.0f} H 824" stroke="#35465c"/>',
                    f'<text x="95" y="{y(p)+4:.0f}" text-anchor="end" font-size="12" fill="{MUTED}">{p:g}%</text>'])
    svg.append(f'<text x="42" y="141" font-size="11" fill="{MUTED}">LOG SCALE</text>')
    tallies = [spare_counts(n//2) for n in SIZES]
    for i, n in enumerate(SIZES):
        svg.append(f'<text x="{x(i)}" y="466" text-anchor="middle" font-size="13">{n} slots</text>')
    ends = []
    for s, color in SERIES:
        points = []
        for i, (n, tally) in enumerate(zip(SIZES, tallies)):
            total = comb(n, n//2)
            count = sum(v for r, v in tally.items() if r >= s)
            p = 100*count/total
            points.append((x(i), y(p), n, count, total, p))
        coords = ' '.join(f'{px},{py:.3f}' for px, py, *_ in points)
        svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2"/>')
        for px, py, n, count, total, p in points:
            svg.append(f'<circle cx="{px}" cy="{py:.3f}" r="5" fill="{color}" data-slots="{n}" data-minimum="{s}" data-count="{count}"><title>{n} slots, {s}+ spares: {count:,} of {total:,} ({p:.4g}%)</title></circle>')
        py = points[-1][1]
        svg.append(f'<text x="{x(len(SIZES)-1)+13}" y="{py+4:.3f}" font-size="13" fill="{color}">{s}+</text>')
        ends.append((points[0][-1], points[-1][-1]))
    first, last = ends[0]
    svg.extend([f'<text x="42" y="495" font-size="15" fill="{SERIES[0][1]}">Two or more spares: {first:.3g}% at {SIZES[0]} slots → {last:.3g}% at {SIZES[-1]} slots.</text>',
                f'<text x="42" y="516" font-size="13" fill="{MUTED}">Labels at right: spare slots needed. Rotations count separately. Hover for counts.</text>',
                '</g></svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(), end='')
