#!/usr/bin/env python3
"""Insert one empty slot into every gap of every half-full road; draw the results."""

from itertools import combinations

K = 8
BG, INK, MUTED, FAST, SAME = '#101824', '#edf2f7', '#b9c9dc', '#6ee7d6', '#ffbc73'


def gaps(cars, slots):
    """Empty spaces after each car, including the wraparound gap."""
    return tuple(b - a - 1 for a, b in zip(cars, (*cars[1:], cars[0] + slots)))


def clearing_tick(open_spaces):
    """First tick at which every car can move, for an at-most-half-full road."""
    # At tick t the forward-motion bound for a car, relative to moving freely,
    # is the minimum of the running sums of gap-1 out to t cars ahead.
    # A full lap adds a nonnegative amount, so the first minimum is within one
    # lap. The car moves freely forever after reaching that first minimum.
    k = len(open_spaces)
    latest = 0
    for start in range(k):
        height = low = first = 0
        for step in range(1, k):
            height += open_spaces[(start + step - 1) % k] - 1
            if height < low:
                low, first = height, step
        latest = max(latest, first)
    return latest


def inserted(open_spaces, after):
    # The extra space raises a suffix of every car's running-sum sequence by
    # one. This can only leave the first minimum in place or move it earlier.
    return (*open_spaces[:after], open_spaces[after] + 1, *open_spaces[after+1:])


def census(k=K):
    """Rows: original clearing tick; columns: new clearing tick."""
    counts = [[0] * k for _ in range(k)]
    cache = {}

    def tick(road):
        if road not in cache:
            cache[road] = clearing_tick(road)
        return cache[road]

    for cars in combinations(range(2*k), k):
        road = gaps(cars, 2*k)
        old = tick(road)
        for after in range(k):
            counts[old][tick(inserted(road, after))] += 1
    return counts


def render(counts):
    k = len(counts)
    total = sum(map(sum, counts))
    faster = sum(sum(row[:old]) for old, row in enumerate(counts))
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="646" viewBox="0 0 880 646" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: A Spare Slot</title>',
           f'<desc id="desc">Clearing time before and after inserting a single empty space into a half-full ring. {faster:,} of {total:,} insertions speed up clearing; none slow it down.</desc>',
           f'<rect width="880" height="646" fill="{BG}"/>',
           f'<g font-family="monospace" fill="{INK}">',
           f'<text x="42" y="36" font-size="13" fill="{MUTED}">TRAFFIC ETCH / 8 CARS / 16 → 17 SLOTS</text>',
           '<text x="40" y="83" font-size="44" font-weight="bold">A SPARE SLOT</text>',
           '<text x="42" y="112" font-size="14">Give the road one more space. Does the jam clear any sooner?</text>',
           f'<text x="170" y="157" font-size="13" fill="{MUTED}">TICKS WITH THE SPARE SLOT →</text>',
           f'<text x="31" y="188" font-size="13" fill="{MUTED}">ORIGINAL ↓</text>']
    for i, row in enumerate(counts):
        x, y = 160 + i*70, 203 + i*39
        svg.extend([f'<text x="{x+33}" y="188" font-size="14" text-anchor="middle">{i}</text>',
                    f'<text x="131" y="{y+22}" font-size="14" text-anchor="end">{i}</text>'])
        for j, count in enumerate(row):
            if j > i and not count:
                continue
            x = 160 + j*70
            if not count:
                svg.append(f'<rect x="{x}" y="{y}" width="66" height="35" fill="none" stroke="#35465c"/>')
                continue
            share = count / sum(row)
            color = SAME if j == i else FAST
            label = '&lt;0.1%' if share < .0005 else f'{share:.1%}'
            svg.extend([f'<rect class="cell" x="{x}" y="{y}" width="66" height="35" fill="{color}" fill-opacity="{.13 + .83*share:.3f}" data-before="{i}" data-after="{j}" data-count="{count}"><title>{i} → {j} ticks: {count:,} insertions ({share:.2%} of row)</title></rect>',
                        f'<text x="{x+33}" y="{y+22}" font-size="12" text-anchor="middle" fill="{BG if share >= .65 else INK}">{label}</text>'])
    svg.extend([f'<text x="42" y="549" font-size="16" fill="{FAST}">{faster:,} of {total:,} insertions save time ({faster/total:.1%}).</text>',
                f'<text x="42" y="577" font-size="13" fill="{MUTED}">Percentages are within each row. Amber = no change; mint = faster.</text>',
                f'<text x="42" y="598" font-size="13" fill="{MUTED}">Count each labeled start and each choice of car to insert the slot after.</text>',
                f'<text x="42" y="623" font-size="13" fill="{MUTED}">7 → 0 ticks: split the leading pair in 1100101010101010 with a spare 0.</text>',
                '</g></svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(census()), end='')
