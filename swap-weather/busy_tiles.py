#!/usr/bin/env python3
"""Compare four no-lookahead tie-breaks for the largest-batch sorting rule."""

from collections import Counter
from itertools import permutations

from greedy import biggest_batches
from tie_break import START
from weather import BG, HOME, RULE, SOFT, SUN, TEAL, rounds, text

POLICIES = (
    ('Leftmost', ()),
    ('Widest gaps', (1,)),
    ('Busiest tiles', (0,)),
    ('Busiest, then widest', (0, 1)),
)


def loads(row):
    return tuple(sum(b > a for b in row[:i]) + sum(b < a for b in row[i + 1:])
                 for i, a in enumerate(row))


def scores(row, child):
    pairs = tuple(i for i in range(len(row) - 1) if row[i] == child[i + 1])
    work = loads(row)
    return (sum(work[i] + work[i + 1] for i in pairs),
            sum(row[i] - row[i + 1] for i in pairs)), pairs


def choose(row, criteria):
    def key(child):
        totals, pairs = scores(row, child)
        return tuple(-totals[i] for i in criteria), pairs

    return min(biggest_batches(row), key=key)


def finish(row, criteria):
    elapsed = 0
    home = tuple(sorted(row))
    while row != home:
        row = choose(row, criteria)
        elapsed += 1
    return elapsed


def census():
    return {name: Counter(finish(row, criteria) - rounds(row) for row in permutations(HOME))
            for name, criteria in POLICIES}


def svg():
    counts = census()
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="590" viewBox="0 0 880 590" role="img" aria-labelledby="title desc">',
        '<title id="title">Swap Weather: Put the Busy Tiles First</title>',
        '<desc id="desc">Four ways to choose among largest batches of disjoint out-of-order neighbor swaps. '
        'Preferring the busiest tiles and then the widest number gaps is optimal for '
        f'{counts[POLICIES[-1][0]][0]} of the 720 six-tile rows. The chart compares counts of optimal, '
        'one-extra-round, and two-extra-round finishes, and shows one pair of competing openings.</desc>',
        f'<rect width="880" height="590" fill="{BG}"/>',
        '<g font-family="system-ui, sans-serif">',
        text(40, 42, 'SWAP WEATHER / 04', 15, TEAL, weight=700),
        text(40, 87, 'Put the Busy Tiles First', 38, weight=700),
        text(40, 121, 'Always take a largest batch of disjoint swaps. When batches tie, which one gets to go?', 17, SOFT),
        text(40, 147, 'Busyness adds the moving tiles’ remaining crossings. Width adds the number gaps in the swaps.', 16, SOFT),
        f'<path d="M40 172H840 M40 239H840 M40 391H840" stroke="{RULE}"/>',
        f'<rect x="40" y="353" width="800" height="36" rx="8" fill="{TEAL}" opacity=".1"/>',
        text(52, 209, 'TIE-BREAK', 14, SOFT, weight=700),
        text(52, 230, 'Any remaining ties go leftmost.', 14, SOFT),
    ]
    columns = (478, 632, 778)
    for x, name in zip(columns, ('Optimal', '+1 round', '+2 rounds')):
        out.append(text(x, 219, name, 16, SOFT, 'middle', 700))
    for i, (name, _) in enumerate(POLICIES):
        y = 269 + 36 * i
        out.append(text(52, y, name, 19, weight=700 if i == 3 else 400))
        for extra, x in enumerate(columns):
            number = counts[name][extra]
            color = TEAL if extra == 0 else SUN if number else SOFT
            out.append(text(x, y, number, 21, color, 'middle', 700))
    out.extend([
        text(40, 434, 'A tie that busyness can’t break', 23, weight=700),
        text(40, 464, 'Start: ' + '  '.join(map(str, START)), 19, SOFT, weight=700),
    ])
    choices = (('Busiest tiles', (0,), SUN), ('Busiest, then widest', (0, 1), TEAL))
    for j, (name, criteria, color) in enumerate(choices):
        child = choose(START, criteria)
        (work, gap), pairs = scores(START, child)
        x = 40 + 400 * j
        swaps = ' and '.join(f'{START[i]}↔{START[i + 1]}' for i in pairs)
        out.extend([
            text(x, 505, f'{name.upper()}  /  {finish(START, criteria)} ROUNDS', 15, color, weight=700),
            text(x, 533, f'Swap {swaps}', 20, weight=700),
            text(x, 559, f'Busyness {work}  ·  Width {gap}', 17, SOFT),
        ])
    return '\n'.join([*out, '</g>', '</svg>', ''])


if __name__ == '__main__':
    print(svg(), end='')
