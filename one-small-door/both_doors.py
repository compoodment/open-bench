"""Find routes that get strictly shorter only when both new doors open."""
from collections import Counter
from itertools import combinations

from door import EDGES, WIDTH, GOLD, INK, PAPER, SOFT, TEAL, line, route, text, trees
from two_doors import add_door, maze
from whole_maze import PAIRS, distances

EXAMPLE = ((0, 1), (0, 4), (1, 2), (1, 5), (2, 3), (4, 8), (5, 6),
           (6, 7), (8, 9), (9, 10), (10, 11))
A, B = (2, 6), (6, 10)
TRIP = (3, 11)


def extra_routes(da, db, dab):
    """For each trip, compare both doors against its better single door."""
    return {(i, j): min(da[i][j], db[i][j]) - dab[i][j] for i, j in PAIRS
            if dab[i][j] < min(da[i][j], db[i][j])}


def census():
    """Count mazes by whether all, some, or none of their best pairs do this."""
    outcomes = Counter()
    for tree in trees():
        d = distances(tree)
        singles = {e: add_door(d, *e) for e in EDGES if e not in tree}
        best, flags = float('inf'), set()
        for a, b in combinations(singles, 2):
            dab = add_door(singles[a], *b)
            cost = sum(dab[i][j] for i, j in PAIRS)
            if cost < best:
                best, flags = cost, set()
            if cost == best:
                flags.add(bool(extra_routes(singles[a], singles[b], dab)))
        outcomes[{frozenset({True}): 'every', frozenset({False, True}): 'some',
                  frozenset({False}): 'none'}[frozenset(flags)]] += 1
    return outcomes


def panel(x, y, opened, path, key):
    yield from maze(x, y, EXAMPLE, {e: f'{key}-door-{i}' for i, e in enumerate(opened)}, GOLD)

    def center(v):
        return x + (v % WIDTH)*60 + 30, y + (v // WIDTH)*60 + 30

    for k, (u, v) in enumerate(zip(path, path[1:])):
        cross = tuple(sorted((u, v))) in opened
        dash = ' stroke-dasharray="5 5"' if cross else ''
        yield line(*center(u), *center(v), GOLD if cross else TEAL, 4,
                   f'id="{key}-step-{k}" stroke-linecap="round"{dash}')
    for v, label in zip(TRIP, ('S', 'F')):
        cx, cy = center(v)
        yield f'<circle cx="{cx}" cy="{cy}" r="12" fill="{TEAL}"/>'
        yield text(cx, cy+5, label, 14, PAPER, 'middle')


def render():
    d = distances(EXAMPLE)
    da, db = add_door(d, *A), add_door(d, *B)
    dab = add_door(da, *B)
    extras = extra_routes(da, db, dab)
    bonus = sum(extras.values())
    total = sum(d[i][j] - dab[i][j] for i, j in PAIRS)
    counts = census()
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="660" height="500" viewBox="0 0 660 500" role="img" aria-labelledby="title desc">'
    yield '<title id="title">It Takes Both Doors</title>'
    yield ('<desc id="desc">The same start and finish in two versions of a maze. '
           'The better single door gives a six-step trip; opening both gives four steps. '
           'The four-step route passes through both new doors.</desc>')
    yield f'<rect width="660" height="500" fill="{PAPER}"/>'
    yield '<g font-family="system-ui, sans-serif">'
    yield text(36, 36, 'OPEN BENCH / MAZE STUDY', 13, TEAL)
    yield text(36, 82, 'It Takes Both Doors', 38)
    yield text(36, 115, 'Some shortcuts don’t exist until the second door opens.', 18, SOFT)
    for x, opened, label, key in ((36, (B,), 'Better door alone', 'single'),
                                  (384, (A, B), 'Both doors open', 'double')):
        path = route(EXAMPLE + opened, TRIP)
        yield text(x, 159, label, 19, TEAL)
        yield from panel(x, 175, opened, path, key)
        yield text(x, 384, f'{len(path)-1} steps from S to F', 22, INK)
    yield text(36, 412, 'Gold marks a new door. With neither door open, this trip takes 8 steps.', 15, SOFT)
    yield text(36, 450, f'{len(extras)} trips need both doors for their shortest route: {bonus} of the {total} steps saved.', 15, INK)
    yield text(36, 478, f'In {counts["every"]:,} mazes every best pair does this; in {counts["some"]:,}, only some do.', 15, SOFT)
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
