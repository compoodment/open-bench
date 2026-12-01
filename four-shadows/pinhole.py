#!/usr/bin/env python3
"""Draw two connected pixel shapes with the same four shadows and one sealed cell."""
from itertools import product

from shadows import AXIS, DIRECTIONS, profile, switch

GRID = frozenset(product(AXIS, repeat=2))
RIM = {p for p in GRID if any(v in (AXIS.start, AXIS.stop - 1) for v in p)}
PADDING = frozenset({(-1, 0), (-1, 1), (-1, 2), (0, 0), (1, 1), (1, 2), (2, 1), (2, 2)})


def sealed(pixels):
    """Air can travel through an edge or a corner, starting at the board rim."""
    air = GRID - pixels
    reachable = set(air & RIM)
    pending = list(reachable)
    while pending:
        x, y = pending.pop()
        for dx, dy in product((-1, 0, 1), repeat=2):
            p = x + dx, y + dy
            if p in air and p not in reachable:
                reachable.add(p)
                pending.append(p)
    return air - reachable


def plate():
    ink, gray, teal, peach, gold = '#fbf3dd', '#a8abbd', '#65dfc5', '#ff9c88', '#ffd46d'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="470" viewBox="0 0 720 470" role="img" aria-labelledby="title desc">',
           '<title id="title">The Missing Middle</title>',
           '<desc id="desc">Two connected twelve-pixel shapes have the same counts along rows, columns, and both diagonals. Only the second shape has an empty cell surrounded on all eight sides.</desc>',
           '<rect width="720" height="470" rx="18" fill="#171923"/>',
           '<g font-family="monospace">']

    def text(x, y, value, size=14, color=ink):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{value}</text>')

    text(32, 54, 'THE MISSING MIDDLE', 32)
    text(34, 81, 'Same counts in four directions. Only one seals off a cell.')
    for (name, left, color), changed in zip((('A', 49, teal), ('B', 412, peach)), switch()):
        pixels = changed | PADDING
        holes = sealed(pixels)
        text(left, 120, name, 23, color)
        text(left + 34, 118, '12 pixels / one piece')
        svg.append(f'<g id="shape-{name.lower()}">')
        for y in AXIS:
            for x in AXIS:
                p = (x, y)
                px, py = left + 32*(x - AXIS.start), 133 + 32*(y - AXIS.start)
                kind = 'shared' if p in PADDING else 'changed' if p in changed else 'sealed' if p in holes else 'air'
                fill = {'shared': gray, 'changed': color, 'sealed': '#523d27', 'air': '#242735'}[kind]
                svg.append(f'<rect data-cell="{x},{y}" data-kind="{kind}" x="{px}" y="{py}" width="32" height="32" fill="{fill}"/>')
                if kind in ('air', 'sealed'):
                    stroke = gold if kind == 'sealed' else '#383c50'
                    svg.append(f'<rect x="{px+2}" y="{py+2}" width="28" height="28" fill="none" stroke="{stroke}"/>')
        svg.append('</g>')
        text(left, 350, 'No sealed air' if not holes else 'One sealed cell', color=ink if not holes else gold)

    text(34, 390, 'IDENTICAL COUNTS', 15)
    for i, (name, _, normal) in enumerate(DIRECTIONS):
        left = 34 + i*172
        text(left, 418, name, color=gray)
        counts = ' '.join(map(str, profile(switch()[0] | PADDING, normal)))
        svg.append(f'<text data-direction="{i}" x="{left}" y="440" font-size="12" fill="{ink}">{counts}</text>')
    svg.extend(['</g>', '</svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(plate(), end='')
