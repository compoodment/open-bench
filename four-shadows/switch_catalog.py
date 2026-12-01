#!/usr/bin/env python3
"""Census of small four-shadow switches and their single-cell pockets."""
from collections import Counter, defaultdict
from itertools import combinations, product

from pinhole import GRID, RIM, sealed

MAX_SHARED = 8


def switches():
    """List unordered pairs; translations and rotations are not identified."""
    for size in range(1, 5):
        groups = defaultdict(list)
        for cells in combinations(sorted(GRID), size):
            lines = zip(*((x, y, x-y, x+y) for x, y in cells))
            key = tuple(tuple(sorted(line)) for line in lines)
            groups[key].append(frozenset(cells))
        for group in groups.values():
            for a, b in combinations(group, 2):
                if a.isdisjoint(b):
                    yield a, b


def connected(cells):
    seen = {min(cells)}
    todo = list(seen)
    while todo:
        x, y = todo.pop()
        for p in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
            if p in cells and p not in seen:
                seen.add(p)
                todo.append(p)
    return seen == cells


def pockets(a, b, limit=MAX_SHARED):
    """Return shared sets giving one sealed cell on just one side.

    For each possible pocket, its eight neighbors are forced solid. Fill
    those first and enumerate only the optional remainder of the shared set.
    """
    result = set()
    for solid, other in ((a, b), (b, a)):
        for x, y in GRID - RIM - solid:
            p = x, y
            ring = {(x+dx, y+dy) for dx, dy in product((-1, 0, 1), repeat=2) if dx or dy}
            if ring & other:
                continue
            forced = ring - solid
            pool = sorted(GRID - a - b - forced - {p})
            for extra_count in range(limit - len(forced) + 1):
                for extra in combinations(pool, extra_count):
                    shared = frozenset(forced.union(extra))
                    s, t = solid | shared, other | shared
                    if connected(s) and connected(t) and sealed(s) == {p} and not sealed(t):
                        result.add(shared)
    return result


def normalized(a, b):
    """Put the joint bounding box at the origin and ignore swapping colors."""
    x0 = min(x for x, _ in a | b)
    y0 = min(y for _, y in a | b)
    return tuple(sorted(tuple(sorted((x-x0, y-y0) for x, y in shape)) for shape in (a, b)))


def census():
    groups = defaultdict(Counter)
    for a, b in switches():
        hist = groups[normalized(a, b)]
        hist['placements'] += 1
        hist.update(map(len, pockets(a, b)))
    return sorted(groups.items(), key=lambda item: (extent(item[0]), item[0]))


def extent(pair):
    return tuple(1 + max(p[i] for shape in pair for p in shape) for i in range(2))


def plate():
    teal, peach, gold, ink, muted = '#65dfc5', '#ff9c88', '#ffd46d', '#fbf3dd', '#a8abbd'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="980" height="448" viewBox="0 0 980 448" role="img" aria-labelledby="title desc">',
           '<title id="title">Four Ways to Switch</title>',
           '<desc id="desc">All four-pixel exchanges that preserve four line-count views on a six-by-six board. Only the tightest pattern can give one of the connected shapes a sealed single-cell pocket with up to eight shared pixels.</desc>',
           '<rect width="980" height="448" rx="18" fill="#171923"/>', '<g font-family="monospace">']

    def text(x, y, value, size=14, color=ink):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{value}</text>')

    text(32, 54, 'FOUR WAYS TO SWITCH', 32)
    text(34, 81, 'Swap teal for coral. All four line-count views stay the same.')
    for index, (pair, hist) in enumerate(census()):
        w, h = extent(pair)
        left = 32 + index*232
        svg.append(f'<g id="switch-{index+1}" data-extent="{w}x{h}">')
        svg.append(f'<rect x="{left}" y="110" width="220" height="270" rx="10" fill="#202331"/>')
        text(left+16, 140, f'{index+1:02} / {w} × {h}', 16)
        a, b = map(set, pair)
        for x, y in product(range(6), repeat=2):
            fill = teal if (x, y) in a else peach if (x, y) in b else '#35394a' if x < w and y < h else '#282b3a'
            svg.append(f'<rect data-cell="{x},{y}" x="{left+16+26*x}" y="{156+26*y}" width="24" height="24" rx="3" fill="{fill}"/>')
        n = hist['placements']
        text(left+16, 336, f'{n} board placement' + ('s' if n != 1 else ''), color=muted)
        count = sum(hist[k] for k in range(MAX_SHARED + 1))
        text(left+16, 360, f'{count} pocket builds', color=gold if count else muted)
        svg.append('</g>')
    text(34, 408, 'Pocket builds keep both shapes connected and seal one cell on just one side.', 13)
    text(34, 429, 'Search: 6 × 6 board, up to 4 swapped pixels per side, up to 8 shared.', 13, muted)
    svg.extend(['</g>', '</svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(plate(), end='')
