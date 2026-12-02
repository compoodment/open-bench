"""Look for shortcuts that disappear when any one of three doors is closed."""
from collections import Counter
from functools import lru_cache
from itertools import combinations

from door import EDGES, WIDTH, GOLD, PAPER, SOFT, TEAL, line, route, text, trees
from two_doors import add_door, maze
from whole_maze import PAIRS, distances


@lru_cache(maxsize=1)
def survey():
    """Histogram of largest trip gains, plus the count seen in optimal triples."""
    histogram = Counter()
    optimal_count = 0
    witness, witness_rank = None, (0, False)
    for tree in trees():
        base = distances(tree)
        walls = tuple(e for e in EDGES if e not in tree)
        singles = {a: add_door(base, *a) for a in walls}
        doubles = {(a, b): add_door(singles[a], *b) for a, b in combinations(walls, 2)}
        records = []
        for triple in combinations(walls, 3):
            a, b, c = triple
            ab, ac, bc = (doubles[pair] for pair in combinations(triple, 2))
            full = add_door(ab, *c)
            cost = sum(full[i][j] for i, j in PAIRS)
            gain, trip = max((min(ab[i][j], ac[i][j], bc[i][j]) - full[i][j], (i, j))
                             for i, j in PAIRS)
            records.append((cost, gain, triple, trip))
        best_cost = min(r[0] for r in records)
        histogram[max(r[1] for r in records)] += 1
        optimal_count += any(cost == best_cost and gain > 0 for cost, gain, _, _ in records)
        for cost, gain, triple, trip in records:
            rank = (gain, cost == best_cost)
            if gain > 0 and rank > witness_rank:
                witness, witness_rank = (tree, triple, trip), rank
    return histogram, optimal_count, witness


def panel(x, y, tree, opened, trip, key):
    yield from maze(x, y, tree, {e: f'{key}-door-{i}' for i, e in enumerate(opened)}, GOLD)

    def center(v):
        return x + (v % WIDTH)*60 + 30, y + (v // WIDTH)*60 + 30

    path = route(tree + opened, trip)
    for k, (u, v) in enumerate(zip(path, path[1:])):
        cross = tuple(sorted((u, v))) in opened
        dash = ' stroke-dasharray="5 5"' if cross else ''
        yield line(*center(u), *center(v), GOLD if cross else TEAL, 4,
                   f'id="{key}-step-{k}" stroke-linecap="round"{dash}')
    for v, label in zip(trip, ('S', 'F')):
        cx, cy = center(v)
        yield f'<circle cx="{cx}" cy="{cy}" r="12" fill="{TEAL}"/>'
        yield text(cx, cy+5, label, 14, PAPER, 'middle')


def render():
    histogram, optimal_count, (tree, triple, trip) = survey()
    total = sum(histogram.values())
    any_count = total - histogram[0]
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="660" height="714" viewBox="0 0 660 714" role="img" aria-labelledby="title desc">'
    yield '<title id="title">The Third Door</title>'
    panels = [(f'Leave door {letter} closed', tuple(e for e in triple if e != door))
              for letter, door in zip('ABC', triple)] + [('Open all three', triple)]
    lengths = [len(route(tree + opened, trip)) - 1 for _, opened in panels]
    yield (f'<desc id="desc">The same start and finish in four versions of a maze. '
           f'Closing A, B, or C gives trips of {lengths[0]}, {lengths[1]}, or {lengths[2]} steps. '
           f'Opening all three shortens the trip to {lengths[3]} steps.</desc>')
    yield f'<rect width="660" height="714" fill="{PAPER}"/>'
    yield '<g font-family="system-ui, sans-serif">'
    yield text(36, 36, 'OPEN BENCH / MAZE STUDY', 13, TEAL)
    yield text(36, 82, 'The Third Door', 38)
    yield text(36, 115, 'Close any one of these three doors and the shortcut disappears.', 18, SOFT)
    for k, ((label, opened), length) in enumerate(zip(panels, lengths)):
        x, y = 36 + (k % 2)*348, 168 + (k // 2)*242
        yield text(x, y-15, f'{label} · {length} steps', 17, TEAL if k == 3 else SOFT)
        yield from panel(x, y, tree, opened, trip, f'p{k}')
        for (u, v), letter in zip(triple, 'ABC'):
            cx = x + 30 + 30*(u % WIDTH + v % WIDTH)
            cy = y + 30 + 30*(u // WIDTH + v // WIDTH)
            # Keep labels off the route and offset them along the wall.
            dx, dy = (13, -13) if v-u == 1 else (-14, 17)
            yield text(cx+dx, cy+dy, letter, 13, GOLD, 'middle')
    peak = min(lengths[:3]) - lengths[3]
    yield text(36, 626, f'This trip gains {peak} steps over its best two-door route, the survey maximum.', 17)
    yield text(36, 650, f'{any_count:,} of {total:,} mazes have a shortcut that needs three doors; {histogram[peak]} gain {peak} steps.', 15, SOFT)
    yield text(36, 674, f'In {optimal_count:,} mazes, a triple that saves the most overall has such a shortcut.', 15, SOFT)
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
