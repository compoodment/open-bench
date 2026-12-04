#!/usr/bin/env python3
"""Find the first two-square change that can be split into valid square flips."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations

from same_dots import edges
from walk import walks


def boundary(x, y):
    p = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
    return frozenset(edges(p + p[:1]))


def square_flips(routes):
    """Map pairs of route indices to the square flipped between them."""
    points = set(routes[0][1])
    squares = {boundary(x, y): (x, y) for x, y in points
               if {(x + 1, y), (x, y + 1), (x + 1, y + 1)} <= points}
    segments = [frozenset(edges(path)) for _, path in routes]
    return {(i, j): squares[diff] for i, j in combinations(range(len(routes)), 2)
            if (diff := segments[i] ^ segments[j]) in squares}


def survey(length):
    groups = defaultdict(list)
    for path, bends in walks(length):
        groups[path[-1], frozenset(path)].append((bends, path))
    hits = []
    for group in groups.values():
        if len(group) < 3:
            continue
        routes = tuple(sorted(group))
        flips = square_flips(routes)
        for i, j in combinations(range(len(routes)), 2):
            if routes[i][0] == routes[j][0] or (i, j) in flips:
                continue
            for k in range(len(routes)):
                if tuple(sorted((i, k))) in flips and tuple(sorted((j, k))) in flips:
                    hits.append((routes, i, k, j))
    return sum(map(len, groups.values())), hits


def first(limit=11):
    for length in range(limit + 1):
        count, hits = survey(length)
        if hits:
            return length, count, hits
    raise ValueError(f'No two-flip bridge through {limit} steps')


def example(hits):
    routes, i, k, j = min(hits, key=lambda hit: (hit[1:] != (0, 1, 2), hit))
    return routes, (i, k, j)


def plate(result):
    length, _, hits = result
    routes, chain = example(hits)
    flips = square_flips(routes)
    dark = '#292621'
    colors = ('#a13925', '#226775', '#785283')
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="440" height="380" '
             'viewBox="0 0 440 380" role="img" aria-labelledby="title desc">',
             '<title id="title">The Missing Middle</title>',
             '<desc id="desc">Four walks through one rectangle of twelve dots, each with '
             'the same start and finish. The walks with four, five and six turns form a chain: '
             'one different square flips at each step. The seven-turn walk connects only to '
             'the four-turn walk.</desc>',
             '<rect width="440" height="380" fill="#f7f0e2"/>']

    def text(x, y, value, size=15, color=dark, anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                     f'text-anchor="{anchor}" font-family="monospace">{value}</text>')

    text(18, 35, 'THE MISSING MIDDLE', 27)
    text(18, 58, f'Same 12 dots and endpoints · {length} steps')
    spare, = set(range(len(routes))) - set(chain)
    # Read clockwise from 7 to 4 to 5 to 6.
    order = (spare, chain[0], chain[2], chain[1])
    for panel, index in enumerate(order):
        turns, path = routes[index]
        x0, y0 = (55 + panel % 2 * 234, 104 + panel // 2 * 142)
        left, top = map(min, zip(*path))

        def pos(p):
            return x0 + (p[0] - left) * 32, y0 + (p[1] - top) * 31

        lines.append(f'<g id="turns-{turns}">')
        for pair, (x, y) in flips.items():
            if index not in pair:
                continue
            color = colors[sorted(flips).index(pair)]
            px, py = pos((x, y))
            lines.append(f'<rect x="{px}" y="{py}" width="32" height="31" '
                         f'fill="{color}" opacity=".24"/>')
        for edge in edges(path):
            (x, y), (u, v) = map(pos, edge)
            lines.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" '
                         f'stroke="{dark}" stroke-width="4" stroke-linecap="round"/>')
        for i, p in enumerate(path):
            x, y = pos(p)
            end = i in (0, length)
            lines.append(f'<circle cx="{x}" cy="{y}" r="{8 if end else 2.5}" fill="{dark}"/>')
            if end:
                text(x, y + 3.5, 'S' if i == 0 else 'F', 10, 'white', 'middle')
        text(x0 + 48, y0 + 89, f'{turns} turns', 16, dark, 'middle')
        lines.append('</g>')
    text(220, 141, '↔', 32, colors[1], 'middle')
    text(337, 229, '↕', 27, colors[0], 'middle')
    text(220, 284, '↔', 32, colors[2], 'middle')
    text(18, 363, 'Each arrow flips one matching square.')
    return '\n'.join([*lines, '</svg>']) + '\n'


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--svg', action='store_true')
    args = parser.parse_args()
    result = first()
    if args.svg:
        print(plate(result), end='')
        return
    length, count, hits = result
    kinds = Counter(len(set(edges(routes[i][1])) ^ set(edges(routes[j][1])))
                    for routes, i, _, j in hits)
    routes, _ = example(hits)
    print(f'{length} steps: {len(hits)} two-flip bridges among {count:,} oriented walks')
    print('Changed edges between outer routes:', dict(sorted(kinds.items())))
    for i, j in sorted(square_flips(routes)):
        print(f'{routes[i][0]} ↔ {routes[j][0]} turns')


if __name__ == '__main__':
    main()
