#!/usr/bin/env python3
"""Draw every three-way echo family of six hits on sixteen slots."""

from collections import Counter, defaultdict
from itertools import combinations
import math

SLOTS = 16
HITS = 6
COLORS = ('#f4af65', '#73d9cf', '#c4a6ff')


def gaps(pattern):
    return tuple((b - a) % SLOTS
                 for a, b in zip(pattern, pattern[1:] + pattern[:1]))


def gap_key(g):
    return min(order[i:] + order[:i]
               for order in (g, g[::-1]) for i in range(len(g)))


def echo(pattern):
    mask = sum(1 << x for x in pattern)
    return tuple((mask & ((mask << d) | (mask >> (SLOTS - d)))).bit_count()
                 for d in range(SLOTS))


def survey():
    groups = defaultdict(list)
    # Fix one hit at zero. The least gap word picks one start and direction;
    # ties give exactly the same tuple of hit positions, not extra copies.
    for tail in combinations(range(1, SLOTS), HITS - 1):
        pattern = (0,) + tail
        g = gaps(pattern)
        if g == gap_key(g):
            groups[echo(pattern)].append(pattern)
    return groups


def plate(groups):
    ink, muted = '#f7ecda', '#a8b8cd'
    largest = max(map(len, groups.values()))
    families = [(profile, members) for profile, members in sorted(groups.items())
                if len(members) == largest]
    histogram = Counter(map(len, groups.values()))
    names = {gaps(p): f'{i}{letter}'
             for i, (_, members) in enumerate(families, 1)
             for letter, p in zip('ABC', members)}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="578" viewBox="0 0 900 578" role="img" aria-labelledby="title desc">',
           '<title id="title">Echo Triplets</title>',
           '<desc id="desc">The three largest families of six-hit rhythms on sixteen slots. Each family has three rhythms with identical circular self-overlap counts, but different hit patterns even allowing rotations and reversals.</desc>',
           '<rect width="900" height="578" rx="18" fill="#141c2b"/>']

    def text(x, y, value, size=14, color=ink, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="monospace" text-anchor="{anchor}">{value}</text>')

    text(32, 54, 'ECHO TRIPLETS', 34)
    text(32, 81, 'Six hits / sixteen slots / three ways to make the same echo', 15, muted)
    text(110, 120, 'HIT GRID', 14, muted)
    text(530, 120, 'HITS THAT OVERLAP AT EACH DELAY', 14, muted)
    for slot in range(SLOTS):
        text(116 + 24 * slot, 142, str(slot), 11, muted, 'middle')
        text(539 + 20 * slot, 142, str(slot), 11, muted, 'middle')

    for i, (profile, members) in enumerate(families, 1):
        y = 152 + (i - 1) * 112
        color = COLORS[(i - 1) % len(COLORS)]
        svg.append(f'<rect x="26" y="{y}" width="848" height="102" rx="10" fill="#1f2b3e"/>')
        for row, (letter, pattern) in enumerate(zip('ABC', members)):
            name = f'{i}{letter}'
            cy = y + 23 + row * 28
            target = tuple(sorted(3 * hit % SLOTS for hit in pattern))
            text(48, cy + 5, name, 15, color)
            svg.append(f'<g data-rhythm="{name}" data-times-three="{names[gap_key(gaps(target))]}">')
            for slot in range(SLOTS):
                hit = slot in pattern
                svg.append(f'<circle data-slot="{slot}" data-hit="{int(hit)}" cx="{116 + 24 * slot}" cy="{cy}" r="{7 if hit else 3}" fill="{color if hit else "#52637b"}"><title>{name}, slot {slot}: {"hit" if hit else "rest"}</title></circle>')
            svg.append('</g>')
        for d, count in enumerate(profile):
            x, base = 532 + 20 * d, y + 85
            svg.append(f'<rect data-family="{i}" data-delay="{d}" data-count="{count}" x="{x}" y="{base - 9 * count}" width="14" height="{9 * count}" rx="2" fill="{color}"><title>Delay {d}: {count} overlaps</title></rect>')
            text(x + 7, base - 9 * count - 5, str(count), 11, ink, 'middle')

    text(32, 508, f'{math.comb(SLOTS, HITS):,} placements → {sum(map(len, groups.values())):,} distinct rhythms → {len(groups):,} echo profiles.', 15)
    text(32, 531, 'After merging rotations and reversals: ' + ' · '.join(
        f'{n} {label}' for n, label in zip((histogram[1], histogram[2], histogram[3]),
                                         ('singles', 'pairs', 'triplets'))), 14, muted)
    text(32, 554, 'Multiply hit positions by 3 (wrapping at 16): families 1 and 3 swap.', 14, muted)
    return '\n'.join(svg + ['</svg>', ''])


if __name__ == '__main__':
    print(plate(survey()), end='')
