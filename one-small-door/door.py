"""One Small Door: enumerate perfect 3×4 mazes and draw a shortcut."""

from collections import Counter
from itertools import combinations

WIDTH, HEIGHT = 4, 3
CELLS = tuple(range(WIDTH * HEIGHT))
EDGES = tuple((v, v + step) for v in CELLS for step, fits in (
    (1, v % WIDTH < WIDTH - 1), (WIDTH, v // WIDTH < HEIGHT - 1)) if fits)
RIM, MIDDLE = (1, 2), (5, 6)


def route(tree, door):
    """Return the unique route in a tree, or None if the endpoints are apart."""
    neighbors = [[] for _ in CELLS]
    for a, b in tree:
        neighbors[a].append(b)
        neighbors[b].append(a)
    start, end = door
    paths = [(start,)]
    seen = {start}
    for path in paths:
        if path[-1] == end:
            return path
        for v in neighbors[path[-1]]:
            if v not in seen:
                seen.add(v)
                paths.append(path + (v,))
    return None


def trees():
    """Eleven open walls on twelve cells; reject any that close a cycle."""
    for edges in combinations(EDGES, len(CELLS) - 1):
        root = list(CELLS)
        for a, b in edges:
            while root[a] != a:
                a = root[a]
            while root[b] != b:
                b = root[b]
            if a == b:
                break
            root[a] = b
        else:
            yield edges


def census():
    """Condition on the nominated wall being closed, separately for each wall."""
    counts = {door: Counter() for door in (RIM, MIDDLE)}
    total, longest, example = 0, (), ()
    for tree in trees():
        total += 1
        for door, histogram in counts.items():
            if door in tree:
                continue
            path = route(tree, door)
            histogram[len(path) - 1] += 1
            if door == MIDDLE and len(path) > len(longest):
                longest, example = path, tree
    return total, counts, example, longest


PAPER, INK, SOFT, WALL = '#101b26', '#f0eee3', '#a8bbca', '#5d7487'
GOLD, TEAL, LILAC = '#ffcb75', '#62dbc4', '#b6a5ff'


def text(x, y, value, size=16, fill=INK, anchor='start'):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}">{value}</text>')


def line(x1, y1, x2, y2, color, width, extra=''):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="{width}" {extra}/>')


def maze(x, y, tree, path, opened):
    unit = 56

    def center(v):
        return x + (v % WIDTH) * unit + unit // 2, y + (v // WIDTH) * unit + unit // 2

    yield f'<rect x="{x}" y="{y}" width="224" height="168" fill="#182835" stroke="{WALL}" stroke-width="3"/>'
    for a, b in EDGES:
        if (a, b) in tree:
            continue
        cx, cy = center(a)
        half = unit // 2
        if (a, b) == MIDDLE and opened:
            yield line(cx + half, cy - half, cx + half, cy - 13, WALL, 3)
            yield line(cx + half, cy + 13, cx + half, cy + half, WALL, 3)
        elif b - a == 1:
            yield line(cx + half, cy - half, cx + half, cy + half, WALL, 3)
        else:
            yield line(cx - half, cy + half, cx + half, cy + half, WALL, 3)
    if opened:
        yield line(*center(MIDDLE[0]), *center(MIDDLE[1]), TEAL, 4, 'id="shortcut"')
    else:
        points = ' '.join(f'{cx},{cy}' for cx, cy in map(center, path))
        yield (f'<polyline id="detour" points="{points}" fill="none" stroke="{TEAL}" '
               'stroke-width="4" stroke-linejoin="round"/>')
        cx, cy = center(MIDDLE[0])
        yield line(cx + unit // 2, cy - 13, cx + unit // 2, cy + 13, GOLD, 6, 'id="closed-door"')
    for v in MIDDLE:
        cx, cy = center(v)
        yield f'<circle cx="{cx}" cy="{cy}" r="7" fill="{INK}"/>'


def render():
    total, counts, tree, path = census()
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="638" viewBox="0 0 720 638" role="img" aria-labelledby="title desc">'
    yield '<title id="title">One Small Door</title>'
    yield (f'<desc id="desc">The same maze twice. Opening one wall cuts the detour from '
           f'{len(path) - 1} steps to one. Bars compare detours for two walls across {total:,} mazes.</desc>')
    yield f'<rect width="720" height="638" fill="{PAPER}"/>'
    yield '<g font-family="system-ui, sans-serif">'
    yield text(38, 40, 'OPEN BENCH / MAZE STUDY', 13, TEAL)
    yield text(38, 86, 'One Small Door', 38)
    yield text(38, 115, 'Two neighboring cells. One wall. A very long way around.', 17, SOFT)
    yield text(70, 159, f'Closed / {len(path) - 1} steps', 19, GOLD)
    yield text(426, 159, 'Open / 1 step', 19, TEAL)
    yield from maze(70, 176, tree, path, False)
    yield from maze(426, 176, tree, path, True)
    yield text(360, 270, '→', 32, SOFT, 'middle')
    yield text(38, 392, 'How long is the way around?', 24)
    yield text(38, 421, f'All {total:,} perfect mazes on this grid; only count a maze if that wall is closed.', 15, SOFT)
    yield text(38, 454, f'Rim wall · {sum(counts[RIM].values()):,} mazes', 15, LILAC)
    yield text(342, 454, f'Middle wall · {sum(counts[MIDDLE].values()):,} mazes', 15, GOLD)
    base, height = 562, 87  # common scale: 0–60 percent
    yield line(94, base, 682, base, WALL, 1)
    for tick in (30, 60):
        y = base - height * tick / 60
        yield line(94, y, 682, y, WALL, 1, 'opacity=".5"')
        yield text(84, y + 5, f'{tick}%', 12, SOFT, 'end')
    for i, steps in enumerate(sorted(set(counts[RIM]) | set(counts[MIDDLE]))):
        cx = 152 + i * 118
        yield text(cx, 584, str(steps), 15, INK, 'middle')
        for door, label, color, shift in ((RIM, 'rim', LILAC, -25), (MIDDLE, 'middle', GOLD, 2)):
            n, denominator = counts[door][steps], sum(counts[door].values())
            h = height * (n / denominator) / .60
            yield (f'<rect id="{label}-{steps}" x="{cx + shift}" y="{base - h:.3f}" '
                   f'width="23" height="{h:.3f}" fill="{color}">'
                   f'<title>{label}, {steps} steps: {n} of {denominator} ({n / denominator:.1%})</title></rect>')
    yield text(388, 611, 'Steps between the two cells with the wall closed', 14, SOFT, 'middle')
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
