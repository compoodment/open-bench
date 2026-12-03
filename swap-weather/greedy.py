#!/usr/bin/env python3
"""Draw the six-tile counterexample to taking the largest batch every round."""

from functools import cache
from itertools import permutations

from weather import BG, HOME, INK, RULE, SOFT, SUN, TEAL, next_rows, rounds, text


@cache
def biggest_batches(row):
    children = list(next_rows(row))
    if not children:
        return ()
    size = lambda child: sum(a != b for a, b in zip(row, child))
    largest = max(map(size, children))
    return tuple(child for child in children if size(child) == largest)


@cache
def greedy_rounds(row):
    # Give the largest-batch policy the benefit of perfect tie-breaking.
    return min((1 + greedy_rounds(child) for child in biggest_batches(row)), default=0)


def losses():
    return [row for row in permutations(HOME) if greedy_rounds(row) > rounds(row)]


def journey(row, greedy):
    yield row
    while row != HOME:
        choices = biggest_batches(row) if greedy else next_rows(row)
        cost = greedy_rounds if greedy else rounds
        row = min(choices, key=lambda child: (cost(child), child))
        yield row


def panel(start, left, greedy):
    rows = list(journey(start, greedy))
    color = SUN if greedy else TEAL
    name = 'biggest' if greedy else 'optimal'
    x = lambda pos: left + 116 + 46 * pos
    y = lambda step: 244 + 47 * step
    yield text(left, 159, 'BIGGEST BATCH EVERY TIME' if greedy else 'SMALLER FIRST BATCH', 15, color, weight=700)
    yield text(left, 195, f'{len(rows) - 1} rounds', 28, weight=700)
    for step, (before, after) in enumerate(zip(rows, rows[1:])):
        for i, tile in enumerate(before):
            j = after.index(tile)
            if i != j:
                yield (f'<path d="M{x(i)} {y(step)}L{x(j)} {y(step+1)}" '
                       f'stroke="{color}" stroke-width="3" opacity=".8"/>')
        count = sum(a != b for a, b in zip(before, after)) // 2
        yield text(left + 15, y(step) + 28, f'{count} swap' + ('s' if count > 1 else ''), 14, color,
                   weight=700 if step == 0 else 400)
    for step, row in enumerate(rows):
        yield text(left, y(step) + 5, f'{step:02}', 13, SOFT)
        yield f'<g data-route="{name}" data-step="{step}">'
        for i, tile in enumerate(row):
            yield f'<circle cx="{x(i)}" cy="{y(step)}" r="15" fill="{BG}" stroke="{RULE}"/>'
            yield text(x(i), y(step) + 5, tile, 15, INK, 'middle', 700)
        yield '</g>'


def svg():
    start, = losses()
    return '\n'.join([
        '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="657" viewBox="0 0 880 657" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">Swap Weather: The Biggest Batch Trap</title>',
        '<desc id="desc">The row 4, 6, 5, 2, 1, 3 sorts in five rounds if you first swap 5 with 2. '
        'Always taking the largest batch takes six rounds even with the best tie breaking. '
        'This is the only counterexample among the 720 six-tile starting rows.</desc>',
        f'<rect width="880" height="657" fill="{BG}"/>',
        '<g font-family="system-ui, sans-serif">',
        text(39, 43, 'SWAP WEATHER / 02', 15, TEAL, weight=700),
        text(39, 86, 'The Biggest Batch Trap', 38, weight=700),
        text(39, 116, 'Swap out-of-order neighbors. A tile can move only once per round.', 17, SOFT),
        f'<path d="M440 140V545 M39 551H841" fill="none" stroke="{RULE}"/>',
        *panel(start, 39, True), *panel(start, 465, False),
        text(39, 585, '1 of 720 starts punishes the biggest batch, even with perfect tie-breaking.', 19, weight=700),
        text(39, 614, 'Swapping 5 and 2 first lets both move again in round 2. The two-swap opening leaves both in place.', 16, SOFT),
        '</g>', '</svg>', '',
    ])


if __name__ == '__main__':
    print(svg(), end='')
