#!/usr/bin/env python3
"""Cut and rejoin a five-bit wheel without replacing any of its words."""

from itertools import combinations

from keyhole import mirror_pairs, mirror_ring, text, windows

A, B = '0101', '1100'
COLORS = ('#f6d17b', '#a8dbc8', '#bdc9f1', '#f4bca7')


def tails(words):
    cuts = {}
    for i, word in enumerate(words):
        cuts.setdefault(word[1:], []).append(i)
    return cuts


def alternate(a, b):
    return (a[0] < b[0] < a[1]) != (a[0] < b[1] < a[1])


def cycles(words, switches):
    """Return cycles of window indices after swapping exits at each suffix."""
    nxt = list(range(1, len(words))) + [0]
    cuts = tails(words)
    for label in switches:
        i, j = cuts[label]
        nxt[i], nxt[j] = nxt[j], nxt[i]
    seen, loops = set(), []
    for start in range(len(words)):
        if start in seen:
            continue
        i, loop = start, []
        while i not in seen:
            seen.add(i)
            loop.append(i)
            i = nxt[i]
        loops.append(loop)
    return loops


def bits(words, loop):
    return ''.join(words[i][0] for i in loop)


def segments(words):
    cuts = tails(words)
    ends = sorted(cuts[A] + cuts[B])
    n = len(words)
    return [[i % n for i in range(lo + 1, hi + 1)]
            for lo, hi in zip(ends, ends[1:] + [ends[0] + n])]


def segment_loops(words, pieces, switches):
    # Each piece travels intact. Follow its last window to the next piece.
    starts = {p[0]: k for k, p in enumerate(pieces)}
    found = []
    for loop in cycles(words, switches):
        order = [starts[i] for i in loop if i in starts]
        k = order.index(min(order))
        found.append(order[k:] + order[:k])
    return sorted(found)


def sheet():
    words = windows(mirror_ring(), 5)
    pieces = segments(words)
    cuts = tails(words)
    count = sum(alternate(a, b) for a, b in combinations(cuts.values(), 2))
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="525" '
           'viewBox="0 0 920 525" role="img" aria-labelledby="title desc">',
           '<title id="title">The Two-Swap Wheel</title>',
           '<desc id="desc">Four colored segments make one 32-word loop. '
           'Swapping the exits at A splits it into two loops; also swapping '
           'the exits at B makes one loop in a different order.</desc>',
           '<rect width="920" height="525" fill="#f2f5ef"/>',
           '<g fill="#172a32" font-family="sans-serif">',
           text(24, 46, 'THE TWO-SWAP WHEEL', 31, 800, ' letter-spacing="1"'),
           text(24, 76, f'A = {A} and B = {B}. Each labels two joins with the same four-bit overlap.', 17)]
    titles = ('Original: one loop', 'Swap the two exits at A: two separate loops',
              'Swap the two exits at B as well: one new loop')
    for row, switches in enumerate(((), (A,), (A, B))):
        y, x = 119 + row * 111, 24
        svg.append(text(x, y, titles[row], 20, 700))
        for order in segment_loops(words, pieces, switches):
            length = sum(len(pieces[k]) for k in order)
            svg.append(f'<g class="loop" data-row="{row}">')
            left = x
            for k in order:
                piece = pieces[k]
                digits = bits(words, piece)
                ends = 'A → B' if k % 2 == 0 else 'B → A'
                width = 24 * len(digits)
                svg.append(f'<g class="piece" data-id="{k+1}"><title>{len(digits)} words; {ends}</title>')
                svg.append(f'<rect x="{x}" y="{y+11}" width="{width}" height="49" rx="5" fill="{COLORS[k]}"/>')
                svg.append(text(x+8, y+28, f'{k+1}  /  {ends}', 13, 700))
                for j, digit in enumerate(digits):
                    svg.append(text(x+12+24*j, y+51, digit, 17, 700,
                                    ' class="digit" text-anchor="middle" font-family="monospace"'))
                svg.append('</g>')
                x += width + 4
            svg.append(text(left, y+81, f'↻  {length} words', 14))
            svg.append('</g>')
            x += 32
    new_loop, = cycles(words, (A, B))
    before, after = len(mirror_pairs(bits(words, range(32)))), len(mirror_pairs(bits(words, new_loop)))
    svg.extend([
        text(24, 462, 'Read each loop left to right, then wrap to its start. Each digit begins a five-bit word.', 16),
        text(24, 487, f'{count} of 120 label pairs alternate around this wheel. Only those swaps rejoin it.', 16),
        text(24, 512, f'This splice keeps all 32 words but takes exact opposite pairs from {before} to {after}.', 16),
        '</g>', '</svg>',
    ])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(sheet(), end='')
