"""Compare a shortcut's local detour with its savings over all cell pairs."""
from collections import Counter
from itertools import combinations

from door import CELLS, EDGES, WIDTH, GOLD, INK, LILAC, PAPER, SOFT, TEAL, WALL, line, text, trees

PAIRS = tuple(combinations(CELLS, 2))


def distances(tree):
    neighbors = [[] for _ in CELLS]
    for a, b in tree:
        neighbors[a].append(b)
        neighbors[b].append(a)
    rows = []
    for start in CELLS:
        row = [-1] * len(CELLS)
        row[start] = 0
        queue = [start]
        for a in queue:
            for b in neighbors[a]:
                if row[b] < 0:
                    row[b] = row[a] + 1
                    queue.append(b)
        rows.append(row)
    return rows


def scores(tree):
    d = distances(tree)
    result = {}
    for a, b in EDGES:
        if (a, b) in tree:
            continue
        # A shortest path can use the new edge at most once, in either direction.
        reductions = [d[i][j] - min(d[i][j], d[i][a] + 1 + d[b][j],
                                    d[i][b] + 1 + d[a][j]) for i, j in PAIRS]
        result[a, b] = d[a][b], sum(reductions), sum(n > 0 for n in reductions)
    return result


def census():
    counts = Counter()
    example = None
    max_loss = -1
    for tree in trees():
        options = scores(tree)
        longest = max(d for d, _, _ in options.values())
        best = max(s for _, s, _ in options.values())
        leaders = [wall for wall, (d, _, _) in options.items() if d == longest]
        loss = best - max(options[wall][1] for wall in leaders)
        counts[loss] += 1
        if loss > max_loss:
            max_loss, example = loss, (tree, options)
    return counts, example


def render():
    counts, (tree, options) = census()
    longest = max(d for d, _, _ in options.values())
    best = max(s for _, s, _ in options.values())
    leaders = [wall for wall, (d, _, _) in options.items() if d == longest]
    winners = [wall for wall, (_, s, _) in options.items() if s == best]
    ids = {wall: chr(65 + i) for i, wall in enumerate(options)}
    missed = sum(counts.values()) - counts[0]
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="470" viewBox="0 0 760 470" role="img" aria-labelledby="title desc">'
    yield '<title id="title">The Neighborhood Door</title>'
    yield '<desc id="desc">Six possible new doors in one maze. Compare the detour at each wall with the total savings across all cell pairs.</desc>'
    yield f'<rect width="760" height="470" fill="{PAPER}"/>'
    yield '<g font-family="system-ui, sans-serif">'
    yield text(34, 36, 'OPEN BENCH / MAZE STUDY', 13, TEAL)
    yield text(34, 82, 'The Neighborhood Door', 38)
    yield text(34, 114, 'The biggest detour isn’t always the best shortcut.', 19, SOFT)
    x, y, unit = 34, 166, 68
    yield f'<rect x="{x}" y="{y}" width="272" height="204" fill="#182835" stroke="{WALL}" stroke-width="3"/>'
    for a, b in EDGES:
        if (a, b) in tree:
            continue
        left, top = x + a % WIDTH * unit, y + a // WIDTH * unit
        if b - a == 1:
            cx, cy = left + unit, top + unit // 2
            points = cx, top, cx, top + unit
        else:
            cx, cy = left + unit // 2, top + unit
            points = left, cy, left + unit, cy
        yield line(*points, WALL, 3)
        color = GOLD if (a, b) in leaders else TEAL if (a, b) in winners else LILAC
        yield f'<circle id="wall-{ids[a,b]}" cx="{cx}" cy="{cy}" r="12" fill="{color}"/>'
        yield text(cx, cy + 5, ids[a,b], 14, PAPER, 'middle')
    yield text(342, 160, 'Wall', 14, SOFT)
    yield text(435, 160, 'Detour', 14, SOFT, 'end')
    yield text(480, 160, 'Total steps saved', 14, SOFT)
    yield text(726, 160, 'Pairs helped', 14, SOFT, 'end')
    for i, (wall, (detour, saving, helped)) in enumerate(options.items()):
        cy = 190 + i * 32
        color = GOLD if wall in leaders else TEAL if wall in winners else LILAC
        name = ids[wall]
        yield text(354, cy + 5, name, 16, color, 'middle')
        yield text(435, cy + 5, str(detour), 16, INK, 'end')
        yield (f'<rect id="saving-{name}" x="480" y="{cy-7}" width="{128*saving/best:.3f}" '
               f'height="14" fill="{color}"><title>{name}: {saving} steps saved across {helped} pairs</title></rect>')
        yield text(648, cy + 5, str(saving), 16, INK, 'end')
        yield text(726, cy + 5, str(helped), 16, INK, 'end')
    yield text(34, 406, 'Gold: longest detour', 15, GOLD)
    yield text(232, 406, 'Teal: most steps saved across all 66 unordered pairs', 15, TEAL)
    yield text(34, 441, f'In {missed:,} of {sum(counts.values()):,} mazes, no longest-detour door is best overall.', 16, INK)
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
