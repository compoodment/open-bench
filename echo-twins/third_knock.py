#!/usr/bin/env python3
"""Draw a three-hit fingerprint for each Echo Quartet (SVG on stdout)."""

from collections import Counter
from itertools import combinations
from math import cos, sin, tau

from family import SLOTS, gaps
from quartets import HALF, PAIR_COLORS, REST, pairs, survey


def shapes(pattern):
    # With three gaps, rotations and reversal generate every permutation.
    return Counter(tuple(sorted(gaps(triple))) for triple in combinations(pattern, 3))


def keys():
    return sorted({tuple(sorted(gaps(t))) for t in combinations(range(SLOTS), 3)})


def families():
    return [sum(pairs(members), ()) for _, members in sorted(survey(HALF).items())
            if len(members) == 4]


def fingerprint_key(groups):
    cards = [[shapes(p) for p in group] for group in groups]
    candidates = keys()
    for size in range(1, len(candidates) + 1):
        for probe in combinations(candidates, size):
            if all(len({tuple(card[k] for k in probe) for card in group}) == len(group)
                   for group in cards):
                return probe
    raise ValueError('Three-hit shapes do not separate these rhythms')


def plate():
    ink, muted = '#f7ecda', '#a8b8cd'
    colors = ('#f4af65', '#73d9cf', '#c4a6ff')
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="712" viewBox="0 0 880 712" role="img" aria-labelledby="title desc">',
           '<title id="title">The Third Knock</title>',
           '<desc id="desc">Three shapes of hit triples distinguish the four rhythms within each Echo Quartet. Each column counts triples with the ring gaps drawn above it, regardless of rotation or reflection.</desc>',
           '<rect width="880" height="712" rx="18" fill="#141c2b"/>']

    def text(x, y, value, size=14, color=ink, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="monospace" text-anchor="{anchor}">{value}</text>')

    text(32, 54, 'THE THIRD KNOCK', 34)
    text(32, 84, 'Pairs of hits give the same echo. Triples tell the rhythms apart.', 16, muted)
    text(32, 116, 'HIT GRID', 14, muted)
    text(620, 116, 'HOW MANY TRIPLES FIT?', 14, muted, 'middle')
    groups = families()
    probe = fingerprint_key(groups)
    for j, (key, color) in enumerate(zip(probe, colors)):
        x = 469 + 148 * j
        pos = [(x + 31 * sin(tau * i / SLOTS), 160 - 31 * cos(tau * i / SLOTS))
               for i in range(SLOTS)]
        corners = {0, key[0], key[0] + key[1]}
        points = ' '.join(f'{a:.2f},{b:.2f}' for i, (a, b) in enumerate(pos) if i in corners)
        svg.append(f'<polygon points="{points}" fill="{color}" fill-opacity="0.16" stroke="{color}" stroke-width="1.5"/>')
        for i, (a, b) in enumerate(pos):
            svg.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="{3.5 if i in corners else 1.8}" fill="{color if i in corners else REST}"/>')
        text(x, 210, ' / '.join(map(str, key)), 15, color, 'middle')

    for n, group in enumerate(groups, 1):
        y = 225 + 136 * (n - 1)
        svg.append(f'<rect x="26" y="{y}" width="828" height="126" rx="10" fill="#1f2b3e"/>')
        text(45, y + 69, f'{n:02}', 18, muted)
        for row, pattern in enumerate(group):
            cy = y + 24 + row * 26
            svg.append(f'<g data-family="{n}" data-row="{row + 1}">')
            for i in range(SLOTS):
                hit = i in pattern
                color = PAIR_COLORS[row // 2] if hit else REST
                svg.append(f'<circle data-slot="{i}" data-hit="{int(hit)}" cx="{100 + 18 * i}" cy="{cy}" r="{5 if hit else 2.5}" fill="{color}"/>')
            counts = shapes(pattern)
            for j, (key, color) in enumerate(zip(probe, colors)):
                x = 469 + 148 * j
                count = counts[key]
                svg.append(f'<g data-gaps="{",".join(map(str, key))}" data-count="{count}"><title>{count} hit triples with gaps {key}</title>')
                for k in range(5):
                    svg.append(f'<rect x="{x - 37 + 13 * k}" y="{cy - 4}" width="10" height="8" rx="2" fill="{color if k < count else REST}"/>')
                text(x + 40, cy + 5, count, 15, color, 'middle')
                svg.append('</g>')
            svg.append('</g>')

    text(32, 665, 'Pick any three hits; measure the gaps around the ring, ignoring order.', 14, muted)
    text(32, 689, 'No two shapes work across all three families. These three do.', 14, muted)
    return '\n'.join(svg + ['</svg>', ''])


if __name__ == '__main__':
    print(plate(), end='')
