#!/usr/bin/env python3
"""Draw every largest-batch route from a start where the first tie matters."""

from collections import Counter
from functools import cache
from itertools import permutations

from greedy import biggest_batches, greedy_rounds
from weather import BG, HOME, RULE, SOFT, SUN, TEAL, rounds, text

START = (4, 6, 5, 2, 3, 1)


@cache
def worst_rounds(row):
    return max((1 + worst_rounds(child) for child in biggest_batches(row)), default=0)


def census():
    return Counter((greedy_rounds(row) - rounds(row), worst_rounds(row) - greedy_rounds(row))
                   for row in permutations(HOME))


def layers():
    layer = (START,)
    while layer:
        yield layer
        layer = tuple(sorted({child for row in layer for child in biggest_batches(row)},
                             key=lambda row: (greedy_rounds(row), row)))


def svg():
    steps = list(layers())
    counts = census()
    same, one, two, never = (counts[key] for key in ((0, 0), (0, 1), (0, 2), (1, 0)))
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1010" height="510" viewBox="0 0 1010 510" role="img" aria-labelledby="title desc">',
        '<title id="title">Swap Weather: Two Swaps Either Way</title>',
        '<desc id="desc">Every largest-batch route from 4 6 5 2 3 1. Both openings swap two pairs. '
        'Swapping 6 with 5 leads to a six- or seven-round finish; swapping 5 with 2 always finishes in five. '
        f'Across all six-tile rows, ties can cost one round in {one} starts and two in {two}.</desc>',
        f'<rect width="1010" height="510" fill="{BG}"/>',
        '<g font-family="system-ui, sans-serif">',
        text(38, 42, 'SWAP WEATHER / 03', 15, TEAL, weight=700),
        text(38, 86, 'Two Swaps Either Way', 38, weight=700),
        text(38, 119, 'Every branch takes the largest batch of out-of-order neighbor swaps. No tile moves twice per round.', 17, SOFT),
    ]
    x = lambda step: 86 + 120 * step
    y = lambda rank: 216 + 62 * rank
    fast = {START}
    for step, layer in enumerate(steps):
        out.append(text(x(step), 166, 'START' if not step else f'ROUND {step}', 13, SOFT, 'middle', 700))
        if step + 1 == len(steps):
            continue
        fast_next = set()
        for rank, row in enumerate(layer):
            for child in biggest_batches(row):
                on_fast = row in fast and step + 1 + greedy_rounds(child) == rounds(START)
                if on_fast:
                    fast_next.add(child)
                a, b = y(rank), y(steps[step + 1].index(child))
                out.append(f'<path d="M{x(step)+48} {a} C{x(step)+62} {a}, {x(step)+58} {b}, {x(step)+72} {b}" '
                           f'fill="none" stroke="{TEAL if on_fast else SUN}" stroke-width="2.5"/>')
        fast = fast_next
    for step, layer in enumerate(steps):
        for rank, row in enumerate(layer):
            label = ' '.join(map(str, row))
            color = TEAL if step + greedy_rounds(row) == rounds(START) else SUN
            out.extend([
                f'<g data-step="{step}" data-row="{label}">',
                f'<rect x="{x(step)-48}" y="{y(rank)-18}" width="96" height="36" rx="8" '
                f'fill="{color if row == HOME else BG}" stroke="{color}"/>',
                text(x(step), y(rank)+5, label, 14, BG if row == HOME else color, 'middle', 700),
                '</g>',
            ])
    out.extend([
        f'<path d="M38 375H972" stroke="{RULE}"/>',
        text(38, 408, 'Teal: a five-round finish. Rust: six or seven rounds. Filled tiles are sorted.', 18, weight=700),
        text(38, 442, f'Of 720 starts: all largest-batch routes are optimal for {same}; none are optimal for {never}.', 16, SOFT),
        text(38, 469, f'For the other {one + two}, ties matter: the worst tie choices cost one round for {one} starts and two for {two}.', 16, SOFT),
        '</g>', '</svg>', '',
    ])
    return '\n'.join(out)


if __name__ == '__main__':
    print(svg(), end='')
