"""One door: save steps across the maze, or shorten its longest walk?"""
from collections import Counter
from functools import lru_cache

from door import EDGES, WIDTH, GOLD, PAPER, SOFT, TEAL, route, text, trees
from two_doors import add_door, maze
from whole_maze import PAIRS, distances


def measures(rows):
    return sum(rows[a][b] for a, b in PAIRS), max(rows[a][b] for a, b in PAIRS)


def options(tree, base):
    return {wall: measures(add_door(base, *wall)) for wall in EDGES if wall not in tree}


def leaders(choices):
    # Break ties in favor of the other goal, then in grid order.
    total = min(choices, key=lambda w: choices[w])
    longest = min(choices, key=lambda w: choices[w][::-1])
    return total, longest


@lru_cache(maxsize=1)
def survey():
    bins, witness, rank = Counter(), None, (0, 0)
    for tree in trees():
        base = distances(tree)
        choices = options(tree, base)
        total, longest = leaders(choices)
        a, b = choices[total], choices[longest]
        worst_tie = max(walk for steps, walk in choices.values() if steps == a[0])
        best_gap, worst_gap = a[1] - b[1], worst_tie - b[1]
        bins[best_gap, worst_gap] += 1
        tradeoff = best_gap, b[0] - a[0]
        if best_gap and tradeoff > rank:
            rank, witness = tradeoff, (tree, total, longest)
    return bins, witness


def panel(x, y, tree, wall, baseline, color, label, key):
    after = distances(tree + (wall,))
    total, longest = measures(after)
    trip = next((a, b) for a, b in PAIRS if after[a][b] == longest)
    path = route(tree + (wall,), trip)

    def center(v):
        return x + (v % WIDTH)*60 + 30, y + (v // WIDTH)*60 + 30

    yield text(x, y-16, label, 22, color)
    yield from maze(x, y, tree, {wall: f'{key}-door'}, color)
    points = ' '.join(f'{cx},{cy}' for cx, cy in map(center, path))
    yield (f'<polyline id="{key}-walk" points="{points}" fill="none" stroke="{color}" '
           f'stroke-width="4" stroke-linejoin="round"><title>One longest walk, '
           f'{longest} steps</title></polyline>')
    for i, v in enumerate(trip):
        cx, cy = center(v)
        yield f'<circle id="{key}-end-{i}" cx="{cx}" cy="{cy}" r="7" fill="{color}"/>'
    yield text(x, y+220, f'{baseline-total} steps saved in total', 19)
    yield text(x, y+250, f'{longest} steps on the longest walk', 17, color)


def render():
    counts, (tree, total, longest) = survey()
    baseline, old_longest = measures(distances(tree))
    population = sum(counts.values())
    conflict = sum(n for (lo, _), n in counts.items() if lo)
    tie = sum(n for (lo, hi), n in counts.items() if not lo and hi)
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="546" viewBox="0 0 720 546" role="img" aria-labelledby="title desc">'
    yield '<title id="title">The Long Walk</title>'
    yield ('<desc id="desc">The same maze with two different doors open. The left door saves the most '
           'steps across all cell pairs; the right door makes the longest shortest path as short as possible. '
           'Each panel traces one of its longest shortest paths.</desc>')
    yield f'<rect width="720" height="546" fill="{PAPER}"/>'
    yield '<g font-family="system-ui, sans-serif">'
    yield text(38, 36, 'OPEN BENCH / MAZE STUDY', 13, TEAL)
    yield text(38, 82, 'The Long Walk', 38)
    yield text(38, 116, 'One door. Two ways to make the maze smaller.', 20, SOFT)
    yield text(38, 145, 'For each pair of cells, take the shortest route.', 15, SOFT)
    yield text(38, 168, f'Before either door opens, the longest of those routes takes {old_longest} steps.', 15, SOFT)
    yield from panel(38, 204, tree, total, baseline, GOLD, 'Save the most steps', 'total')
    yield from panel(382, 204, tree, longest, baseline, TEAL, 'Shorten the longest walk', 'longest')
    yield text(38, 493, f'In {conflict:,} of {population:,} mazes, no one door is best at both.', 17)
    yield text(38, 520, f'In {tie:,} more, some doors tied for total savings miss the shortest longest walk.', 15, SOFT)
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
