#!/usr/bin/env python3
"""Find the smallest hidden single-cell pocket on the Four Shadows board."""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import prod

from pinhole import GRID, RIM, sealed
from shadows import AXIS
from switch_catalog import connected


def rims(limit):
    """Grow every edge-connected shape around each forced eight-pixel rim."""
    for x, y in sorted(GRID - RIM):
        p = x, y
        level = {frozenset((x + dx, y + dy) for dx, dy in product((-1, 0, 1), repeat=2) if dx or dy)}
        allowed = GRID - {p}
        for size in range(8, limit + 1):
            yield from (solid for solid in level if sealed(solid) == {p})
            if size < limit:
                level = {solid | {q} for solid in level for a, b in solid
                         for q in ((a-1, b), (a+1, b), (a, b-1), (a, b+1)) if q in allowed - solid}


def partners(limit=12, transpose=False):
    """Count pocket shapes and return the directed (pocket, no pocket) pairs."""
    axis = tuple(AXIS)
    width = len(axis)
    low, high = axis[0], axis[-1]
    # Each bin is one base-16 digit. A line holds at most six pixels, so
    # adding the per-pixel codes never carries into another line's bin.
    weights = {(x, y): (1 << (4 * (x-low)))
               + (1 << (4 * (width + x-y + high-low)))
               + (1 << (4 * (3*width-1 + x+y - 2*low))) for x, y in GRID}
    options = {(y, n): [(sum(weights[x, y] for x in xs), frozenset((x, y) for x in xs))
                        for xs in combinations(axis, n)] for y in axis for n in range(width + 1)}
    targets = defaultdict(list)
    counts = Counter()
    for solid in rims(limit):
        counts[len(solid)] += 1
        if transpose:
            solid = frozenset((y, x) for x, y in solid)
        rows = tuple(sum(y == q for x, y in solid) for q in axis)
        targets[rows].append((sum(weights[p] for p in solid), solid))

    def fill(rows):
        for picks in product(*rows):
            yield sum(code for code, _ in picks), frozenset().union(*(s for _, s in picks))

    pairs = set()
    for row_counts, shapes in targets.items():
        halves = [[], []]
        for opts in sorted((options[y, n] for y, n in zip(axis, row_counts)), key=len, reverse=True):
            min(halves, key=lambda group: prod(map(len, group))).append(opts)
        small, big = sorted(halves, key=lambda group: prod(map(len, group)))
        lookup = defaultdict(list)
        for code, cells in fill(big):
            lookup[code].append(cells)
        first = list(fill(small))
        for code, solid in shapes:
            for partial, start in first:
                for end in lookup.get(code - partial, ()):
                    other = start | end
                    if other != solid and connected(other) and not sealed(other):
                        pairs.add((solid, other))
    if transpose:
        pairs = {(frozenset((y, x) for x, y in a), frozenset((y, x) for x, y in b)) for a, b in pairs}
    return counts, pairs


def example(pairs):
    return min(pairs, key=lambda pair: (len(pair[0]), -len(pair[0] - pair[1]), tuple(map(sorted, pair))))


def plate(counts, pairs):
    ink, gray, teal, coral, gold = '#fbf3dd', '#a8abbd', '#65dfc5', '#ff9c88', '#ffd46d'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="414" viewBox="0 0 800 414" role="img" aria-labelledby="title desc">',
           '<title id="title">The Pocket Floor</title>',
           '<desc id="desc">An exhaustive search for the smallest pair of edge-connected shapes on a six-by-six grid that cast identical row, column and diagonal counts but disagree about whether one empty cell is sealed.</desc>',
           '<rect width="800" height="414" rx="18" fill="#171923"/>', '<g font-family="monospace">']

    def text(x, y, value, size=14, color=ink):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{value}</text>')

    text(32, 54, 'THE POCKET FLOOR', 32)
    text(34, 81, 'How few pixels can hide one sealed cell from four line-count views?')
    a, b = example(pairs)
    for index, (shape, label, color) in enumerate(((a, 'Sealed cell', coral), (b, 'No sealed air', teal))):
        left = 34 + 240*index
        text(left, 127, label, 17, color)
        svg.append(f'<g id="shape-{index}">')
        holes = sealed(shape)
        for x, y in product(AXIS, repeat=2):
            p = x, y
            fill = gray if p in a & b else color if p in shape else gold if p in holes else '#303443'
            dx, dy = left + 31*(x-AXIS.start), 145 + 31*(y-AXIS.start)
            svg.append(f'<rect data-cell="{x},{y}" x="{dx}" y="{dy}" width="28" height="28" rx="3" fill="{fill}"/>')
        svg.append('</g>')
    text(501, 127, 'PIXELS     SHAPES    PAIRS', 15)
    text(501, 318, 'Shapes have one sealed cell.', 13, gray)
    histogram = Counter(len(a) for a, _ in pairs)
    for i, size in enumerate(sorted(counts)):
        text(501, 163+34*i, f'{size:>6} {counts[size]:>10,} {histogram[size]:>9,}'.replace(' ', '&#160;'),
             15, gold if histogram[size] else gray)
    text(34, 359, f'First match: {len(a)} pixels. Gray stays put; {len(a-b)} coral pixels trade places with {len(b-a)} teal.', 14)
    text(34, 384, 'Counts include translations and turns. Solid joins across edges; air also uses corners.', 13, gray)
    svg.extend(['</g>', '</svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(plate(*partners()), end='')
