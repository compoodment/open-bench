#!/usr/bin/env python3
"""Count how often largest-batch sorting loses time on six to eight tiles."""

from collections import Counter
from itertools import permutations
from xml.sax.saxutils import escape

from busy_tiles import POLICIES, finish, scores
from greedy import biggest_batches
from weather import BG, RULE, SOFT, SUN, TEAL, inversions, next_rows, text

SIZES = (6, 7, 8)
CASE = (6, 5, 4, 7, 2, 3, 1)
NAMES = ('Best possible tie-break', *(name for name, _ in POLICIES))


def study(size):
    home = tuple(range(1, size + 1))
    results = {home: (0,) * (len(NAMES) + 1)}
    counts = [Counter({0: 1}) for _ in NAMES]
    # Each allowed move removes inversions, so every child has been counted.
    for row in sorted(permutations(home), key=inversions)[1:]:
        children = list(next_rows(row))
        optimal = 1 + min(results[child][0] for child in children)
        scored = [(scores(row, child), child) for child in children]
        largest = max(len(pairs) for (_, pairs), _ in scored)
        batches = [(totals, pairs, child) for (totals, pairs), child in scored
                   if len(pairs) == largest]
        best = 1 + min(results[child][1] for _, _, child in batches)
        times = [optimal, best]
        for col, (_, criteria) in enumerate(POLICIES, 2):
            child = min(batches, key=lambda x: (tuple(-x[0][i] for i in criteria), x[1]))[2]
            times.append(1 + results[child][col])
        results[row] = tuple(times)
        for count, time in zip(counts, times[1:]):
            count[time - optimal] += 1
    return results, counts


def svg():
    results, counts = {}, {}
    for size in SIZES:
        table, counts[size] = study(size)
        if size == len(CASE):
            results = table
    best = results[CASE][0]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="604" viewBox="0 0 900 604" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">Swap Weather: The Wider Row</title>',
        '<desc id="desc">The widest and busiest rule still beats the other fixed tie-breaks as rows grow '
        'from six to eight tiles, but it no longer always comes within one round of optimal. '
        'The seven-tile example has two largest openings tied on busyness and width. '
        'Picking the leftmost sorts in eight rounds; the other opening sorts in six.</desc>',
        f'<rect width="900" height="604" fill="{BG}"/>',
        '<g font-family="system-ui, sans-serif">',
        text(40, 42, 'SWAP WEATHER / 05', 15, TEAL, weight=700),
        text(40, 87, 'The Wider Row', 38, weight=700),
        text(40, 122, 'Always take a largest batch of disjoint out-of-order neighbor swaps.', 17, SOFT),
        text(40, 150, 'How often does each tie-break finish in the fewest rounds?', 17, SOFT),
        f'<path d="M40 172H860 M40 220H860 M40 411H860" stroke="{RULE}"/>',
        f'<rect x="40" y="365" width="820" height="34" rx="8" fill="{TEAL}" opacity=".1"/>',
        text(52, 200, 'SHARE OF STARTS THAT FINISH OPTIMALLY', 13, SOFT, weight=700),
    ]
    centers = (500, 650, 800)
    for size, x in zip(SIZES, centers):
        out.append(text(x, 200, f'{size} tiles', 17, SOFT, 'middle', 700))
    for i, name in enumerate(NAMES):
        y = 247 + i * 36
        out.append(text(52, y, name + (' (with foresight)' if i == 0 else ''), 18,
                        SOFT if i == 0 else TEAL if i == 4 else '#242b35', weight=700 if i == 4 else 400))
        for size, x in zip(SIZES, centers):
            count = counts[size][i]
            total = sum(count.values())
            detail = ', '.join(f'{v:,} at +{k}' for k, v in sorted(count.items()))
            out.extend([
                f'<g data-size="{size}" data-policy="{i}"><title>{escape(detail)} rounds; {total:,} starts</title>',
                text(x, y, f'{count[0] / total:.2%}', 19, TEAL if i == 4 else SOFT, 'middle', 700),
                '</g>',
            ])
    out.extend([
        text(40, 444, 'Same scores, two rounds apart', 23, weight=700),
        text(40, 474, 'Start: ' + '  '.join(map(str, CASE)), 19, SOFT, weight=700),
    ])
    for col, child in enumerate(sorted(biggest_batches(CASE), key=lambda c: scores(CASE, c)[1])):
        (work, gap), pairs = scores(CASE, child)
        elapsed = 1 + finish(child, (0, 1))
        x = 40 + col * 400
        swaps = ' · '.join(f'{CASE[i]}↔{CASE[i+1]}' for i in pairs)
        name = 'LEFTMOST WINS THE TIE' if col == 0 else 'CHOOSE THE OTHER OPENING'
        out.extend([
            text(x, 517, name, 15, SUN if elapsed > best else TEAL, weight=700),
            text(x, 546, f'Swap {swaps}  →  {elapsed} rounds', 20, weight=700),
            text(x, 575, f'Busyness {work}  ·  Width {gap}', 17, SOFT),
        ])
    return '\n'.join([*out, '</g>', '</svg>', ''])


if __name__ == '__main__':
    print(svg(), end='')
