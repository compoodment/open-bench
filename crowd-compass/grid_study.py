"""See when a fixed compass priority sends a greedy crowd in circles."""

import argparse
from collections import Counter, deque
from itertools import combinations, permutations

from compass import DIRECTIONS, STEPS


def walls(width, height):
    return tuple((i, j) for i in range(width * height)
                 for j in (i + 1, i + width)
                 if j < width * height and (j == i + width or j % width))


def mazes(width, height):
    size = width * height
    for edges in combinations(walls(width, height), size - 1):
        parent = list(range(size))

        def root(i):
            while i != parent[i]:
                i = parent[i]
            return i

        for a, b in edges:
            a, b = root(a), root(b)
            if a == b:
                break
            parent[b] = a
        else:
            yield edges


def controls(width, height, edges):
    edges = set(edges)
    moves = {}
    for letter, (dx, dy) in zip(DIRECTIONS, STEPS):
        move = []
        for i in range(width * height):
            x, y = i % width + dx, i // width + dy
            j = y * width + x
            allowed = (0 <= x < width and 0 <= y < height
                       and (min(i, j), max(i, j)) in edges)
            move.append(j if allowed else i)
        moves[letter] = tuple(move)
    return moves


def options(moves, state):
    return {letter: frozenset(move[i] for i in state)
            for letter, move in moves.items()}


def search(moves, greedy=False, exhaust=False):
    """Find a shortest rally and, if requested, exhaust the reachable graph."""
    start = frozenset(range(len(next(iter(moves.values())))))
    todo = deque([start])
    seen = {start: ''}
    shortest = None
    while todo:
        state = todo.popleft()
        if len(state) == 1:
            if shortest is None:
                shortest = seen[state]
            if not exhaust:
                break
        for letter, target in (greedy_options(moves, state).items() if greedy
                               else options(moves, state).items()):
            if target not in seen:
                seen[target] = seen[state] + letter
                todo.append(target)
    return shortest, seen


def greedy_options(moves, state):
    after = options(moves, state)
    best = min(map(len, after.values()))
    return {letter: target for letter, target in after.items() if len(target) == best}


def doomed_states(moves, states):
    """Reachable greedy states with no greedy path to any singleton."""
    previous = {state: set() for state in states}
    for state in states:
        for target in greedy_options(moves, state).values():
            previous[target].add(state)
    good = {state for state in states if len(state) == 1}
    todo = deque(good)
    while todo:
        for state in previous[todo.popleft()] - good:
            good.add(state)
            todo.append(state)
    return states.keys() - good


WIDTH, HEIGHT = 4, 3
EXAMPLE = ((0, 1), (1, 5), (2, 6), (3, 7), (4, 5), (4, 8),
           (5, 6), (6, 7), (6, 10), (8, 9), (10, 11))
PRIORITIES = tuple(permutations(DIRECTIONS))


def moving_graph(moves, states):
    return {state: {letter: target for letter, target in greedy_options(moves, state).items()
                    if target != state}
            for state in states}


def fixed_priority(graph, start, order):
    """Return the prefix and repeating suffix; an empty suffix means success."""
    state, word, visited = start, '', {}
    while len(state) > 1 and state not in visited:
        visited[state] = len(word)
        candidates = graph[state]
        if not candidates:
            raise ValueError('Non-singleton has no moving greedy command')
        letter = next(letter for letter in order if letter in candidates)
        word += letter
        state = candidates[letter]
    cut = visited.get(state, len(word))
    return word[:cut], word[cut:]


def survey():
    """Count mazes by how many of the 24 moving-only priorities cycle."""
    counts = Counter()
    start = frozenset(range(WIDTH * HEIGHT))
    for edges in mazes(WIDTH, HEIGHT):
        moves = controls(WIDTH, HEIGHT, edges)
        rally, states = search(moves, greedy=True, exhaust=True)
        if rally is None or doomed_states(moves, states):
            raise ValueError(f'Found a genuine greedy trap: {edges}')
        graph = moving_graph(moves, states)
        counts[sum(bool(fixed_priority(graph, start, order)[1])
                   for order in PRIORITIES)] += 1
    return counts


def walk(moves, state, word):
    yield state
    for letter in word:
        state = options(moves, state)[letter]
        yield state


def board(edges, state, x, y, tile, color):
    yield f'<rect x="{x}" y="{y}" width="{4*tile}" height="{3*tile}" fill="#2a3048" stroke="#abaac1" stroke-width="2"/>'
    for a, b in walls(WIDTH, HEIGHT):
        if (a, b) not in edges:
            cx, cy = x + a % WIDTH * tile, y + a // WIDTH * tile
            line = f'M{cx+tile} {cy}v{tile}' if b == a + 1 else f'M{cx} {cy+tile}h{tile}'
            yield f'<path d="{line}" stroke="#abaac1" stroke-width="2"/>'
    for i in sorted(state):
        cx, cy = x + (i % WIDTH + .5) * tile, y + (i // WIDTH + .5) * tile
        yield f'<circle cx="{cx}" cy="{cy}" r="{tile*.23:g}" fill="{color}"/>'


def plate(counts):
    moves = controls(WIDTH, HEIGHT, EXAMPLE)
    start = frozenset(range(WIDTH * HEIGHT))
    _, states = search(moves, greedy=True, exhaust=True)
    prefix, loop = fixed_priority(moving_graph(moves, states), start, 'ENWS')
    a, b, _ = tuple(walk(moves, tuple(walk(moves, start, prefix))[-1], loop))
    escape = 'NNESEE'
    mint, amber = '#83ead0', '#ffbb77'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="526" viewBox="0 0 920 526" role="img" aria-labelledby="title desc">',
           '<title id="title">The Compass Loop</title>',
           '<desc id="desc">Five groups bounce between two positions under a fixed priority. Choosing North instead of East breaks the loop without breaking the greedy rule.</desc>',
           '<rect width="920" height="526" fill="#191d30"/>',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#ffbb77"/></marker></defs>',
           '<g fill="#f2eadc" font-family="sans-serif">',
           '<text x="30" y="54" font-size="38" font-weight="bold">The Compass Loop</text>',
           '<text x="32" y="82" font-size="17">A fixed tie-break can keep a greedy crowd pacing, even if it never stands still.</text>',
           '<text x="32" y="123" font-size="16" fill="#ffbb77">PRIORITY: EAST, NORTH, WEST, SOUTH · SKIP MOVES THAT LEAVE THE SET UNCHANGED</text>']
    for state, x, label in [(a, 160, f'After {prefix}'), (b, 590, f'After {prefix}{loop[0]}')]:
        out.extend(board(EXAMPLE, state, x, 155, 32, amber))
        out.append(f'<text x="{x+64}" y="275" font-size="15" text-anchor="middle">{label} · {len(state)} groups</text>')
    out.extend(['<path d="M306 178H574" stroke="#ffbb77" stroke-width="2" marker-end="url(#arrow)"/>',
                '<path d="M574 230H306" stroke="#ffbb77" stroke-width="2" marker-end="url(#arrow)"/>',
                '<text x="440" y="168" text-anchor="middle" font-size="14">WEST</text>',
                '<text x="440" y="220" text-anchor="middle" font-size="14">EAST</text>',
                '<path d="M32 299H888" stroke="#575970"/>',
                '<text x="32" y="330" fill="#83ead0" font-size="16">THE WAY OUT · FROM ENW, CHOOSE NORTH INSTEAD OF EAST</text>'])
    for i, state in enumerate(walk(moves, b, escape)):
        x = 33 + 124 * i
        out.extend(board(EXAMPLE, state, x, 350, 20, mint))
        cmd = escape[i-1] if i else 'ENW'
        out.append(f'<text x="{x+40}" y="431" text-anchor="middle" font-size="14">{cmd} · {len(state)}</text>')
    out.extend([
        f'<text x="32" y="475" font-size="15">All 24 fixed priorities cycle in {counts[24]:,} of {sum(counts.values()):,} perfect 3 × 4 mazes. In {counts[0]}, all 24 succeed.</text>',
        '<text x="32" y="500" font-size="15">With flexible ties, every maze has a greedy rally. Both East and North leave five groups at ENW.</text>',
        '</g>', '</svg>'])
    return '\n'.join(out) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stats', action='store_true', help='print the priority census rather than SVG')
    args = parser.parse_args()
    counts = survey()
    if args.stats:
        for failures, mazes_count in sorted(counts.items()):
            print(f'{failures:2}/24 priorities cycle: {mazes_count:4} mazes')
    else:
        print(plate(counts), end='')


if __name__ == '__main__':
    main()
