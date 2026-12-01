#!/usr/bin/env python3
"""Draw the first ties in the unoriented three-hit census (SVG to stdout)."""

from collections import Counter, defaultdict
from itertools import combinations


def gaps(hits, n):
    return tuple(b - a for a, b in zip(hits, hits[1:] + (hits[0] + n,)))


def turns(word):
    return (word[i:] + word[:i] for i in range(len(word)))


def shape(word, mirror=True):
    # Four gaps cannot be freely permuted: only turns and reversal are allowed.
    return min(min(turns(word)), min(turns(word[::-1]))) if mirror else min(turns(word))


def card(hits, n, size, mirror=True):
    return Counter(shape(gaps(subset, n), mirror) for subset in combinations(hits, size))


def ties(n, k):
    """List dihedrally distinct rhythms with equal three-hit counts (k >= 3)."""
    seen = set()
    bins = defaultdict(list)
    for tail in combinations(range(1, n), k - 1):
        hits = (0,) + tail
        word = gaps(hits, n)
        if word in seen:
            continue
        seen.update(turns(word))
        seen.update(turns(word[::-1]))
        bins[tuple(sorted(card(hits, n, 3).items()))].append(hits)
    return [tuple(group) for group in bins.values() if len(group) > 1]


def witness(pair, n):
    a, b = (card(hits, n, 4) for hits in pair)
    key = next(key for key in sorted(a.keys() | b.keys()) if a[key] != b[key])
    return key, (a[key], b[key])


def plate():
    n = 18
    groups = ties(n, 9)
    ink, muted, accent, rest = '#f9eee2', '#a8bbce', '#ffd17c', '#47566f'
    colors = ('#79e5d6', '#d2adff')
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="546" viewBox="0 0 880 546" role="img" aria-labelledby="title desc">',
           '<title id="title">The Fourth Knock</title>',
           '<desc id="desc">Four pairs of eighteen-slot rhythms match on all unoriented three-hit shapes. Each row pair is accompanied by a four-hit shape and its differing counts.</desc>',
           '<rect width="880" height="546" rx="18" fill="#141c2b"/>']

    def text(x, y, value, size=15, color=ink, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="monospace" text-anchor="{anchor}">{value}</text>')

    text(32, 54, 'THE FOURTH KNOCK', 34)
    text(32, 84, 'On 18 slots, four pairs fool every mirror-blind triple count.', 17, muted)
    text(94, 122, '18-SLOT HIT GRID', 14, muted)
    text(555, 122, 'FOUR-HIT GAP SHAPE', 14, muted)
    text(792, 122, 'COUNT', 14, muted, 'middle')
    for idx, pair in enumerate(groups, 1):
        y = 138 + 79 * (idx - 1)
        key, counts = witness(pair, n)
        svg.append(f'<g data-pair="{idx}" data-shape="{",".join(map(str, key))}">')
        svg.append(f'<rect x="26" y="{y}" width="828" height="69" rx="10" fill="#1f2b3e"/>')
        text(44, y + 41, f'{idx:02}', 18, muted)
        text(555, y + 41, ' / '.join(map(str, key)), 17, accent)
        for row, (hits, color, count) in enumerate(zip(pair, colors, counts)):
            cy = y + 21 + row * 27
            svg.append(f'<g data-row="{row}" data-count="{count}">')
            for i in range(n):
                hit = i in hits
                svg.append(f'<circle data-slot="{i}" cx="{96 + 23 * i}" cy="{cy}" r="{5 if hit else 2.5}" fill="{color if hit else rest}"/>')
            text(792, cy + 6, count, 18, color, 'middle')
            svg.append('</g>')
        svg.append('</g>')
    text(32, 483, 'For each pair, the gold gaps name a four-hit shape that breaks the tie.', 15, muted)
    text(32, 512, 'Keep clockwise and counterclockwise triples separate and all four ties break.', 15, muted)
    return '\n'.join(svg + ['</svg>', ''])


if __name__ == '__main__':
    print(plate(), end='')
