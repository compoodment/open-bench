#!/usr/bin/env python3
"""Count jointly possible times for the two flips of a repeated square."""
from collections import Counter
from dataclasses import dataclass

import drift


@dataclass
class Repeat:
    start: int
    target: int
    square: int
    timing: Counter
    intervening: int  # bit mask of squares flipped between visits on every route


def repeated_squares(boards, adj):
    labels = {(i, j): min(map(min, boards[i] - boards[j]))
              for i, neighbors in enumerate(adj) for j in neighbors}
    for a in range(len(boards)):
        distance, ways = drift.shortest(adj, a)
        prefixes = {a: ()}
        for b in sorted(range(len(boards)), key=distance.__getitem__)[1:]:
            prev = next(i for i in adj[b] if distance[i] == distance[b] - 1)
            prefixes[b] = prefixes[prev] + (labels[prev, b],)
            if b <= a:
                continue
            # The Flip Queue's census checked that shortest routes share an
            # inventory. One shortest prefix therefore suffices to find repeats.
            repeats = [s for s, n in Counter(prefixes[b]).items() if n > 1]
            if not repeats:
                continue
            _, edges = drift.corridor(adj, a, b)
            for s in repeats:
                counts, common = {a: Counter({(): 1})}, {a: {(): 0}}
                for i, j in edges:
                    flip = labels[i, j]
                    into = counts.setdefault(j, Counter())
                    shared = common.setdefault(j, {})
                    for hits, n in counts[i].items():
                        key = hits + (distance[j],) if flip == s else hits
                        mask = common[i][hits]
                        if len(hits) == 1 and flip != s:
                            mask |= 1 << flip
                        into[key] += n
                        shared[key] = shared.get(key, mask) & mask
                timing = counts[b]
                if sum(timing.values()) != ways[b] or any(len(k) != 2 for k in timing):
                    raise ValueError('expected exactly two occurrences on every shortest route')
                compulsory = (1 << drift.N) - 1
                for mask in common[b].values():
                    compulsory &= mask
                yield Repeat(a, b, s, timing, compulsory)


def ring(s):
    r, c = divmod(s, drift.COLS)
    return {i * drift.COLS + j for i in range(r-1, r+2) for j in range(c-1, c+2)
            if (i, j) != (r, c) and 0 <= i < drift.ROWS-1 and 0 <= j < drift.COLS-1}


def study(boards, adj):
    records = list(repeated_squares(boards, adj))
    summary = Counter(pairs=len({(r.start, r.target) for r in records}), squares=len(records))
    for r in records:
        first, second = map(set, zip(*r.timing))
        summary['mobile'] += len(first) > 1 and len(second) > 1
        summary['ring'] += len(ring(r.square)) == 8 and r.intervening == sum(1 << s for s in ring(r.square))
        summary['nine'] += min(j-i for i, j in r.timing) == 9
        summary['no_holes'] += r.timing.keys() == {(i, j) for i in first for j in second if j-i >= 9}
    featured = max(records, key=lambda r: (len(r.timing), sum(r.timing.values()),
                                            -r.start, -r.target, -r.square))
    return summary, featured


SCALE = ('#35445e', '#306479', '#32868f', '#4ab1a9', '#a2e8cc')


def draw(boards, summary, example):
    a, b, s = example.start, example.target, example.square
    br, bc = divmod(s, drift.COLS)
    timing = example.timing
    first, second = (sorted(steps) for steps in map(set, zip(*timing)))
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="574" '
             'viewBox="0 0 900 574" role="img" aria-labelledby="title desc">',
             '<title id="title">The Encore Square</title>',
             '<desc id="desc">The same domino square flips twice. All eight neighboring squares '
             'must flip in between, and the timing grid counts routes for each pair of steps.</desc>',
             '<style>text{font-family:monospace}</style>',
             '<rect width="900" height="574" fill="#161b28"/>']
    pale, gray, gold = '#f2eee3', '#bac7dc', '#ffbd7f'

    def text(x, y, label, size=14, color=pale, anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                     f'text-anchor="{anchor}">{label}</text>')

    def rect(x, y, w, h, color, radius=4):
        lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>')

    text(32, 54, 'THE ENCORE SQUARE', 38)
    text(32, 83, 'One square flips twice. Its neighbors take the stage in between.', 16, gray)
    for x, idx, label in ((32, a, 'START'), (162, b, 'TARGET')):
        text(x, 115, label, 12, gray)
        for u, v in sorted(boards[idx]):
            r, c = divmod(u, drift.COLS)
            w, h = (1, 2) if v-u == drift.COLS else (2, 1)
            rect(x+15*c, 125+15*r, 15*w-2, 15*h-2, '#8294ab', 2)
        lines.append(f'<rect x="{x+15*bc-1}" y="{124+15*br}" width="30" height="30" '
                     f'rx="3" fill="none" stroke="{gold}" stroke-width="2"/>')
    text(303, 145, f'{sum(timing.values()):,} shortest routes', 28)
    text(303, 172, f'Gold marks the square at row {br+1}, column {bc+1}.', 14, gray)
    lines.append('<path d="M32 208H868 M480 225V457" stroke="#364158"/>')
    text(32, 242, 'WHEN CAN IT FLIP?', 17)
    text(142, 270, 'SECOND FLIP / STEP', 12, gray)
    text(32, 295, 'FIRST / STEP', 12, gray)
    for col, j in enumerate(second):
        text(166+63*col, 295, str(j), 13, gray, 'middle')
    for row, i in enumerate(first):
        y = 304+22*row
        text(109, y+14, str(i), 13, gray, 'end')
        for col, j in enumerate(second):
            x, n = 142+63*col, timing[i, j]
            color = SCALE[sum(n >= cut for cut in (10_000, 100_000, 500_000, 1_000_000))] if n else '#252e41'
            lines.append(f'<g class="timing" data-first="{i}" data-second="{j}" data-routes="{n}">'
                         f'<title>Steps {i} and {j}: {n:,} shortest routes</title>')
            rect(x, y, 48, 18, color)
            if not n:
                text(x+24, y+14, '×', 13, gray, 'middle')
            lines.append('</g>')
    text(514, 242, 'WHAT HAS TO HAPPEN BETWEEN?', 17)
    for r in range(3):
        for c in range(3):
            flip = s + (r-1)*drift.COLS + c-1
            x, y = 514+64*c, 272+59*r
            lines.append(f'<g class="ring" data-square="{flip}">'
                         f'<title>2×2 square at row {br+r}, column {bc+c}</title>')
            rect(x, y, 56, 51, gold if flip == s else '#306479')
            text(x+28, y+31, '2×' if flip == s else f'{br+r},{bc+c}', 16,
                 '#161b28' if flip == s else pale, 'middle')
            lines.append('</g>')
    text(720, 302, 'All eight teal', 14)
    text(720, 325, 'squares flip', 14)
    text(720, 348, 'between the', 14)
    text(720, 371, 'gold visits.', 14)
    text(32, 481, 'Brighter = more routes. × = impossible. Hover a tile for its count.', 14, gray)
    text(32, 517, f'Across {summary["pairs"]} tiling pairs, {summary["squares"]} squares repeat; both steps can move in {summary["mobile"]} cases.', 14)
    text(32, 544, 'For every repeat, the only timing constraint beyond the two step ranges is a gap ≥ 9.', 14)
    return '\n'.join(lines + ['</svg>', ''])


def demo():
    boards = drift.tilings()
    return draw(boards, *study(boards, drift.graph(boards)))


if __name__ == '__main__':
    print(demo(), end='')
