#!/usr/bin/env python3
"""Draw where one-round lookahead loses its early lead (SVG to stdout)."""

from greedy import biggest_batches
from next_round import capacity, finalists
from weather import BG, INK, RULE, SOFT, SUN, TEAL, rounds, text

START = (7, 6, 5, 8, 1, 3, 4, 2)
HOME = tuple(sorted(START))


def trace(lookahead):
    row, states, batches = START, [START], []
    while row != HOME:
        tied = finalists(row, biggest_batches(row))
        pairs, row = max(tied, key=lambda move: capacity(move[1])) if lookahead else tied[0]
        batches.append(pairs)
        states.append(row)
    return states, batches


def draw_track(left, title, color, lookahead, join):
    rows, batches = trace(lookahead)
    x = lambda i: left + 75 + i * 36
    y = lambda step: 242 + step * 39
    out = [text(left, 183, title, 23, color, weight=700),
           text(left, 212, 'Round', 13, SOFT), text(left + 372, 212, 'Swaps', 13, SOFT, 'end')]
    for step, row in enumerate(rows):
        if row == join:
            out.append(f'<rect x="{left - 10}" y="{y(step) - 16}" width="394" height="32" rx="8" fill="#dcebe3"/>')
    for step, pairs in enumerate(batches, 1):
        for i in pairs:
            out.append(f'<path d="M{x(i)} {y(step-1)}L{x(i+1)} {y(step)} M{x(i+1)} {y(step-1)}L{x(i)} {y(step)}" '
                       f'stroke="{color}" stroke-width="2" opacity=".55"/>')
    for step, row in enumerate(rows):
        out.append(f'<g data-round="{step}">')
        out.append(text(left + 18, y(step) + 5, step, 14, SOFT, 'middle'))
        for i, tile in enumerate(row):
            moved = step and (i in batches[step-1] or i-1 in batches[step-1])
            out.append(f'<circle cx="{x(i)}" cy="{y(step)}" r="12" fill="{BG}" stroke="{color if moved else RULE}"/>')
            out.append(text(x(i), y(step) + 5, tile, 14, color if moved else INK, 'middle', 700))
        if step:
            count = len(batches[step - 1])
            out.append(text(left + 357, y(step) + 5, count, 16, color, 'middle', 700))
        out.append('</g>')
    return out


def svg():
    left, first = trace(False)
    ahead, second = trace(True)
    join = next(row for row in left[1:] if row in ahead[1:])
    a, b = left.index(join), ahead.index(join)
    assert sum(map(len, first[:a])) == sum(map(len, second[:b]))
    return '\n'.join([
        '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="742" viewBox="0 0 880 742" role="img" aria-labelledby="title desc">',
        '<title id="title">Swap Weather: The Lead That Vanished</title>',
        '<desc id="desc">The leftmost opening allows two swaps next round, and the lookahead opening allows three. '
        'The routes reach the same highlighted row in five and six rounds respectively and then make identical moves.</desc>',
        f'<rect width="880" height="742" fill="{BG}"/>',
        '<g font-family="system-ui, sans-serif">',
        text(40, 42, 'SWAP WEATHER / 07', 15, TEAL, weight=700),
        text(40, 88, 'The Lead That Vanished', 38, weight=700),
        text(40, 123, 'Lookahead gets an extra swap in round 2. Leftmost gets all eight tiles moving in round 5.', 18, SOFT),
        f'<path d="M440 161V610 M40 633H840" stroke="{RULE}"/>',
        *draw_track(40, f'Leftmost · {len(first)} rounds', TEAL, False, join),
        *draw_track(464, f'Lookahead · {len(second)} rounds', SUN, True, join),
        text(40, 665, f'Same green row, same {sum(map(len, first[:a]))} swaps: round {a} on the left, round {b} on the right.', 20, TEAL, weight=700),
        text(40, 697, f'From there the moves are identical. The unrestricted minimum from the start is {rounds(START)} rounds.', 16, SOFT),
        '</g>', '</svg>', '',
    ])


if __name__ == '__main__':
    print(svg(), end='')
