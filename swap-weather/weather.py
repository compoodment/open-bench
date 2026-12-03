#!/usr/bin/env python3
"""Draw two six-tile sorts and a census of parallel rounds (SVG to stdout)."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations
from xml.sax.saxutils import escape

HOME = (1, 2, 3, 4, 5, 6)
FAST = (2, 4, 1, 6, 3, 5)
SLOW = (2, 3, 4, 5, 6, 1)

@lru_cache(maxsize=None)
def matchings(edges):
    return tuple(
        tuple(i for i in range(edges) if mask & (1 << i))
        for mask in range(1, 1 << edges) if not mask & (mask << 1)
    )


def inversions(row):
    return sum(a > b for i, a in enumerate(row) for b in row[i + 1:])


def next_rows(row):
    for pairs in matchings(len(row) - 1):
        if all(row[i] > row[i + 1] for i in pairs):
            moved = list(row)
            for i in pairs:
                moved[i], moved[i + 1] = row[i + 1], row[i]
            yield tuple(moved)


@lru_cache(maxsize=None)
def rounds(row):
    return min((1 + rounds(child) for child in next_rows(row)), default=0)


def route(row):
    yield row
    while row != HOME:
        row = min(next_rows(row), key=lambda child: (rounds(child), child))
        yield row


def census():
    counts = defaultdict(Counter)
    for row in permutations(HOME):
        counts[inversions(row)][rounds(row)] += 1
    return counts


BG, INK, SOFT = '#fbf4e3', '#242b35', '#535c66'
RULE, TEAL, SUN = '#bdb3a4', '#16615b', '#a34026'


def text(x, y, value, size=16, color=INK, anchor='start', weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{escape(str(value))}</text>')


def tracks(start, left, letter, title):
    rows = list(route(start))
    graph = [text(left, 159, letter, 17, TEAL, weight=700),
             text(left + 30, 159, title, 22, weight=700)]
    x = lambda i: left + 94 + i * 47
    y = lambda r: 201 + r * 53
    for step, (before, after) in enumerate(zip(rows, rows[1:])):
        for tile in HOME:
            a, b = before.index(tile), after.index(tile)
            color = SUN if tile == 1 else TEAL if a != b else RULE
            graph.append(f'<path d="M{x(a)} {y(step)} L{x(b)} {y(step + 1)}" '
                         f'stroke="{color}" stroke-width="{3 if a != b else 1}"/>')
    for step, row in enumerate(rows):
        graph.append(text(left, y(step) + 5, f'{step:02d}', 14, SOFT))
        graph.append(f'<g data-case="{letter}" data-round="{step}">')
        for i, tile in enumerate(row):
            color = SUN if tile == 1 else INK
            graph.append(f'<circle cx="{x(i)}" cy="{y(step)}" r="15" fill="{BG}" '
                         f'stroke="{color}" stroke-width="{2 if tile == 1 else 1}"/>')
            graph.append(text(x(i), y(step) + 5, tile, 15, color, 'middle', 700))
        graph.append('</g>')
    if letter == 'A':
        graph.append(text(left + 94, 355, 'Swap 2 pairs, then 3.', 17, TEAL, weight=700))
        graph.append(text(left + 94, 380, 'Six tiles allow at most three pairs per round.', 15, SOFT))
    else:
        graph.append(text(left + 94, 501, 'Tile 1 has to cross all five.', 17, SUN, weight=700))
    return graph


def chart():
    out = [text(44, 565, 'All 720 starting rows', 23, weight=700),
           text(44, 591, 'A dot means that combination occurs. Hover for the count.', 16, SOFT),
           text(44, 618, 'Rounds', 14, SOFT, weight=700)]
    for r in range(7):
        y = 770 - r * 23
        out.append(text(102, y + 5, r, 13, SOFT, 'end'))
        out.append(f'<path d="M116 {y}H854" stroke="{RULE}" stroke-width="1" opacity=".55"/>')
    for v, buckets in sorted(census().items()):
        x = 132 + v * 47
        out.append(text(x, 798, v, 14, SOFT, 'middle'))
        for r, count in sorted(buckets.items()):
            caption = (f'{count} starting row{"" if count == 1 else "s"}: '
                       f'{v} swap{"" if v == 1 else "s"}, {r} round{"" if r == 1 else "s"}')
            out.append(f'<circle cx="{x}" cy="{770 - r * 23}" r="7" '
                       f'fill="{SUN if v == 5 else TEAL}" data-swaps="{v}" data-rounds="{r}">'
                       f'<title>{caption}</title></circle>')
    out.append(text(485, 829, 'Swaps needed, one pair at a time', 15, SOFT, 'middle', 700))
    return out


def svg():
    return '\n'.join([
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="858" '
        'viewBox="0 0 900 858" role="img" aria-labelledby="title desc">',
        '<title id="title">Swap Weather: five swaps, different clocks</title>',
        '<desc id="desc">Two rows take five adjacent swaps to sort. The first takes two '
        'parallel rounds; in the second, tile one moves left in each of five rounds. '
        'The chart shows all attainable swap and round counts for six tiles.</desc>',
        f'<rect width="900" height="858" fill="{BG}"/>',
        '<g font-family="system-ui, sans-serif">',
        text(44, 43, 'SWAP WEATHER', 15, TEAL, weight=700),
        text(44, 87, 'Five swaps, different clocks', 38, weight=700),
        text(44, 116, 'In one round, swap any number of out-of-order neighbors. No tile can move twice.', 17, SOFT),
        f'<path d="M450 139V507 M44 529H856" fill="none" stroke="{RULE}"/>',
        *tracks(FAST, 44, 'A', 'Two rounds'), *tracks(SLOW, 470, 'B', 'Five rounds'),
        *chart(), '</g>', '</svg>', '',
    ])


if __name__ == '__main__':
    print(svg(), end='')
