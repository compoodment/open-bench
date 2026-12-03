#!/usr/bin/env python3
"""Draw every shortest route between Five-Bit Mirror and its complement."""

from itertools import permutations

from keyhole import mirror_pairs, mirror_ring, rings, text
from swap_distance import PAIRS, signature


def routes(wheels, start, target):
    """Shortest routes only: each move must fix two different joins."""
    def walk(key, path):
        if key == target:
            yield path
        for pair in PAIRS:
            next_key = key ^ pair
            if pair & (key ^ target) == pair and next_key in wheels:
                yield from walk(next_key, path + (next_key,))
    return tuple(walk(start, (start,)))


def study():
    wheel = mirror_ring()
    flipped = wheel.translate(str.maketrans('01', '10'))
    seam = (flipped + flipped).index('00000')
    flipped = flipped[seam:] + flipped[:seam]
    wheels = {signature(ring): ring for ring in rings(5)}
    return wheels, routes(wheels, signature(wheel), signature(flipped))


def rows(paths):
    left = sorted({path[1] for path in paths})
    right = sorted({path[2] for path in paths})
    middle = {(path[1], path[2]) for path in paths}
    edges = list(middle)

    def crossings(order):
        return sum((left.index(a) - left.index(c)) * (order.index(b) - order.index(d)) < 0
                   for i, (a, b) in enumerate(edges) for c, d in edges[:i])

    return ([paths[0][0]], left, min(permutations(right), key=crossings), [paths[0][-1]])


def sheet():
    wheels, paths = study()
    columns = rows(paths)
    width, height, card = 1100, 528, 208
    positions = {key: (26 + 280*column, 274 if len(keys) == 1 else 170 + 104*row)
                 for column, keys in enumerate(columns) for row, key in enumerate(keys)}
    edges = sorted({(a, b) for path in paths for a, b in zip(path, path[1:])})
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
           '<title id="title">The Mirror Gap</title>',
           '<desc id="desc">Six shortest paths lead from Five-Bit Mirror to its bitwise complement. '
           'Both ends have eight exact opposite word pairs. Every intermediate wheel has none.</desc>',
           f'<rect width="{width}" height="{height}" fill="#151f29"/>',
           '<g fill="#f5ebd6" font-family="sans-serif">',
           text(26, 47, 'THE MIRROR GAP', 35, 800, ' letter-spacing="2"'),
           text(26, 80, f'{len(paths)} shortest routes to the wheel with 0 and 1 exchanged. '
                        'Every route loses all its exact opposites on both middle wheels.', 17)]
    for i, heading in enumerate(('START', 'AFTER ONE MOVE', 'AFTER TWO MOVES', 'BITS FLIPPED')):
        svg.append(text(26+280*i, 116, heading, 14, 700, ' letter-spacing="1"'))
    for a, b in edges:
        x, y = positions[a]
        u, v = positions[b]
        svg.append(f'<path class="move" data-from="{a}" data-to="{b}" '
                   f'd="M{x+card} {y} C{x+card+35} {y} {u-35} {v} {u} {v}" '
                   'fill="none" stroke="#7dabb4" stroke-width="2"/>')
    for key, (x, y) in positions.items():
        ring = wheels[key]
        hits = mirror_pairs(ring)
        svg.extend([f'<g class="wheel" data-key="{key}">',
                    f'<rect x="{x}" y="{y-38}" width="{card}" height="76" rx="8" '
                    'fill="#243441" stroke="#7dabb4"/>',
                    text(x+12, y-15, f'{len(hits)} exact opposite pairs', 14, 700)])
        for i in range(16):
            fill = '#ffcb75' if i in hits else '#526877'
            svg.append(f'<rect class="stop" x="{x+12+11.5*i:g}" y="{y-5}" '
                       f'width="9" height="8" rx="2" fill="{fill}"/>')
        svg.extend([text(x+12, y+23, ring, 9.5, 400, ' font-family="monospace"'), '</g>'])
    svg.extend(['<path d="M26 443 H1074" stroke="#526877"/>',
                text(26, 474, 'Each line swaps two joins. A crossing without a card is not a stop.', 16),
                text(26, 502, 'Each tile marks one half-turn comparison, starting at 00000. '
                              'Gold means all five digits change.', 16), '</g>', '</svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(sheet(), end='')
