#!/usr/bin/env python3
"""Find and draw a shortest domino route that flips its center three times."""
from collections import Counter, deque
from dataclasses import dataclass

import drift

SIZE = 6
CENTER = 2 * SIZE + 2


@dataclass
class Study:
    boards: tuple
    adj: tuple
    labels: dict
    start: int
    end: int
    witness: tuple
    timings: Counter
    inventory: tuple


def first_triple(boards, adj):
    """BFS across (board, center hits), allowing one flip direction per square.

    At even row+column use horizontal-to-vertical, at odd use the reverse.
    Seed with all possible first center flips: a prefix before the first hit
    can only make a candidate longer. Stop immediately after the third.
    """
    labels, upward, pred = {}, [], {}
    for i, neighbors in enumerate(adj):
        moves = []
        for j in neighbors:
            a, b = min(boards[i] - boards[j])
            labels[i, j] = a
            r, c = divmod(a, SIZE)
            if (b == a + 1) == ((r + c) % 2 == 0):
                moves.append((j, a))
                if a == CENTER:
                    pred[j, 1] = (i, 0)
        upward.append(moves)
    queue = deque(pred)
    while queue:
        i, hits = state = queue.popleft()
        if hits == 3:
            path = [i]
            while state in pred:
                state = pred[state]
                path.append(state[0])
            return tuple(reversed(path)), labels
        for j, square in upward[i]:
            nxt = j, hits + (square == CENTER)
            if nxt not in pred:
                pred[nxt] = state
                queue.append(nxt)
    raise ValueError('no triple visit')


def endpoint_inventory(start, end):
    """Recover net flip counts from the horizontal domino edges, top down.

    An edge's occupancy change equals minus the sum of the net H→V counts
    in the squares just above and below it. The square above the top edge
    contributes zero, so each column of squares can be solved from the rim.
    """
    above = [0] * (SIZE - 1)
    result = []
    for row in range(SIZE - 1):
        for col in range(SIZE - 1):
            a = row * SIZE + col
            edge = (a, a + 1)
            net = (edge in start) - (edge in end) - above[col]
            result.append(net if (row + col) % 2 == 0 else -net)
            above[col] = net
    return tuple(result)


def study():
    boards = drift.tilings(SIZE, SIZE)
    adj = drift.graph(boards, SIZE, SIZE)
    path, labels = first_triple(boards, adj)
    a, b = path[0], path[-1]
    inventory = endpoint_inventory(boards[a], boards[b])
    # The sum of absolute net counts is a lower bound for any path. If
    # attained, every shortest route has exactly this flip inventory.
    if sum(map(abs, inventory)) != len(path) - 1:
        raise ValueError('witness does not attain the endpoint lower bound')
    layers, edges = drift.corridor(adj, a, b)
    step = {node: k for k, layer in enumerate(layers) for node in layer}
    counts = {a: Counter({(): 1})}
    for i, j in edges:
        hit = (step[j],) if labels[i, j] == CENTER else ()
        into = counts.setdefault(j, Counter())
        for times, n in counts[i].items():
            into[times + hit] += n
    return Study(boards, adj, labels, a, b, path, counts[b], inventory)


def draw(result):
    bg, pale, muted, gold, teal = '#151a24', '#f3eddf', '#bdc6d6', '#ffc280', '#73d9c8'
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="515" '
             'viewBox="0 0 900 515" role="img" aria-labelledby="title desc">',
             '<title id="title">Triple Encore</title>',
             '<desc id="desc">The center of a 6 by 6 domino board flips first and last on every '
             'shortest route between these tilings. A histogram shows when its middle flip occurs.</desc>',
             '<style>text{font-family:monospace}</style>',
             f'<rect width="900" height="515" fill="{bg}"/>']

    def text(x, y, label, size=14, ink=pale, anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{ink}" '
                     f'text-anchor="{anchor}">{label}</text>')

    def rect(x, y, w, h, color, radius=3):
        lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>')

    text(32, 54, 'TRIPLE ENCORE', 38)
    text(32, 83, 'First move. Last move. Somewhere in between.', 16, muted)
    for x, idx, label in ((32, result.start, 'START'), (170, result.end, 'TARGET')):
        text(x, 123, label, 13, muted)
        for a, b in sorted(result.boards[idx]):
            r, c = divmod(a, SIZE)
            w, h = (2, 1) if b == a + 1 else (1, 2)
            rect(x + 17*c, 134 + 17*r, 17*w - 2, 17*h - 2, '#8294ab')
        lines.append(f'<rect x="{x+33}" y="167" width="34" height="34" rx="4" '
                     f'fill="none" stroke="{gold}" stroke-width="2"/>')
    text(316, 123, 'FLIPS BY SQUARE', 13, muted)
    for i, n in enumerate(result.inventory):
        r, c = divmod(i, SIZE-1)
        x, y = 316 + 21*c, 134 + 21*r
        rect(x, y, 19, 19, ('#273145', '#35445e', '#306479', gold)[n])
        text(x+9, y+14, n, 12, bg if n == 3 else pale, 'middle')
    text(463, 168, f'{len(result.witness)-1} flips on every shortest route', 20)
    text(463, 199, f'{sum(result.timings.values()):,}', 27, gold)
    text(463, 222, 'shortest routes between these tilings', 14, muted)
    lines.append('<path d="M32 261H868 M32 434H868" stroke="#35445e"/>')
    text(32, 291, 'WHEN DOES THE CENTER FLIP AGAIN?', 17)
    text(868, 291, 'MIDDLE VISIT / STEP', 13, muted, 'end')
    peak = max(result.timings.values())
    for i, ((first, middle, last), count) in enumerate(sorted(result.timings.items())):
        x, h = 42 + i*49, round(114*count/peak)
        lines.append(f'<g class="bar" data-step="{middle}" data-routes="{count}">'
                     f'<title>Steps {first}, {middle}, {last}: {count:,} shortest routes</title>')
        rect(x, 434-h, 32, h, gold if count == peak else teal)
        text(x+16, 455, middle, 13, pale, 'middle')
        lines.append('</g>')
    first, _, last = next(iter(result.timings))
    text(32, 489, f'Gold square: fixed at steps {first} and {last}. Hover any bar for its route count.', 14, muted)
    return '\n'.join(lines + ['</svg>', ''])


if __name__ == '__main__':
    print(draw(study()), end='')
