#!/usr/bin/env python3
"""Count shortest sequences of 2×2 domino flips on a 4×6 board."""

from collections import Counter, defaultdict, deque


ROWS, COLS = 4, 6
N = ROWS * COLS


def domino(a, b):
    return (min(a, b), max(a, b))


def tilings(rows=ROWS, cols=COLS):
    def fill(uncovered, placed):
        if not uncovered:
            yield frozenset(placed)
            return
        a = min(uncovered)
        candidates = [a + cols]
        if a % cols != cols - 1:
            candidates.append(a + 1)
        for b in candidates:
            if b in uncovered:
                yield from fill(uncovered - {a, b}, placed + [domino(a, b)])

    return tuple(fill(set(range(rows * cols)), []))


def graph(boards, rows=ROWS, cols=COLS):
    indexes = {board: i for i, board in enumerate(boards)}
    swaps = []
    for r in range(rows - 1):
        for c in range(cols - 1):
            a = r * cols + c
            b, d = a + 1, a + cols
            e = d + 1
            h, v = frozenset(((a, b), (d, e))), frozenset(((a, d), (b, e)))
            swaps.extend(((h, v), (v, h)))
    return tuple(tuple(indexes[(board - old) | new] for old, new in swaps if old <= board)
                 for board in boards)


def shortest(adj, source):
    distance, ways = [-1] * len(adj), [0] * len(adj)
    distance[source], ways[source] = 0, 1
    queue = deque([source])
    while queue:
        a = queue.popleft()
        for b in adj[a]:
            if distance[b] == -1:
                distance[b] = distance[a] + 1
                queue.append(b)
            if distance[b] == distance[a] + 1:
                ways[b] += ways[a]
    return distance, ways


def census(adj):
    groups = defaultdict(Counter)
    examples = {}
    for a in range(len(adj)):
        distance, ways = shortest(adj, a)
        if -1 in distance:
            raise ValueError('flip graph is disconnected')
        for b in range(a + 1, len(adj)):
            key = distance[b], ways[b]
            groups[key[0]][key[1]] += 1
            examples.setdefault(key, (a, b))
    return groups, examples


def corridor(adj, a, b):
    """Return the layers and forward edges on at least one shortest sequence."""
    da, _ = shortest(adj, a)
    db, _ = shortest(adj, b)
    length = da[b]
    if length < 0:
        raise ValueError('no flip route')
    layers = [[] for _ in range(length + 1)]
    for i, (x, y) in enumerate(zip(da, db)):
        if x >= 0 and y >= 0 and x + y == length:
            layers[x].append(i)
    nodes = set().union(*map(set, layers))
    edges = [(i, j) for layer in layers for i in layer for j in adj[i]
             if j in nodes and da[j] == da[i] + 1]
    return layers, edges


def draw(boards, adj, groups, examples):
    length = 6
    counts = groups[length]
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="604" '
             'viewBox="0 0 940 604" role="img" aria-labelledby="title description">',
             '<title id="title">Domino Drift</title>',
             '<desc id="description">Two pairs of domino tilings are each six flips apart. '
             'One has constrained flips; the other can do its six flips in any order.</desc>',
             '<style>text{font-family:monospace;fill:#e9e9ee}.muted{fill:#b5bacb}</style>',
             '<rect width="940" height="604" fill="#161a26"/>']

    def text(x, y, label, size=14, extra=''):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" {extra}>{label}</text>')

    def board(i, x, y, shared, ink, label):
        text(x, y - 10, label, 12, 'class="muted"')
        for a, b in sorted(boards[i]):
            r, c = divmod(a, COLS)
            w, h = (1, 2) if b - a == COLS else (2, 1)
            fill = '#586477' if (a, b) in shared else ink
            lines.append(f'<rect x="{x+c*19+1}" y="{y+r*19+1}" width="{w*19-2}" '
                         f'height="{h*19-2}" rx="4" fill="{fill}"/>')

    text(32, 54, 'DOMINO DRIFT', 38)
    text(32, 82, 'Same number of flips. Wildly different room to improvise.', 16, 'class="muted"')
    for y, ways, ink, note in (
        (104, min(counts), '#ffc06f', 'The first and last flips are fixed; two ordered chains fit between.'),
        (326, max(counts), '#72ded1', 'Six separate 2×2 blocks: any order works.'),
    ):
        a, b = examples[length, ways]
        layers, edges = corridor(adj, a, b)
        shared = boards[a] & boards[b]
        lines.append(f'<rect x="32" y="{y}" width="876" height="208" rx="12" fill="#202737"/>')
        text(51, y + 34, f'{ways:,} shortest sequences', 23)
        board(a, 51, y + 68, shared, ink, 'START')
        board(b, 191, y + 68, shared, ink, 'TARGET')
        text(51, y + 181, note, 13, 'class="muted"')
        pos = {}
        for step, layer in enumerate(layers):
            x = 376 + step * 82
            text(x, y + 35, str(step), 12, 'class="muted" text-anchor="middle"')
            for k, i in enumerate(layer):
                pos[i] = (x, y + 103 + (2*k-len(layer)+1) * 2.85)
        for i, j in edges:
            x1, y1 = pos[i]
            x2, y2 = pos[j]
            lines.append(f'<line x1="{x1}" y1="{y1:.2f}" x2="{x2}" y2="{y2:.2f}" '
                         f'stroke="{ink}" stroke-opacity="0.28"/>')
        for i, (x, cy) in pos.items():
            lines.append(f'<circle cx="{x}" cy="{cy:.2f}" r="2.4" fill="{ink}"><title>'
                         f'Tiling {i+1}</title></circle>')
    text(32, 560, 'Each dot is a tiling on a shortest route. Each line is a 2×2 flip.', 14)
    total = sum(sum(c.values()) for c in groups.values())
    text(32, 583, f'4×6 board  /  {len(boards):,} tilings  /  {total:,} unordered pairs  /  '
         f'{sum(counts.values()):,} pairs six flips apart', 14, 'class="muted"')
    return '\n'.join(lines + ['</svg>', ''])


def demo():
    boards = tilings()
    adj = graph(boards)
    return draw(boards, adj, *census(adj))


if __name__ == '__main__':
    print(demo(), end='')
