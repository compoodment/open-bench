#!/usr/bin/env python3
"""Draw the four-way circular echoes on a sixteen-slot loop."""

from collections import Counter, defaultdict
from itertools import combinations

from family import SLOTS, echo, gap_key, gaps

HALF = SLOTS // 2
PAIR_COLORS = ('#f4af65', '#73d9cf')
REST = '#52637b'


def survey(hits):
    groups = defaultdict(list)
    if hits == 0:
        return {echo(()): [()]}
    for tail in combinations(range(1, SLOTS), hits - 1):
        pattern = (0,) + tail
        word = gaps(pattern)
        if word == gap_key(word):
            groups[echo(pattern)].append(pattern)
    return groups


def complement(pattern):
    return tuple(i for i in range(SLOTS) if i not in pattern)


def pairs(members):
    """Arrange one quartet as two hit/rest pairs, up to rotation or reflection."""
    remaining = {gaps(p): p for p in members}
    result = []
    while remaining:
        first = remaining.pop(next(iter(remaining)))
        partner = remaining.pop(gap_key(gaps(complement(first))))
        result.append((first, partner))
    return result


def plate():
    ink, muted = '#f7ecda', '#a8b8cd'
    histograms = [Counter(map(len, survey(k).values())) for k in range(HALF)]
    half_groups = survey(HALF)
    histograms.append(Counter(map(len, half_groups.values())))
    quartets = [(p, pairs(m)) for p, m in sorted(half_groups.items()) if len(m) == 4]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="785" viewBox="0 0 880 785" role="img" aria-labelledby="title desc">',
           '<title id="title">Echo Quartets</title>',
           '<desc id="desc">The three families of four distinct rhythms with matching circular overlap on sixteen slots. In each family, swapping hits and rests trades the two rows of each color, up to rotation or reflection.</desc>',
           '<rect width="880" height="785" rx="18" fill="#141c2b"/>']

    def text(x, y, value, size=14, color=ink, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="monospace" text-anchor="{anchor}">{value}</text>')

    text(32, 54, 'ECHO QUARTETS', 34)
    text(32, 82, 'Sixteen slots. Three ways to have four rhythms share one echo.', 16, muted)
    text(32, 106, 'Rows of the same color swap hits and rests, then rotate or reflect to fit.', 15, muted)
    text(110, 142, 'HIT GRID', 14, muted)
    text(548, 142, 'OVERLAPS BY DELAY', 14, muted)
    for slot in range(SLOTS):
        text(116 + 24 * slot, 164, slot, 11, muted, 'middle')
    for delay in range(HALF + 1):
        text(561 + 33 * delay, 164, delay, 11, muted, 'middle')

    for number, (profile, pairing) in enumerate(quartets, 1):
        y = 174 + (number - 1) * 131
        svg.append(f'<rect x="26" y="{y}" width="828" height="120" rx="10" fill="#1f2b3e"/>')
        text(47, y + 66, f'{number:02}', 18, muted)
        for pair, (members, color) in enumerate(zip(pairing, PAIR_COLORS), 1):
            for row, pattern in enumerate(members, 1):
                cy = y + 19 + (pair - 1) * 59 + (row - 1) * 22
                svg.append(f'<g data-family="{number}" data-pair="{pair}" data-row="{row}">')
                for slot in range(SLOTS):
                    hit = slot in pattern
                    svg.append(f'<circle data-slot="{slot}" data-hit="{int(hit)}" cx="{116 + 24 * slot}" cy="{cy}" r="{6 if hit else 3}" fill="{color if hit else REST}"><title>Slot {slot}: {"hit" if hit else "rest"}</title></circle>')
                svg.append('</g>')
        for delay, count in enumerate(profile[:HALF + 1]):
            x, base = 552 + 33 * delay, y + 99
            svg.append(f'<rect data-delay="{delay}" data-family="{number}" data-count="{count}" x="{x}" y="{base - 8 * count}" width="18" height="{8 * count}" rx="2" fill="#c4a6ff"><title>Delay {delay}: {count} overlaps</title></rect>')
            text(x + 9, base - 8 * count - 5, count, 11, ink, 'middle')

    text(32, 594, 'FAMILY COUNTS BY NUMBER OF HITS', 15)
    for row, label in enumerate(('Hits', 'Singles', 'Pairs', 'Triplets', 'Quartets')):
        y = 620 + 24 * row
        text(32, y, label, 14, muted)
        for hits, histogram in enumerate(histograms):
            count = hits if row == 0 else histogram[row]
            text(174 + 77 * hits, y, str(count) if row == 0 or count else '·', 14,
                 '#c4a6ff' if hits == HALF else ink, 'middle')
    text(32, 751, 'Rotations and reflections count once. Delays 9–15 mirror 7–1.', 14, muted)
    text(32, 773, 'Above eight hits, swap all hits and rests to read the corresponding column.', 14, muted)
    return '\n'.join(svg + ['</svg>', ''])


if __name__ == '__main__':
    print(plate(), end='')
