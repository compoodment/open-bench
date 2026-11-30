#!/usr/bin/env python3
"""Print the 63-peg Three Steps Home study with one colored triangle per shape."""

from collections import defaultdict
from math import cos, sin, tau

PEGS = 63
FACTORS = (22, 37, 4)
COLORS = ('#ffa27d', '#d1afff', '#78dcf3', '#b6df81')


def triangles(factor):
    groups = defaultdict(list)
    fixed = []
    visited = set()
    for start in range(PEGS):
        if start in visited:
            continue
        middle = start * factor % PEGS
        end = middle * factor % PEGS
        if end * factor % PEGS != start:
            raise ValueError('the multiplier must return every peg in three steps')
        visited.update((start, middle, end))
        if start == middle:
            fixed.append(start)
            continue
        a, b, c = sorted((start, middle, end))
        gaps = tuple(sorted((b - a, c - b, PEGS - c + a)))
        groups[gaps].append((a, b, c))
    return groups, fixed


def peg(index, x, y, radius):
    angle = tau * index / PEGS
    return f'{x + radius * sin(angle):.3f},{y - radius * cos(angle):.3f}'


def polygon(vertices, x, y, radius, attrs=''):
    points = ' '.join(peg(i, x, y, radius) for i in vertices)
    return f'<polygon points="{points}"{attrs}/>'


def svg():
    panels = [triangles(factor) for factor in FACTORS]
    shapes = sorted({shape for groups, _ in panels for shape in groups})
    colors = dict(zip(shapes, COLORS, strict=True))
    yield ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 864 512" '
           'role="img" aria-labelledby="title desc" font-family="monospace">')
    yield '<title id="title">Chord Loom / Triangle Key</title>'
    yield ('<desc id="desc">Three 63-peg rings show multiplication by 22, 37, and 4. '
           'Colored outlines pick out one triangle of each shape per ring. The same color '
           'means the same shape across rings. The key lists the three gaps around the rim '
           'between successive vertices. Gold dots mark fixed pegs.</desc>')
    yield '<rect width="864" height="512" fill="#121927"/>'
    yield '<g fill="#e1eaf8">'
    yield '<text x="24" y="34" font-size="22">CHORD LOOM / TRIANGLE KEY</text>'
    yield '<text x="24" y="59" font-size="13">63 pegs · one bright triangle per shape · gold pegs stay put</text>'
    for x, factor, (groups, fixed) in zip((152, 432, 712), FACTORS, panels, strict=True):
        yield f'<g data-factor="{factor}" text-anchor="middle">'
        yield f'<text x="{x}" y="97" font-size="20">×{factor}</text>'
        yield f'<circle cx="{x}" cy="225" r="110" fill="none" stroke="#58667e"/>'
        yield '<g fill="none" stroke="#8593ae" stroke-opacity="0.38" stroke-width="0.9">'
        for shape in sorted(groups):
            for vertices in groups[shape][1:]:
                yield polygon(vertices, x, 225, 110)
        yield '</g><g fill="none" stroke-width="2.4" stroke-linejoin="round">'
        for shape in sorted(groups):
            gaps = ','.join(map(str, shape))
            yield polygon(groups[shape][0], x, 225, 110,
                          f' stroke="{colors[shape]}" data-gaps="{gaps}"')
        yield '</g><g fill="#ffda83">'
        for i in fixed:
            cx, cy = peg(i, x, 225, 110).split(',')
            yield f'<circle cx="{cx}" cy="{cy}" r="2"/>'
        count = sum(map(len, groups.values()))
        noun = 'shape' if len(groups) == 1 else 'shapes'
        yield '</g>'
        yield f'<text x="{x}" y="359" font-size="13">{count} triangles / {len(groups)} {noun}</text>'
        yield '</g>'
    yield '<path d="M24 381 H840" stroke="#58667e"/>'
    yield '<text x="24" y="405" font-size="13">SHAPE KEY / gaps in pegs around the rim, sorted</text>'
    for x, (gaps, color) in zip((120, 328, 536, 744), colors.items(), strict=True):
        a, b, _ = gaps
        yield polygon((0, a, a + b), x, 451, 23, f' fill="none" stroke="{color}" stroke-width="2"')
        label = ' / '.join(map(str, gaps))
        yield f'<text x="{x}" y="493" text-anchor="middle" font-size="13">{label}</text>'
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(svg()))
