#!/usr/bin/env python3
"""Find different footprints and turn counts behind identical row/column totals."""
from argparse import ArgumentParser
from collections import Counter, defaultdict

STEPS = ((1, 0), (0, 1), (-1, 0), (0, -1))


def walks(length):
    """All oriented self-avoiding walks of exactly length steps from (0, 0)."""
    def grow(path, used, direction, bends):
        if len(path) == length + 1:
            yield path, bends
            return
        x, y = path[-1]
        for step in STEPS:
            dx, dy = step
            point = (x + dx, y + dy)
            if point not in used:
                yield from grow(path + (point,), used | {point}, step,
                                bends + (direction is not None and step != direction))

    yield from grow(((0, 0),), {(0, 0)}, None, 0)


def signature(path):
    # Coordinates are anchored at the start; keep the end and all line positions.
    return (path[-1], *(tuple(sorted(Counter(axis).items())) for axis in zip(*path)))


def footprint(path):
    """Canonical footprint, ignoring translation, rotations, and reflections."""
    variants = []
    for swap in (False, True):
        for a in (-1, 1):
            for b in (-1, 1):
                points = [(a * (y if swap else x), b * (x if swap else y)) for x, y in path]
                left = min(x for x, _ in points)
                top = min(y for _, y in points)
                variants.append(tuple(sorted((x - left, y - top) for x, y in points)))
    return min(variants)


def survey(length):
    groups = defaultdict(list)
    for path, bends in walks(length):
        groups[signature(path)].append((path, bends))
    hits = []
    for key, group in groups.items():
        if len({bends for _, bends in group}) < 2:
            continue
        shapes = [(path, bends, footprint(path)) for path, bends in group]
        for i, (path, bends, shape) in enumerate(shapes):
            for other, other_bends, other_shape in shapes[:i]:
                if bends != other_bends and shape != other_shape:
                    hits.append((key, tuple(sorted(((path, bends), (other, other_bends)),
                                                   key=lambda pair: pair[1]))))
    return sum(map(len, groups.values())), len({key for key, _ in hits}), hits


def smallest(limit=10):
    for length in range(limit + 1):
        count, signatures, hits = survey(length)
        if hits:
            # Biggest turn contrast first, then prefer a compact bounding box.
            key, pair = min(hits, key=lambda hit: (hit[1][0][1] - hit[1][1][1],
                                                   len(hit[0][1]) * len(hit[0][2]), hit))
            return length, count, signatures, len(hits), key, pair
    raise ValueError(f'No pair through {limit} steps')


def plate(result):
    length, _, _, _, (end, columns, rows), routes = result
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="380" '
             'viewBox="0 0 640 380" role="img" aria-labelledby="title desc">',
             '<title id="title">The Shadow Walk</title>',
             f'<desc id="desc">Two {length}-step walks with the same start, finish, and '
             f'number of visits in each row and column. The left has {routes[0][1]} turns; '
             f'the right has {routes[1][1]}. Their footprints are different.</desc>',
             '<rect width="640" height="380" fill="#f7f0e2"/>']

    def label(x, y, text, size=16, anchor='middle', fill='#282523'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
                     f'text-anchor="{anchor}" font-family="monospace">{text}</text>')

    label(32, 46, 'THE SHADOW WALK', 31, 'start')
    label(33, 75, 'Same start, same finish, same row and column totals.', 16, 'start')
    for (path, bends), left, color in zip(routes, (60, 364), ('#a13925', '#226775')):
        xmap = {x: left + 52 * i for i, (x, _) in enumerate(columns)}
        ymap = {y: 158 + 52 * i for i, (y, _) in enumerate(rows)}
        label(left, 115, f'{length} steps / {bends} turns', 19, 'start', color)
        for x in xmap.values():
            for y in ymap.values():
                lines.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#9d9085"/>')
        points = ' '.join(f'{xmap[x]},{ymap[y]}' for x, y in path)
        lines.append(f'<polyline points="{points}" fill="none" stroke="{color}" '
                     'stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/>')
        for (x, y), marker in ((path[0], 'S'), (end, 'F')):
            px, py = xmap[x], ymap[y]
            lines.append(f'<circle cx="{px}" cy="{py}" r="13" fill="{color}"/>')
            label(px, py + 5, marker, 14, fill='#fff')
        for x, count in columns:
            label(xmap[x], 354, str(count))
        for y, count in rows:
            label(left + 208, ymap[y] + 5, str(count))
    return '\n'.join([*lines, '</svg>']) + '\n'


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--svg', action='store_true', help='draw the example as SVG')
    args = parser.parse_args()
    result = smallest()
    if args.svg:
        print(plate(result), end='')
        return
    length, count, signatures, pairs, (end, columns, rows), routes = result
    print(f'{length} steps: {count} oriented walks, {signatures} signatures with '
          f'qualifying pairs, {pairs} qualifying pairs')
    print(f'End: {end}; columns: {columns}; rows: {rows}')
    for path, bends in routes:
        print(f'{bends} turns: {path}')


if __name__ == '__main__':
    main()
