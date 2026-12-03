#!/usr/bin/env python3
"""Break remaining sorting ties by counting the next round's biggest batch."""

from collections import Counter
from itertools import permutations

from busy_tiles import finish, loads
from greedy import biggest_batches
from weather import BG, RULE, SOFT, SUN, TEAL, inversions, next_rows, text
from wider_rows import CASE

SIZES = (6, 7, 8)


def capacity(row):
    # Taking the first available edge cannot hurt: if a maximum matching
    # uses the next edge instead, replace it with this one.
    count, i = 0, 0
    while i + 1 < len(row):
        if row[i] > row[i + 1]:
            count += 1
            i += 2
        else:
            i += 1
    return count


def finalists(row, children):
    work = loads(row)
    best, tied = (), []
    for child in children:
        pairs = tuple(i for i in range(len(row) - 1) if row[i] == child[i + 1])
        score = (len(pairs), sum(work[i] + work[i + 1] for i in pairs),
                 sum(row[i] - row[i + 1] for i in pairs))
        if score > best:
            best, tied = score, []
        if score == best:
            tied.append((pairs, child))
    return sorted(tied)


def study(size):
    home = tuple(range(1, size + 1))
    table = {home: (0, 0, 0)}  # unrestricted, leftmost, lookahead
    shifts = Counter({0: 1})
    for row in sorted(permutations(home), key=inversions)[1:]:
        children = list(next_rows(row))
        tied = finalists(row, children)
        left = tied[0][1]
        ahead = max(tied, key=lambda move: capacity(move[1]))[1]
        minimum = min(table[child][0] for child in children) + 1
        left_time, ahead_time = table[left][1] + 1, table[ahead][2] + 1
        table[row] = minimum, left_time, ahead_time
        shifts[ahead_time - left_time] += 1
    return table, shifts


def svg():
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="562" viewBox="0 0 880 562" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">Swap Weather: Next Round</title>',
        '<desc id="desc">When opening batches tie on size, busyness and width, prefer the one '
        'that leaves more disjoint swaps for next round. Two openings illustrate the rule, '
        'and a census compares it to going leftmost without looking ahead.</desc>',
        f'<rect width="880" height="562" fill="{BG}"/>',
        '<g font-family="system-ui, sans-serif">',
        text(40, 42, 'SWAP WEATHER / 06', 15, TEAL, weight=700),
        text(40, 87, 'Next Round', 38, weight=700),
        text(40, 122, 'Same batch size, same busyness, same width. What can move next?', 18, SOFT),
        text(40, 162, 'START     ' + '  '.join(map(str, CASE)), 18, weight=700),
    ]
    for col, (pairs, child) in enumerate(finalists(CASE, biggest_batches(CASE))):
        x = 40 + col * 410
        color = SUN if col == 0 else TEAL
        swaps = ' · '.join(f'{CASE[i]}↔{CASE[i+1]}' for i in pairs)
        out.extend([
            text(x, 201, 'LEFTMOST OPENING' if col == 0 else 'OTHER OPENING', 15, color, weight=700),
            text(x, 229, f'Swap {swaps}', 19),
            text(x, 258, f'{capacity(child)} swaps available next round', 21, color, weight=700),
            text(x, 286, f'{1 + finish(child, (0, 1))} rounds if going leftmost after this tie', 16, SOFT),
        ])
    out.extend([
        f'<path d="M40 315H840 M40 376H840 M40 505H840" stroke="{RULE}"/>',
        text(40, 344, 'Adding one-round lookahead before falling back to leftmost', 19, weight=700),
    ])
    xs = (270, 411, 552, 693, 820)
    for x, label in zip(xs, ('Faster', 'Unchanged', 'Slower', 'Optimal before', 'Optimal after')):
        out.append(text(x, 367, label, 15, SOFT, 'middle', 700))
    for i, size in enumerate(SIZES):
        table, shifts = study(size)
        values = (sum(n for d, n in shifts.items() if d < 0), shifts[0],
                  sum(n for d, n in shifts.items() if d > 0),
                  sum(a == b for a, b, _ in table.values()),
                  sum(a == c for a, _, c in table.values()))
        y = 410 + 38 * i
        out.append(f'<g data-size="{size}"><title>{len(table):,} starts; '
                   + ', '.join(f'{n:,} at {d:+d} rounds' for d, n in sorted(shifts.items())) + '</title>')
        out.append(text(40, y, f'{size} tiles', 19, weight=700))
        for x, n, color in zip(xs, values, (TEAL, SOFT, SUN, SOFT, TEAL)):
            out.append(text(x, y, f'{n:,}', 19, color, 'middle', 700))
        out.append('</g>')
    out.append(text(40, 539, 'One row gets slower: 7  6  5  8  1  3  4  2 takes nine rounds instead of eight.', 16, SOFT))
    return '\n'.join([*out, '</g>', '</svg>', ''])


if __name__ == '__main__':
    print(svg(), end='')
