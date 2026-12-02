#!/usr/bin/env python3
"""Can pairwise flip rules reconstruct every shortest route on the 4×6 board?

Intersect the sets of events seen immediately before each event to get its
mandatory predecessors. Every actual shortest route obeys these rules, and a
sequence of square labels can follow at most one route from a given start.
So if the count of orders allowed by the rules equals the shortest-route
count, no extra (unrealizable) orders have slipped in.
"""
from collections import Counter

import drift


def order_count(bits, before):
    """Count orders by adding one square whose prerequisites are already in the mask."""
    ways = {0: 1}
    for _ in before:
        following = Counter()
        for mask, n in ways.items():
            for bit, rules in before.items():
                if not mask & bit and not rules & ~mask:
                    following[mask | bit] += n
        ways = following
    return ways.get(bits, 0)


def study(boards, adj):
    trees = [drift.shortest(adj, i) for i in range(len(boards))]
    edges = [tuple((j, 1 << min(map(min, board - boards[j]))) for j in neighbors)
             for board, neighbors in zip(boards, adj)]
    counts, repeats, six = Counter(), Counter(), Counter()
    example = None
    for a, (da, wa) in enumerate(trees):
        by_depth = sorted(range(len(boards)), key=da.__getitem__)
        for b in range(a + 1, len(boards)):
            length, (db, _) = da[b], trees[b]
            masks = {a: 0}
            before, ranks = {}, {}
            for i in by_depth:
                k = da[i]
                if k >= length:
                    break
                if k + db[i] != length:
                    continue
                for j, bit in edges[i]:
                    if k + 1 + db[j] != length:
                        continue
                    mask = masks[i]
                    # If a square flips again, treat its next occurrence as a new event.
                    while bit & mask:
                        bit <<= drift.N
                    if masks.setdefault(j, mask | bit) != mask | bit:
                        raise ValueError(f'not a unique set of flip events at {a}, {i}, {j}, {b}')
                    before[bit] = before.get(bit, mask) & mask
                    ranks.setdefault(bit, set()).add(k + 1)
            if order_count(masks[b], before) != wa[b]:
                raise ValueError(f'pairwise orders do not suffice for {a}, {b}')
            counts[length] += 1
            if masks[b] >> drift.N:
                repeats[length] += 1
            if length != 6:
                continue
            relations = sum(mask.bit_count() for mask in before.values())
            fixed = sum(len(steps) == 1 for steps in ranks.values())
            six[fixed, relations] += 1
            if not fixed and relations and (example is None or relations > example[0]):
                example = (relations, a, b, wa[b], before, ranks)
    return counts, repeats, six, example


def covers(before):
    """Keep just those rules not implied via a third square."""
    return {(a, b) for b, mask in before.items() for a in before if mask & a
            and not any(mask & c and before[c] & a for c in before)}


def draw(boards, counts, repeats, six, example):
    n, start, target, ways, before, ranks = example
    ids = dict(zip(sorted(before), 'ABCDEF'))
    points = dict(zip('ABCDEF', [(68, 308), (259, 308), (355, 308),
                                 (164, 448), (68, 393), (164, 393)]))
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="586" '
             'viewBox="0 0 900 586" role="img" aria-labelledby="title desc">',
             '<title id="title">The Flip Queue</title>',
             '<desc id="desc">Six mobile flips obey five direct rules: A before B, B before C, '
             'E before D and F, and F before B. No flip has a fixed step.</desc>',
             '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
             'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
             '<path d="M0 0L10 5L0 10Z" fill="#ffbb82"/></marker></defs>',
             '<style>text{font-family:monospace}</style>',
             '<rect width="900" height="586" fill="#171c2a"/>']

    def text(x, y, label, size=14, color='#f3efe3', anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                     f'text-anchor="{anchor}">{label}</text>')

    def circle(x, y, r, color):
        lines.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    text(32, 54, 'THE FLIP QUEUE', 38)
    text(32, 84, 'Nobody has a fixed step. Some still have to wait.', 16, '#b8c2d7')
    for x, i, name in ((32, start, 'START'), (176, target, 'TARGET')):
        text(x, 119, name, 12, '#b8c2d7')
        for a, b in sorted(boards[i]):
            r, c = divmod(a, drift.COLS)
            w, h = (1, 2) if b - a == drift.COLS else (2, 1)
            lines.append(f'<rect x="{x+17*c}" y="{130+17*r}" width="{17*w-2}" '
                         f'height="{17*h-2}" rx="3" fill="#788cad"/>')
    text(430, 143, f'{ways} shortest routes', 28)
    text(430, 173, f'{n} forced pair orders, including indirect ones', 15, '#b8c2d7')
    lines.append('<path d="M32 224H868 M403 246V473" stroke="#364158"/>')
    text(32, 260, 'DIRECT RULES', 16)
    text(430, 260, 'POSSIBLE STEPS', 16)
    for a, b in sorted(covers(before)):
        x, y = points[ids[a]]
        u, v = points[ids[b]]
        length = ((u-x)**2 + (v-y)**2)**0.5
        dx, dy = (u-x)/length, (v-y)/length
        lines.append(f'<path d="M{x+19*dx:.2f} {y+19*dy:.2f} L{u-21*dx:.2f} {v-21*dy:.2f}" '
                     'stroke="#ffbb82" stroke-width="2" marker-end="url(#arrow)"/>')
    for label, (x, y) in points.items():
        circle(x, y, 17, '#384761')
        text(x, y+5, label, 15, anchor='middle')
    for step in range(1, 7):
        text(548 + 54*(step-1), 288, str(step), 13, '#b8c2d7', 'middle')
    for i, (bit, label) in enumerate(ids.items()):
        r, c = divmod(bit.bit_length() - 1, drift.COLS)
        y = 309 + 28*i
        text(430, y+5, f'{label}  {r+1},{c+1}', 14)
        for step in range(1, 7):
            circle(548 + 54*(step-1), y, 7, '#82dec9' if step in ranks[bit] else '#364158')
    text(32, 479, 'Arrows mean “must come before.”', 12, '#b8c2d7')
    text(430, 479, 'Row,column marks the top-left cell of each 2×2 square.', 12, '#b8c2d7')
    hidden = sum(n for (fixed, rules), n in six.items() if not fixed and rules)
    text(32, 515, f'{hidden:,} six-flip pairs have forced pair orders but no fixed step.', 15)
    text(32, 544, f'Pairwise rules recover every shortest route for all {sum(counts.values()):,} pairs.', 15)
    text(32, 569, f'For {sum(repeats.values()):,} of them, a square flips more than once; label each occurrence.',
         14, '#b8c2d7')
    return '\n'.join(lines + ['</svg>', ''])


def demo():
    boards = drift.tilings()
    return draw(boards, *study(boards, drift.graph(boards)))


if __name__ == '__main__':
    print(demo(), end='')
