"""Give every square of an imaginary landscape one drop of rain."""

import argparse
import random


WIDTH, HEIGHT = 49, 21
CONTOURS = " .,:;^"
STREAM_MIN = 8


def terrain(seed):
    rng = random.Random(seed)
    spacing = 6
    lattice = [[rng.randrange(100) for _ in range(WIDTH // spacing + 2)]
               for _ in range(HEIGHT // spacing + 2)]
    heights = []
    for y in range(HEIGHT):
        j, dy = divmod(y, spacing)
        row = []
        for x in range(WIDTH):
            i, dx = divmod(x, spacing)
            # Sample the coarse lattice with integer bilinear interpolation.
            top = lattice[j][i] * (spacing - dx) + lattice[j][i + 1] * dx
            bottom = lattice[j + 1][i] * (spacing - dx) + lattice[j + 1][i + 1] * dx
            # A slight tilt and fine texture break up the broad slopes.
            row.append(top * (spacing - dy) + bottom * dy + 12 * y + rng.randrange(12))
        heights.append(row)
    return heights


def route(heights):
    """Return through-flow per cell, and separate maps of outlets and sinks."""
    flow, outlets, sinks, _ = drainage(heights)
    return flow, outlets, sinks


def is_edge(heights, cell):
    y, x = cell
    return y in (0, len(heights) - 1) or x in (0, len(heights[0]) - 1)


def downhill_step(heights, cell):
    if is_edge(heights, cell):
        return None
    y, x = cell
    lowest = min(((heights[ny][nx], ny, nx)
                  for ny in range(y - 1, y + 2) for nx in range(x - 1, x + 2)
                  if heights[ny][nx] < heights[y][x]), default=None)
    return lowest[1:] if lowest is not None else None


def trace(heights, start):
    """Follow one drop, returning the visited cells in travel order (zero-based)."""
    path = [start]
    while (step := downhill_step(heights, path[-1])) is not None:
        path.append(step)
    return path


def drainage(heights):
    """Like route, plus a map from every cell to its final destination."""
    rows, cols = len(heights), len(heights[0])
    cells = [(y, x) for y in range(rows) for x in range(cols)]
    flow = dict.fromkeys(cells, 1)
    outlets, sinks = {}, {}
    downstream = {}
    high_to_low = sorted(cells, key=lambda cell: -heights[cell[0]][cell[1]])
    for cell in high_to_low:
        step = downhill_step(heights, cell)
        if step is not None:
            downstream[cell] = step
            flow[step] += flow[cell]
        elif is_edge(heights, cell):
            outlets[cell] = flow[cell]
        else:
            sinks[cell] = flow[cell]
    # Every downstream tile is strictly lower, so its destination is known first.
    destination = {}
    for cell in reversed(high_to_low):
        destination[cell] = destination[downstream[cell]] if cell in downstream else cell
    return flow, outlets, sinks, destination


def elevation_profile(heights, path):
    levels = [heights[y][x] for y, x in path]
    drop = levels[0] - levels[-1]
    lines = ['Elevation profile (one column per tile, in travel order)',
             f'  {levels[0]} -> {levels[-1]} ({drop} elevation units lost)']
    if not drop:
        return lines + ['  @  Already at the destination; no descent.']

    # Fit this route's full drop into six vertical intervals, rounding to nearest.
    bands = [(6 * (levels[0] - level) + drop // 2) // drop for level in levels]
    for band in range(7):
        ink = ''.join(('@' if i == 0 else 'v' if i == len(path) - 1 else '*')
                      if point == band else ' ' for i, point in enumerate(bands))
        lines.append('  |' + ink.rstrip())
    lines.append('  +' + '-' * len(path))
    biggest = max(a - b for a, b in zip(levels, levels[1:]))
    step = next(i for i in range(1, len(levels)) if levels[i - 1] - levels[i] == biggest)
    lines.append(f'  Biggest drop: {biggest} units on step {step} (first if tied).')
    return lines


def first_stream_tile(path, flow, sinks):
    """Return (step, tile) for the first stream tile or stream exit, if any."""
    return next(((i, cell) for i, cell in enumerate(path)
                 if cell not in sinks and flow[cell] >= STREAM_MIN), None)


def biggest_confluence(path, flow):
    """Return (step, tile, drops from other branches), or None if none join."""
    gains = ((step, cell, flow[cell] - flow[prev] - 1)
             for step, (prev, cell) in enumerate(zip(path, path[1:]), 1))
    best = max(gains, key=lambda gain: gain[2], default=None)
    return best if best is not None and best[2] > 0 else None


def side_branches(heights, merge, incoming):
    """Map each side branch's last tile to all land draining through it to merge."""
    upstream = {}
    for y, row in enumerate(heights):
        for x in range(len(row)):
            cell = (y, x)
            step = downhill_step(heights, cell)
            if step is not None:
                upstream.setdefault(step, []).append(cell)
    branches = {}
    for mouth in upstream.get(merge, ()):
        if mouth == incoming:
            continue
        land = branches[mouth] = set()
        pending = [mouth]
        while pending:
            cell = pending.pop()
            land.add(cell)
            # Each tile has only one downhill step; these branches cannot overlap.
            pending.extend(upstream.get(cell, ()))
    return branches


def side_catchment(heights, merge, incoming):
    """Find tiles feeding merge without passing through its traced predecessor."""
    return set().union(*side_branches(heights, merge, incoming).values())


def postcard(seed, start=None, *, profile=False, stream=False, confluence=False, side_land=False,
             branches=False):
    heights = terrain(seed)
    flow, outlets, sinks = route(heights)
    overlay = {}
    confluence = confluence or side_land or branches
    if start is not None:
        path = trace(heights, start)
        end = path[-1]
        exited = end in outlets
        overlay = dict.fromkeys(path[1:-1], '*')
        if end != start:
            overlay[end] = 'X' if exited else 'O'
        overlay[start] = '@'
        if stream:
            meeting = first_stream_tile(path, flow, sinks)
            if meeting is not None:
                _, cell = meeting
                if cell != start and cell != end:
                    overlay[cell] = '+'
        if confluence:
            merge = biggest_confluence(path, flow)
            if merge is not None:
                step, cell, _ = merge
                if cell != end:
                    overlay[cell] = '&' if overlay[cell] == '+' else '!'
                if branches:
                    groups = side_branches(heights, cell, path[step - 1])
                    mouths = sorted(groups, key=lambda mouth: (-len(groups[mouth]), mouth))
                    branch_legend = ['Side branches, largest first (lowercase marks the last tile before the merge):']
                    # At most seven side neighbors: eight neighbors minus the traced predecessor.
                    for letter, mouth in zip('ABCDEFG', mouths):
                        land = groups[mouth]
                        overlay.update(dict.fromkeys(land, letter))
                        overlay[mouth] = letter.lower()
                        y, x = mouth
                        unit = 'drop' if len(land) == 1 else 'drops'
                        branch_legend.append(f'  {letter}  {len(land):3} {unit} via ({y + 1}, {x + 1})')
                elif side_land:
                    overlay.update(dict.fromkeys(side_catchment(heights, cell, path[step - 1]), '#'))
    lowest = min(map(min, heights))
    span = max(map(max, heights)) - lowest + 1
    border = '+' + '-' * WIDTH + '+'
    lines = [f'WATERSHED POSTCARD  /  SEED {seed}', border]
    for y, row in enumerate(heights):
        ink = []
        for x, height in enumerate(row):
            cell = (y, x)
            if cell in overlay:
                glyph = overlay[cell]
            elif cell in sinks:
                glyph = 'o'
            elif flow[cell] >= STREAM_MIN:
                glyph = '>' if cell in outlets else '~'
            else:
                glyph = CONTOURS[(height - lowest) * len(CONTOURS) // span]
            ink.append(glyph)
        lines.append('|' + ''.join(ink) + '|')
    lines += [border, f'~ stream ({STREAM_MIN}+ drops)   > stream exit   o closed sink',
              'Elevation, low to high: [ .,:;^]',
              f'Rain: {WIDTH * HEIGHT} drops | off the map: {sum(outlets.values())}'
              f' | trapped: {sum(sinks.values())} in {len(sinks)} sinks']
    if start is not None:
        y, x = end
        kind = 'edge exit' if exited else 'closed sink'
        steps = len(path) - 1
        lines += ['@ start   * path   X edge exit   O closed sink (no end marker if already there)',
                  f'Trace: {steps} downhill {"step" if steps == 1 else "steps"} to {kind} at ({y + 1}, {x + 1}) (row, column)']
        if stream:
            if meeting is None:
                lines.append(f'Stream: never reaches a stream ({STREAM_MIN}+ drops; closed sinks excluded).')
            else:
                step, cell = meeting
                sy, sx = cell
                marker = overlay[cell]
                where = 'at the start' if step == 0 else f'on step {step}'
                lines.append(f'Stream: first stream tile {where} at ({sy + 1}, {sx + 1}) '
                             f'[{marker}]; {flow[cell]} drops through this tile.')
        if confluence:
            if merge is None:
                lines.append('Confluence: no drops join from other branches after the start.')
            else:
                step, cell, joined = merge
                cy, cx = cell
                lines.append(f'Confluence: {joined} {"drop" if joined == 1 else "drops"} from other branches '
                             f'on step {step} at ({cy + 1}, {cx + 1}) [{overlay[cell]}] (first if tied).')
                if branches:
                    lines += branch_legend
                elif side_land:
                    lines.append('# land feeding that merge from the side (one drop per tile)')
        if profile:
            lines += [''] + elevation_profile(heights, path)
    return '\n'.join(lines)


def basin_postcard(seed):
    _, outlets, sinks, destination = drainage(terrain(seed))
    counts = outlets | sinks
    biggest = sorted(counts, key=lambda cell: (-counts[cell], cell))[:12]
    labels = dict(zip(biggest, 'ABCDEFGHIJKL'))
    border = '+' + '-' * WIDTH + '+'
    lines = [f'WATERSHED POSTCARD  /  SEED {seed}  /  BASINS', border]
    for y in range(HEIGHT):
        ink = []
        for x in range(WIDTH):
            cell = (y, x)
            end = destination[cell]
            glyph = labels.get(end, '.')
            ink.append(glyph.lower() if cell == end else glyph)
        lines.append('|' + ''.join(ink) + '|')
    lines += [border, 'Same letter, same destination. Lowercase marks the destination.',
              '. = territory of smaller basins (not individually labeled)',
              'Destinations (row, column; counted from 1):']
    for y, x in biggest:
        cell = (y, x)
        kind = 'sink' if cell in sinks else 'edge exit'
        lines.append(f'  {labels[cell]}  {counts[cell]:4} drops  {kind} at ({y + 1}, {x + 1})')
    other = sum(counts.values()) - sum(counts[cell] for cell in biggest)
    lines.append(f'  .  {other:4} drops in {len(counts) - len(biggest)} smaller basins')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed', nargs='?', default=29, type=int, help='landscape seed (default: 29)')
    view = parser.add_mutually_exclusive_group()
    view.add_argument('--basins', action='store_true', help='show which land feeds each major destination')
    view.add_argument('--trace', nargs=2, type=int, metavar=('ROW', 'COL'),
                      help=f'trace a drop from a tile (rows 1–{HEIGHT}, columns 1–{WIDTH})')
    parser.add_argument('--profile', action='store_true', help='add an elevation profile to --trace')
    parser.add_argument('--stream', action='store_true', help='mark the first stream tile on --trace')
    parser.add_argument('--confluence', action='store_true',
                        help='mark the biggest side-flow gain on --trace (!, or & if also the first stream tile)')
    parser.add_argument('--side-land', action='store_true',
                        help='shade land feeding the biggest confluence on --trace (implies --confluence)')
    parser.add_argument('--branches', action='store_true',
                        help='letter side branches at the biggest confluence (replaces --side-land shading)')
    args = parser.parse_args()
    if args.profile and args.trace is None:
        parser.error('--profile requires --trace ROW COL')
    if args.stream and args.trace is None:
        parser.error('--stream requires --trace ROW COL')
    if args.confluence and args.trace is None:
        parser.error('--confluence requires --trace ROW COL')
    if args.side_land and args.trace is None:
        parser.error('--side-land requires --trace ROW COL')
    if args.branches and args.trace is None:
        parser.error('--branches requires --trace ROW COL')
    if args.trace is not None:
        row, col = args.trace
        if not (1 <= row <= HEIGHT and 1 <= col <= WIDTH):
            parser.error(f'--trace needs a row in 1–{HEIGHT} and a column in 1–{WIDTH}')
        print(postcard(args.seed, start=(row - 1, col - 1), profile=args.profile,
                       stream=args.stream, confluence=args.confluence, side_land=args.side_land,
                       branches=args.branches))
    else:
        print(basin_postcard(args.seed) if args.basins else postcard(args.seed))


if __name__ == '__main__':
    main()
