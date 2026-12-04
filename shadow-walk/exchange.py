#!/usr/bin/env python3
"""Draw the three kinds of edge exchange at the first turn mismatch."""
from argparse import ArgumentParser
from collections import Counter, defaultdict

from same_dots import edges, first, survey
from walk import walks

LABELS = {2: 'Square', 3: 'Double-wide rectangle', 4: 'Corner-touching squares'}
COLORS = ('#a13925', '#226775')
SHARED = '#a2988c'
DARK = '#292621'


def footprint(path):
    return path[-1], frozenset(path)


def catalog():
    length = first()[0]
    count, pairs = survey(length)
    groups = defaultdict(list)
    for a, b in pairs:
        changed = set(edges(a[1])) - set(edges(b[1]))
        groups[len(changed)].append((a, b))
    sizes = Counter(footprint(path) for path, _ in walks(length))
    return length, count, dict(sorted(groups.items())), sizes


def plate(result):
    length, count, groups, sizes = result
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="660" height="590" '
             'viewBox="0 0 660 590" role="img" aria-labelledby="title desc">',
             '<title id="title">Beyond the Square</title>',
             '<desc id="desc">Three pairs of nine-step walks. Each pair visits the same dots '
             'in different orders, keeping its endpoints but changing its turn count. '
             'Their changed edges form a square, a rectangle, or two squares meeting at a corner.</desc>',
             '<rect width="660" height="590" fill="#f7f0e2"/>']

    def text(x, y, value, size=15, color=DARK, anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                     f'text-anchor="{anchor}" font-family="monospace">{value}</text>')

    def segment(edge, pos, color):
        (x, y), (u, v) = map(pos, edge)
        lines.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" '
                     f'stroke="{color}" stroke-width="6" stroke-linecap="round"/>')

    text(32, 46, 'BEYOND THE SQUARE', 30)
    text(32, 72, f'Same dots and endpoints, different turns: {length} steps.')
    for x, label, color in zip((112, 320, 528), ('ROUTE A', 'ROUTE B', 'CHANGED EDGES'),
                               (*COLORS, DARK)):
        text(x, 109, label, 15, color, 'middle')
    for row, (size, pairs) in enumerate(groups.items()):
        y = 138 + 135 * row
        pair = min(pairs)
        edge_sets = [set(edges(path)) for _, path in pair]
        left, top = map(min, zip(*pair[0][1]))
        text(32, y, f'{LABELS[size]}   ·   {len(pairs)} pairs   ·   {pair[0][0]} vs {pair[1][0]} turns')
        for col in range(3):
            def pos(point):
                x, yy = point
                return 55 + 208 * col + 38 * (x - left), y + 24 + 36 * (yy - top)

            lines.append(f'<g id="exchange-{size}-{col}">')
            if col < 2:
                for edge in sorted(edge_sets[col]):
                    segment(edge, pos, SHARED if edge in edge_sets[1-col] else COLORS[col])
                path = pair[col][1]
                for i, point in enumerate(path):
                    x, yy = pos(point)
                    end = i in (0, length)
                    lines.append(f'<circle cx="{x}" cy="{yy}" r="{9 if end else 3}" fill="{DARK}"/>')
                    if end:
                        text(x, yy + 4, 'S' if i == 0 else 'F', 11, '#fff', 'middle')
            else:
                for i in range(2):
                    for edge in sorted(edge_sets[i] - edge_sets[1-i]):
                        segment(edge, pos, COLORS[i])
            lines.append('</g>')
    text(32, 548, f'{sum(map(len, groups.values()))} unordered pairs among {count:,} oriented walks.')
    route_counts = {sizes[footprint(a[1])] for pairs in groups.values() for a, _ in pairs}
    if route_counts == {2}:
        text(32, 573, 'Each pair is alone: no third route through its dots.')
    return '\n'.join([*lines, '</svg>']) + '\n'


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--svg', action='store_true', help='draw the catalog as SVG')
    args = parser.parse_args()
    result = catalog()
    if args.svg:
        print(plate(result), end='')
    else:
        length, count, groups, sizes = result
        print(f'{length} steps, {count:,} walks:')
        for size, pairs in groups.items():
            route_counts = sorted({sizes[footprint(a[1])] for a, _ in pairs})
            print(f'{LABELS[size]}: {len(pairs)} pairs, {size} changed edges per route, '
                  f'route counts per footprint and endpoints: {route_counts}')


if __name__ == '__main__':
    main()
