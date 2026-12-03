#!/usr/bin/env python3
"""Find a shortest detour with the highest possible floor on exact opposites."""

from keyhole import mirror_pairs, text
from mirror_gap import study as gap
from swap_distance import PAIRS


def flood(start, hits, floor):
    """Breadth-first search through wheels with at least floor exact opposites."""
    parent, queue = {start: None}, [start]
    for key in queue:
        for pair in PAIRS:
            neighbor = key ^ pair
            if neighbor in hits and len(hits[neighbor]) >= floor and neighbor not in parent:
                parent[neighbor] = key
                queue.append(neighbor)
    return parent


def study():
    wheels, paths = gap()
    start, target = paths[0][0], paths[0][-1]
    hits = {key: mirror_pairs(ring) for key, ring in wheels.items()}
    blocked = {}
    for floor in range(min(len(hits[start]), len(hits[target])), -1, -1):
        parent = flood(start, hits, floor)
        if target in parent:
            path, key = [], target
            while key is not None:
                path.append(key)
                key = parent[key]
            return wheels, hits, path[::-1], floor, sorted(blocked)
        blocked = parent
    raise ValueError('The endpoints are disconnected even without a floor')


def sheet():
    wheels, hits, path, floor, blocked = study()
    ink, gold, dim = '#f3edda', '#ffd279', '#455b68'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="515" '
           'viewBox="0 0 1000 515" role="img" aria-labelledby="title desc">',
           '<title id="title">The Mirror Detour</title>',
           f'<desc id="desc">A {len(path)-1}-move route from Five-Bit Mirror to its bitwise '
           f'complement keeps at least {floor} exact opposite word pairs at every stop. '
           'Requiring four instead traps the starting wheel in a triangle.</desc>',
           '<rect width="1000" height="515" fill="#15242d"/>',
           f'<g fill="{ink}" font-family="sans-serif">',
           text(30, 55, 'THE MIRROR DETOUR', 38, 800, ' letter-spacing="2"'),
           text(30, 88, 'Two extra moves are enough to keep some exact opposites all the way across.', 18),
           '<rect x="30" y="114" width="558" height="316" rx="12" fill="#223641"/>',
           '<rect x="606" y="114" width="364" height="316" rx="12" fill="#223641"/>',
           text(50, 148, f'KEEP AT LEAST {floor}  /  SHORTEST DETOUR', 16, 800),
           text(51, 178, 'MOVE', 12, 700), text(110, 178, 'OPPOSITE STOPS', 12, 700),
           text(346, 178, 'PAIRS', 12, 700), text(419, 178, 'JOINS JUST SWAPPED', 12, 700),
           text(627, 148, f'KEEP AT LEAST {floor+1}  /  NO WAY OUT', 16, 800)]
    for step, key in enumerate(path):
        y = 206 + 37*step
        svg.extend([f'<g class="stage" data-key="{key}"><title>{wheels[key]}</title>',
                    text(53, y+5, str(step), 17, 700)])
        for i in range(16):
            fill = gold if i in hits[key] else dim
            svg.append(f'<rect class="stop" x="{110+14*i}" y="{y-6}" '
                       f'width="11" height="12" rx="2" fill="{fill}"/>')
        svg.append(text(351, y+5, str(len(hits[key])), 17, 800))
        suffixes = [f'{s:04b}' for s in range(16) if step and (key ^ path[step-1]) & (1 << s)]
        svg.extend([text(419, y+5, ' · '.join(suffixes) or 'START', 15, 400,
                         ' font-family="monospace"'), '</g>'])
    nodes = dict(zip(blocked, ((691, 219), (887, 219), (789, 324))))
    for i, a in enumerate(blocked):
        for b in blocked[i+1:]:
            if (a ^ b).bit_count() == 2:
                x, y = nodes[a]
                u, v = nodes[b]
                svg.append(f'<path class="edge" data-a="{a}" data-b="{b}" '
                           f'd="M{x} {y} L{u} {v}" stroke="#82b3b1" stroke-width="2"/>')
    for key, (x, y) in nodes.items():
        color = gold if key == path[0] else '#82b3b1'
        svg.extend([f'<g class="blocked" data-key="{key}"><title>{wheels[key]}</title>',
                    f'<circle cx="{x}" cy="{y}" r="22" fill="{color}"/>',
                    text(x, y+6, str(len(hits[key])), 20, 800,
                         ' text-anchor="middle" fill="#15242d"'), '</g>'])
    x, y = nodes[path[0]]
    svg.extend([text(x, y-32, 'START', 12, 800, ' text-anchor="middle"'),
                text(627, 382, f'Only {len(blocked)} wheels reachable at this floor.', 16),
                text(627, 406, 'The bit-flipped wheel is not one of them.', 16),
                text(30, 466, 'Gold tiles mark stops where all five digits change across a half-turn.', 16),
                text(30, 491, 'Each move swaps two joins and leaves a single wheel showing all 32 words.', 16),
                '</g>', '</svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(sheet(), end='')
