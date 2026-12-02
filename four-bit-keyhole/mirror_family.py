#!/usr/bin/env python3
"""Draw the four best Five-Bit Mirror wheels as paired strips."""

from keyhole import mirror_pairs, rings, text

FLIP = str.maketrans('01', '10')
GOLD, PALE = '#f6d17b', '#e9eeeb'
LABELS = ('A / Original', 'B / Swap 0 and 1',
          'C / Read backward', 'D / Swap and read backward')


def anchor(ring):
    start = (ring + ring[:4]).index('00000')
    return ring[start:] + ring[:start]


def family():
    scores = {ring: len(mirror_pairs(ring)) for ring in rings(5)}
    best = max(scores.values())
    winners = {ring for ring, score in scores.items() if score == best}
    a = min(winners)
    b = a.translate(FLIP)
    orbit = tuple(map(anchor, (a, b, a[::-1], b[::-1])))
    if len(set(orbit)) != len(orbit) or set(orbit) != winners:
        raise ValueError('Winners do not form the expected four-wheel family')
    return orbit


def panel(ring, label, x, y):
    yield f'<g class="panel" transform="translate({x} {y})">'
    yield '<rect width="466" height="158" rx="12" fill="#fffdf8" stroke="#d5ded8"/>'
    yield text(18, 30, label, 19, 700)
    starts = set(mirror_pairs(ring))
    for i, (a, b) in enumerate(zip(ring[:16], ring[16:])):
        col = 62 + 24 * i
        yield f'<g class="pair" data-start="{i}"><title>Slots {i} and {i+16}: {a} / {b}</title>'
        yield f'<rect x="{col}" y="47" width="22" height="62" rx="4" fill="{GOLD if a != b else PALE}"/>'
        yield text(col + 11, 70, a, 17, 700, ' class="digit" text-anchor="middle"')
        yield text(col + 11, 98, b, 17, 700, ' class="digit" text-anchor="middle"')
        if i in starts:
            yield f'<circle class="start" cx="{col+11}" cy="131" r="4" fill="#b05224"/>'
        yield '</g>'
    yield text(18, 70, '0–15', 13)
    yield text(18, 98, '16–31', 13)
    yield text(18, 136, 'start', 13)
    yield '</g>'


def sheet():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="984" height="528" '
           'viewBox="0 0 984 528" role="img" aria-labelledby="title desc">',
           '<title id="title">One Wheel, Four Ways</title>',
           '<desc id="desc">The four best Five-Bit Mirror wheels, each split into '
           'two halves. Gold pairs are opposite digits that differ. A dot marks '
           'the start of five consecutive gold pairs.</desc>',
           '<rect width="984" height="528" fill="#f2f5ef"/>',
           '<g fill="#172a32" font-family="sans-serif">',
           text(18, 46, 'ONE WHEEL, FOUR WAYS', 30, 800, ' letter-spacing="1"'),
           text(18, 76, 'The same record: eight opposite word pairs change every digit.', 18)]
    for i, (ring, label) in enumerate(zip(family(), LABELS)):
        svg.extend(panel(ring, label, 18 + 482 * (i % 2), 98 + 174 * (i // 2)))
    svg.extend([
        text(18, 463, 'Each wheel is rotated to start at 00000, then split into two halves.', 16),
        text(18, 488, 'Gold = opposite digits differ.  Dot = a five-digit window starts here and flips all five.', 16),
        text(18, 513, 'Read columns cyclically: at the right edge, wrap to the left and swap rows.', 16),
        '</g>', '</svg>',
    ])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(sheet(), end='')
