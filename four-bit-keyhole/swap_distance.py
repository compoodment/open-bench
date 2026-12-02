#!/usr/bin/env python3
"""Count wheels by two-swap distance, and draw a shortest walk."""

from collections import Counter
from itertools import combinations

from keyhole import mirror_pairs, mirror_ring, rings, text, windows
from splice import alternate, tails

PAIRS = tuple((1 << a) | (1 << b) for a, b in combinations(range(16), 2))


def signature(ring):
    """Bit s is the digit appended after the word 0ssss (suffix s)."""
    words = windows(ring, 5)
    return sum(1 << int(a[1:], 2) for a, b in zip(words, words[1:] + words[:1])
               if a[0] == '0' and b[-1] == '1')


def distances(start, wheels):
    depth, queue = {start: 0}, [start]
    for key in queue:
        for move in PAIRS:
            neighbor = key ^ move
            if neighbor in wheels and neighbor not in depth:
                depth[neighbor] = depth[key] + 1
                queue.append(neighbor)
    return depth


def shortest_walk(start, target, wheels):
    """Among joins still needing a swap, take any alternating pair."""
    walk = [start]
    while start != target:
        cuts = tails(windows(wheels[start], 5))
        remaining = [i for i in range(16) if (start ^ target) & (1 << i)]
        for a, b in combinations(remaining, 2):
            if alternate(cuts[f'{a:04b}'], cuts[f'{b:04b}']):
                start ^= (1 << a) | (1 << b)
                walk.append(start)
                break
        else:
            raise ValueError('No alternating pair for these endpoints')
    return walk


def study():
    wheels = {signature(ring): ring for ring in rings(5)}
    start = signature(mirror_ring())
    depth = distances(start, wheels)
    farthest = max(depth, key=lambda k: (depth[k], len(mirror_pairs(wheels[k])), -k))
    return wheels, Counter(depth.values()), shortest_walk(start, farthest, wheels)


def tiles(key, target, x, y, changed):
    parts = []
    for s in range(16):
        bit = 1 << s
        pending = bool((key ^ target) & bit)
        fill = '#f6d17b' if pending else '#a8dbc8'
        stroke = ' stroke="#172a32" stroke-width="2"' if changed & bit else ''
        parts.append(f'<g class="join" data-suffix="{s:04b}">'
                     f'<title>Suffix {s:04b}: {"needs swapping" if pending else "matches target"}'
                     f'{"; just swapped" if changed & bit else ""}</title>'
                     f'<rect x="{x+25*s}" y="{y}" width="21" height="24" rx="4" fill="{fill}"{stroke}/>'
                     + text(x+25*s+10.5, y+17, str(int(bool(key & bit))), 13, 700,
                            ' text-anchor="middle" font-family="monospace"') + '</g>')
    return parts


def sheet():
    wheels, counts, walk = study()
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="529" '
           'viewBox="0 0 960 529" role="img" aria-labelledby="title desc">',
           '<title id="title">How Far Around the Wheel?</title>',
           '<desc id="desc">Distances from Five-Bit Mirror to every five-bit wheel, and a '
           'six-move route to one of the farthest. Each move swaps two joins.</desc>',
           '<rect width="960" height="529" fill="#f2f5ef"/>',
           '<g fill="#172a32" font-family="sans-serif">',
           text(24, 47, 'HOW FAR AROUND THE WHEEL?', 31, 800, ' letter-spacing="1"'),
           text(24, 78, 'Change two joins at a time. Every stop must still be a single loop of all 32 words.', 17),
           text(24, 127, 'FROM FIVE-BIT MIRROR', 17, 800),
           text(24, 151, f'{len(wheels):,} wheels, counted up to rotation', 15),
           text(426, 127, 'A WALK TO ONE OF THE FARTHEST', 17, 800),
           text(426, 151, 'Gold = still different from target. Outline = just swapped.', 15),
           text(24, 185, 'Moves', 13, 700), text(426, 185, 'Move', 13, 700),
           text(491, 185, 'Join settings, ordered by four-bit suffix   0000 → 1111', 13, 700)]
    target = walk[-1]
    for k, key in enumerate(walk):
        y = 201 + 35*k
        width = 270 * counts[k] / max(counts.values())
        color = '#3e817e' if k < len(walk)-1 else '#ba7533'
        changed = key ^ walk[k-1] if k else 0
        svg.extend([text(32, y+18, str(k), 16, 700),
                    f'<rect class="bar" x="66" y="{y}" width="{max(2, width):.3f}" '
                    f'height="24" rx="1" fill="{color}"><title>{counts[k]} wheels</title></rect>',
                    text(75+max(2, width), y+18, str(counts[k]), 15, 700),
                    text(434, y+18, str(k), 16, 700),
                    f'<g class="settings" data-step="{k}">', *tiles(key, target, 491, y, changed), '</g>'])
    svg.extend([
        '<path d="M24 457 H936" stroke="#b9cbc5"/>',
        text(24, 483, 'A move fixes at most two differences. Pick two that alternate around the current rim,', 16),
        text(24, 507, 'and the second swap rejoins the first cut. No extra swaps are needed to reach any target.', 16),
        '</g>', '</svg>',
    ])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(sheet(), end='')
