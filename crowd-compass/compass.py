"""One instruction for an entire maze. Run with --stats or emit an SVG."""

import argparse
from collections import Counter, deque
from itertools import combinations

CELLS = range(9)
DIRECTIONS = "NESW"
STEPS = ((0, -1), (1, 0), (0, 1), (-1, 0))
EDGES = tuple((i, j) for i in CELLS for j in CELLS if i < j
              and abs(i % 3 - j % 3) + abs(i // 3 - j // 3) == 1)


def neighbors(edges):
    graph = [set() for _ in CELLS]
    for a, b in edges:
        graph[a].add(b)
        graph[b].add(a)
    return graph


def distances(graph, start):
    seen = {start: 0}
    todo = deque([start])
    while todo:
        a = todo.popleft()
        for b in graph[a] - seen.keys():
            seen[b] = seen[a] + 1
            todo.append(b)
    return seen


def mazes():
    for edges in combinations(EDGES, 8):
        graph = neighbors(edges)
        if len(distances(graph, 0)) == 9:
            yield edges, max(max(distances(graph, cell).values()) for cell in CELLS)


def controls(edges):
    graph = neighbors(edges)
    return {letter: tuple(next((j for j in graph[i]
                                if (j % 3 - i % 3, j // 3 - i // 3) == (dx, dy)), i)
                          for i in CELLS)
            for letter, (dx, dy) in zip(DIRECTIONS, STEPS)}


def rally(edges):
    """Breadth-first search over sets of possible positions, not individual cells."""
    moves = controls(edges)
    start = frozenset(CELLS)
    todo = deque([(start, '')])
    visited = {start}
    while todo:
        crowd, word = todo.popleft()
        if len(crowd) == 1:
            return word
        for letter, move in moves.items():
            after = frozenset(move[i] for i in crowd)
            if after not in visited:
                visited.add(after)
                todo.append((after, word + letter))
    return None


def trace(edges, word):
    moves = controls(edges)
    crowd = set(CELLS)
    yield crowd
    for letter in word:
        crowd = {moves[letter][i] for i in crowd}
        yield crowd


def survey():
    rows = []
    for edges, diameter in mazes():
        word = rally(edges)
        if word is None:
            raise ValueError(f'No rally word for {edges}')
        rows.append((diameter, len(word), edges, word))
    return rows


def examples(rows):
    groups = {d: [r for r in rows if r[0] == d] for d in sorted({r[0] for r in rows})}
    bounds = [(min(group), max(group)) for group in groups.values()]
    return max(bounds, key=lambda pair: pair[1][1] - pair[0][1])


def plate(examples):
    fast, slow = examples
    step = 86
    width = max(850, 44 + step * (slow[1] + 1))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="448" viewBox="0 0 {width} 448" role="img" aria-labelledby="title desc">',
           '<title id="title">Crowd Compass</title>',
           '<desc id="desc">Two mazes with the same diameter. The dots show every possible location after each shared direction command.</desc>',
           '<rect width="100%" height="100%" fill="#161824"/>',
           '<g fill="#f0e9d8" font-family="sans-serif">',
           '<text x="24" y="46" font-size="34" font-weight="bold">Crowd Compass</text>',
           f'<text x="25" y="75" font-size="16">Same longest walk: {fast[0]} steps. Different shortest instructions to gather the whole maze.</text>']
    for row, y, color in [(fast, 150, '#75e2c5'), (slow, 286, '#ffb673')]:
        _, length, edges, word = row
        out.append(f'<text x="25" y="{y - 30}" font-size="20" fill="{color}">Shortest rally: {length} commands</text>')
        for k, crowd in enumerate(trace(edges, word)):
            x = 25 + step * k
            out.append(f'<rect x="{x}" y="{y}" width="60" height="60" fill="#282c3a" stroke="#9b9cad" stroke-width="2"/>')
            for a, b in EDGES:
                if (a, b) in edges:
                    continue
                cx, cy = x + 20 * (a % 3), y + 20 * (a // 3)
                if b == a + 1:
                    coords = cx + 20, cy, cx + 20, cy + 20
                else:
                    coords = cx, cy + 20, cx + 20, cy + 20
                x1, y1, x2, y2 = coords
                out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#9b9cad" stroke-width="2"/>')
            for i in sorted(crowd):
                out.append(f'<circle cx="{x + 10 + 20 * (i % 3)}" cy="{y + 10 + 20 * (i // 3)}" r="5" fill="{color}"/>')
            label = word[k - 1] if k else 'start'
            out.append(f'<text x="{x + 30}" y="{y + 81}" text-anchor="middle" font-size="13">{label}</text>')
            count = '1 spot' if len(crowd) == 1 else f'{len(crowd)} spots'
            out.append(f'<text x="{x + 30}" y="{y + 100}" text-anchor="middle" font-size="12" fill="{color}">{count}</text>')
    out += ['<text x="25" y="426" font-size="14">A wall stops that walker only. Walkers that meet stay together; one dot may stand for many.</text>', '</g>', '</svg>']
    return '\n'.join(out) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stats', action='store_true', help='print exhaustive counts instead of the plate')
    args = parser.parse_args()
    rows = survey()
    pair = examples(rows)
    if args.stats:
        print(f'{len(rows)} perfect 3 × 3 mazes (rotations and reflections counted separately)')
        for diameter in sorted({row[0] for row in rows}):
            counts = Counter(length for d, length, _, _ in rows if d == diameter)
            print(f'longest walk {diameter}: shortest rally length → maze count: {dict(sorted(counts.items()))}')
        for diameter, length, edges, word in pair:
            print(f'longest walk {diameter}; shortest rally {length}: {word}, crowd sizes '
                  f'{[len(crowd) for crowd in trace(edges, word)]}')
    else:
        print(plate(pair), end='')


if __name__ == '__main__':
    main()
