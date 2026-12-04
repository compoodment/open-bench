#!/usr/bin/env python3
"""Find two walks through the very same dots with different turn counts."""
from argparse import ArgumentParser
from collections import defaultdict
from itertools import combinations

from walk import walks


def survey(length):
    groups = defaultdict(list)
    for path, bends in walks(length):
        groups[path[-1], frozenset(path)].append((bends, path))
    pairs = [pair for group in groups.values()
             for pair in combinations(sorted(group), 2) if pair[0][0] != pair[1][0]]
    return sum(map(len, groups.values())), pairs


def first(limit=9):
    for length in range(limit + 1):
        count, pairs = survey(length)
        if pairs:
            return length, count, len(pairs), min(pairs)
    raise ValueError(f'No pair through {limit} steps')


def edges(path):
    return [tuple(sorted((a, b))) for a, b in zip(path, path[1:])]


def plate(result):
    length, _, _, pair = result
    shared = set(edges(pair[0][1])) & set(edges(pair[1][1]))
    dark, muted = '#292621', '#74695e'
    colors = ('#a13925', '#226775')
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="344" '
             'viewBox="0 0 640 344" role="img" aria-labelledby="title desc">',
             '<title id="title">Same Dots, Different Turns</title>',
             f'<desc id="desc">Two {length}-step walks start and finish together and visit '
             f'exactly the same dots. One turns {pair[0][0]} times and the other {pair[1][0]}. '
             'Gray segments appear in both walks.</desc>',
             '<rect width="640" height="344" fill="#f7f0e2"/>']

    def label(x, y, text, size, fill=dark, anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
                     f'text-anchor="{anchor}" font-family="monospace">{text}</text>')

    label(32, 48, 'SAME DOTS, DIFFERENT TURNS', 30)
    label(33, 75, 'Same start, same finish, every dot visited once.', 16)
    label(33, 307, 'Gray segments are shared. Colored segments differ.', 16)
    label(33, 329, f'{length} steps is the first length where this can happen.', 15, muted)
    for index, ((bends, path), color) in enumerate(zip(pair, colors)):
        label(68 + 310 * index, 117, f'{length} steps / {bends} turns', 19, color)
        left = min(x for x, _ in path)
        top = min(y for _, y in path)

        def pos(p):
            x, y = p
            return 68 + 310 * index + 58 * (x - left), 156 + 54 * (y - top)

        lines.append(f'<g id="route-{index + 1}">')
        for a, b in edges(path):
            x, y = pos(a)
            u, v = pos(b)
            ink = '#a2988c' if (a, b) in shared else color
            lines.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" '
                         f'stroke="{ink}" stroke-width="8" stroke-linecap="round"/>')
        for i, p in enumerate(path):
            x, y = pos(p)
            token = 'S' if i == 0 else 'F' if i == length else ''
            radius, ink = (12, dark) if token else (4, dark)
            lines.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{ink}"/>')
            if token:
                label(x, y + 5, token, 14, '#fff', 'middle')
        lines.append('</g>')
    return '\n'.join([*lines, '</svg>']) + '\n'


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--svg', action='store_true', help='draw the example as SVG')
    args = parser.parse_args()
    result = first()
    if args.svg:
        print(plate(result), end='')
    else:
        length, count, pairs, routes = result
        print(f'{length} steps: {count} oriented walks, {pairs} qualifying pairs')
        for turns, path in routes:
            print(f'{turns} turns: {path}')


if __name__ == '__main__':
    main()
