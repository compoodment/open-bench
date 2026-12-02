#!/usr/bin/env python3
"""Draw when each square can flip on a six-move shortest route."""
from collections import Counter

import drift

STEPS = 6


def study(boards, adj):
    trees = [drift.shortest(adj, i) for i in range(len(boards))]
    edges = [[(j, min(min(piece) for piece in board - boards[j])) for j in adj[i]]
             for i, board in enumerate(boards)]
    histogram, twenty = Counter(), Counter()
    examples = {}
    for a, (da, wa) in enumerate(trees):
        for b in range(a + 1, len(boards)):
            if da[b] != STEPS:
                continue
            db, wb = trees[b]
            rows = {}
            for i, neighbors in enumerate(edges):
                k = da[i]
                if not 0 <= k < STEPS or k + db[i] != STEPS:
                    continue
                for j, square in neighbors:
                    if k + 1 + db[j] == STEPS:
                        # Each shortest prefix to i can use this edge with each suffix from j.
                        rows.setdefault(square, [0] * STEPS)[k] += wa[i] * wb[j]
            fixed = sum(sum(bool(n) for n in row) == 1 for row in rows.values())
            histogram[fixed] += 1
            if wa[b] == 20:
                twenty[fixed] += 1
                examples.setdefault(fixed, (a, b, tuple(sorted(rows.items()))))
    return histogram, twenty, examples


def draw(boards, histogram, twenty, examples):
    palette = ('#273343', '#31505d', '#376b70', '#508e87', '#66af9e', '#96dac1')
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="604" '
             'viewBox="0 0 940 604" role="img" aria-labelledby="title desc">',
             '<title id="title">The Flip Clock</title>',
             '<desc id="desc">Two pairs of domino tilings have twenty shortest sequences each. '
             'In one pair a square always flips last; in the other, no square has a fixed step.</desc>',
             '<style>text{font-family:monospace}</style>',
             '<rect width="940" height="604" fill="#161a26"/>']

    def text(x, y, label, size=14, color='#e9e9ee', anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                     f'text-anchor="{anchor}">{label}</text>')

    def rect(x, y, w, h, color, radius=4):
        lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>')

    def board(i, x, y, label):
        text(x, y - 9, label, 11, '#b5bacb')
        for a, b in sorted(boards[i]):
            r, c = divmod(a, drift.COLS)
            w, h = (1, 2) if b - a == drift.COLS else (2, 1)
            rect(x + 14*c, y + 14*r, 14*w - 2, 14*h - 2, '#8294ab', 2)

    text(32, 54, 'THE FLIP CLOCK', 38)
    text(32, 84, 'Six flips and twenty shortest sequences each. Different deadlines.', 16, '#b5bacb')
    for x, fixed, heading in ((32, 1, 'ONE SQUARE ALWAYS GOES LAST'),
                              (480, 0, 'NO SQUARE HAS A FIXED STEP')):
        a, b, rows = examples[fixed]
        rect(x, 109, 428, 360, '#202737', 12)
        text(x + 18, 143, heading, 17)
        board(a, x + 18, 178, 'START')
        board(b, x + 132, 178, 'TARGET')
        text(x + 241, 200, f'{twenty[fixed]} of {sum(twenty.values())} pairs', 14)
        text(x + 241, 222, 'with 20 routes', 13, '#b5bacb')
        text(x + 18, 263, 'SQUARE', 12, '#b5bacb')
        for k in range(STEPS):
            text(x + 110 + 53*k, 263, str(k + 1), 12, '#b5bacb', 'middle')
        for r, (square, counts) in enumerate(rows):
            br, bc = divmod(square, drift.COLS)
            y = 273 + 30*r
            text(x + 18, y + 17, f'{br+1},{bc+1}', 14)
            for k, n in enumerate(counts):
                cx = x + 110 + 53*k
                color = '#ffc06f' if n == 20 else palette[min((n + 3)//4, 5)]
                lines.append(f'<g class="count" data-square="{square}" data-step="{k+1}" data-n="{n}">'
                             f'<title>Square ({br+1}, {bc+1}), step {k+1}: {n} of 20 sequences</title>')
                rect(cx - 23, y, 46, 25, color)
                text(cx, y + 17, str(n) if n else '·', 14,
                     '#161a26' if n > 12 else '#e9e9ee', 'middle')
                lines.append('</g>')
    text(32, 503, 'Each tile counts routes using that square on that step. Square labels give', 15)
    text(32, 526, 'the top-left row and column of the 2×2 block, starting at 1.', 15)
    summary = '  /  '.join(f'{histogram[k]:,} with {k} fixed' for k in sorted(histogram))
    text(32, 570, f'ALL {sum(histogram.values()):,} SIX-FLIP PAIRS:  {summary}', 15, '#b5bacb')
    return '\n'.join(lines + ['</svg>', ''])


def demo():
    boards = drift.tilings()
    return draw(boards, *study(boards, drift.graph(boards)))


if __name__ == '__main__':
    print(demo(), end='')
