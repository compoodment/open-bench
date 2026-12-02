"""Can opening the best single door first miss the best pair?"""
from collections import Counter
from itertools import combinations

from door import CELLS, EDGES, WIDTH, GOLD, INK, PAPER, SOFT, TEAL, WALL, line, text, trees
from whole_maze import PAIRS, distances


def add_door(d, a, b):
    # A shortest path either avoids the new edge or crosses it once.
    return [[min(d[i][j], d[i][a]+1+d[b][j], d[i][b]+1+d[a][j])
             for j in CELLS] for i in CELLS]


def choices(tree):
    d = distances(tree)
    closed = [wall for wall in EDGES if wall not in tree]
    base = sum(d[i][j] for i, j in PAIRS)

    def saving(later):
        return base - sum(later[i][j] for i, j in PAIRS)

    first = {wall: add_door(d, *wall) for wall in closed}
    singles = {wall: saving(after) for wall, after in first.items()}
    doubles = {(a, b): saving(add_door(first[a], *b))
               for a, b in combinations(closed, 2)}
    return singles, doubles


def leaders(singles, doubles):
    first = [wall for wall, value in singles.items() if value == max(singles.values())]
    followups = {wall: max(value for pair, value in doubles.items() if wall in pair)
                 for wall in first}
    return followups, max(doubles.values())


def census():
    losses, fragile = Counter(), 0
    largest, example = -1, None
    for tree in trees():
        singles, doubles = choices(tree)
        followups, best = leaders(singles, doubles)
        loss = best - max(followups.values())
        losses[loss] += 1
        fragile += not loss and min(followups.values()) < best
        if loss > largest:
            largest, example = loss, (tree, singles, doubles)
    return losses, fragile, example


def maze(x, y, tree, opened, color):
    unit = 60
    yield f'<rect x="{x}" y="{y}" width="240" height="180" fill="#182835" stroke="{WALL}" stroke-width="3"/>'
    for a, b in EDGES:
        if (a, b) in tree:
            continue
        left, top = x + a % WIDTH * unit, y + a // WIDTH * unit
        if b - a == 1:
            cx, cy = left + unit, top + unit // 2
            dx, dy = 0, 1
        else:
            cx, cy = left + unit // 2, top + unit
            dx, dy = 1, 0
        if (a, b) in opened:
            yield line(cx-30*dx, cy-30*dy, cx-12*dx, cy-12*dy, WALL, 3)
            yield line(cx+12*dx, cy+12*dy, cx+30*dx, cy+30*dy, WALL, 3)
            suffix = f'id="{opened[a,b]}" stroke-linecap="round"'
            yield line(cx-9*dy, cy-9*dx, cx+9*dy, cy+9*dx, color, 6, suffix)
        else:
            yield line(cx-30*dx, cy-30*dy, cx+30*dx, cy+30*dy, WALL, 3)


def render():
    losses, fragile, (tree, singles, doubles) = census()
    followups, best = leaders(singles, doubles)
    first = max(followups, key=followups.get)
    greedy = next(pair for pair, value in doubles.items() if first in pair and value == followups[first])
    optimal = max(doubles, key=doubles.get)
    misses, total = sum(v for k, v in losses.items() if k), sum(losses.values())
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="660" height="493" viewBox="0 0 660 493" role="img" aria-labelledby="title desc">'
    yield '<title id="title">The Two-Door Trap</title>'
    yield (f'<desc id="desc">The same maze with two different pairs of doors. Starting with the best single door saves '
           f'{doubles[greedy]} steps at best; choosing both together saves {best} steps.</desc>')
    yield f'<rect width="660" height="493" fill="{PAPER}"/>'
    yield '<g font-family="system-ui, sans-serif">'
    yield text(36, 36, 'OPEN BENCH / MAZE STUDY', 13, TEAL)
    yield text(36, 82, 'The Two-Door Trap', 38)
    yield text(36, 115, 'The best door on its own can be the wrong place to start.', 18, SOFT)
    for x, label, pair, prefix, color in ((36, 'Best single door first', greedy, 'greedy', GOLD),
                                          (384, 'Best pair overall', optimal, 'optimal', TEAL)):
        yield text(x, 162, label, 19, color)
        yield from maze(x, 178, tree, {wall: f'{prefix}-{i}' for i, wall in enumerate(pair)}, color)
        yield text(x, 395, f'{doubles[pair]} steps saved', 25, color)
        values = (singles[first], doubles[pair]-singles[first]) if prefix == 'greedy' else tuple(singles[w] for w in pair)
        yield text(x, 420, f'{values[0]} first + {values[1]} more' if prefix == 'greedy'
                   else f'These doors save {values[0]} and {values[1]} alone.', 15, SOFT)
    yield text(36, 453, f'In {misses:,} of {total:,} mazes ({misses/total:.1%}), no best single door belongs to a best pair.', 15, INK)
    yield text(36, 475, f'In another {fragile:,}, some tied first choices miss while others succeed.', 15, SOFT)
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
