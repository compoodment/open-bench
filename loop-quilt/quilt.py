#!/usr/bin/env python3
"""Loop Quilt: turn a seeded field of paired quarter-arcs into an SVG."""
import argparse
from collections import defaultdict
import random

COLS, ROWS, TILE = 16, 12, 36


def weave(cols, rows, seed, flip=None, *, flips=()):
    """Flip the selected tiles, given as zero-based (row, column) pairs."""
    flipped = set(flips)
    if flip is not None:
        flipped.add(flip)
    rng = random.Random(seed)
    graph = defaultdict(dict)
    for row in range(rows):
        for col in range(cols):
            x, y = 2 * col, 2 * row
            n, e, s, w = (x+1, y), (x+2, y+1), (x+1, y+2), (x, y+1)
            pairs = (
                ((n, w, (x, y)), (s, e, (x+2, y+2))),
                ((n, e, (x+2, y)), (s, w, (x, y+2))),
            )
            orientation = rng.getrandbits(1) ^ ((row, col) in flipped)
            for a, b, corner in pairs[orientation]:
                graph[a][b] = graph[b][a] = corner
    seen = set()
    threads = []
    # Start from cut ends first; anything still unvisited must be a loop.
    for start in sorted(graph, key=lambda p: (len(graph[p]), p)):
        if start in seen:
            continue
        here, previous = start, None
        arcs = []
        while True:
            seen.add(here)
            onward = next((p for p in graph[here] if p != previous), None)
            if onward is None:
                break
            arcs.append((here, onward, graph[here][onward]))
            if onward == start:
                break
            previous, here = here, onward
        threads.append((arcs[-1][1] == start, arcs))
    return threads


def path_data(arcs):
    radius = TILE // 2
    x, y = arcs[0][0]
    commands = [f'M{x*radius} {y*radius}']
    for (ax, ay), (bx, by), (cx, cy) in arcs:
        sweep = int((ax-cx)*(by-cy) > (ay-cy)*(bx-cx))
        commands.append(f'A{radius} {radius} 0 0 {sweep} {bx*radius} {by*radius}')
    if arcs[-1][1] == arcs[0][0]:
        commands.append('Z')
    return ' '.join(commands)


def render(seed):
    threads = weave(COLS, ROWS, seed)
    loops = [arcs for closed, arcs in threads if closed]
    longest = max(loops, key=len, default=None)
    w, h = COLS*TILE, ROWS*TILE
    label = f'Seed {seed} / {len(loops)} closed loops / {len(longest or [])} arcs in the longest loop'
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w+64} {h+126}" role="img" aria-labelledby="title desc">',
        '<title id="title">Loop Quilt</title>',
        f'<desc id="desc">{label}. The longest loop is drawn in gold.</desc>',
        '<rect width="100%" height="100%" fill="#151d26"/>',
        '<text x="32" y="44" fill="#f3e8d1" font-family="serif" font-size="32">Loop Quilt</text>',
        f'<g transform="translate(32 66)"><rect width="{w}" height="{h}" fill="#1b2631"/>',
    ]
    grid = [f'M{x} 0V{h}' for x in range(0, w+1, TILE)]
    grid += [f'M0 {y}H{w}' for y in range(0, h+1, TILE)]
    svg.append(f'<path d="{" ".join(grid)}" fill="none" stroke="#273440"/>')
    for closed, arcs in sorted(threads, key=lambda t: (t[0], t[1] is longest)):
        color, width = ('#ffc66d', 5) if arcs is longest else (('#73b4ae', 3) if closed else ('#4e6578', 2))
        svg.append(f'<path d="{path_data(arcs)}" fill="none" stroke="{color}" stroke-width="{width}"/>')
    svg += [
        '</g>',
        f'<text x="32" y="{h+101}" fill="#c7d1d9" font-family="monospace" font-size="13">{label}</text>',
        '</svg>',
    ]
    return '\n'.join(svg)


def tile_ports(row, col):
    x, y = 2*col, 2*row
    return {(x+1, y), (x+2, y+1), (x+1, y+2), (x, y+1)}


def render_flip(seed, row, col, *, label_ends=False):
    """Show only the affected threads in color, before and after the flip."""
    w, h = COLS*TILE, ROWS*TILE
    ports = tile_ports(row, col)
    label = f'Seed {seed} / row {row+1}, column {col+1}'
    def touches(arcs):
        return any(a in ports and b in ports for a, b, _ in arcs)

    end_labels = {}
    if label_ends:
        ends = sorted(p for closed, arcs in weave(COLS, ROWS, seed)
                      if not closed and touches(arcs) for p in (arcs[0][0], arcs[-1][1]))
        end_labels = dict(zip(ends, 'ABCD'))
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2*w+96} {h+178}" role="img" aria-labelledby="title desc">',
        '<title id="title">Loop Quilt: One Tile Flip</title>',
        f'<desc id="desc">{label}. Before and after views with the flipped tile boxed and its threads highlighted.</desc>',
        '<rect width="100%" height="100%" fill="#151d26"/>',
        '<text x="32" y="45" fill="#f3e8d1" font-family="serif" font-size="32">Loop Quilt: One Tile Flip</text>',
        f'<text x="32" y="73" fill="#c7d1d9" font-family="monospace" font-size="14">{label}</text>',
    ]
    grid = [f'M{x} 0V{h}' for x in range(0, w+1, TILE)]
    grid += [f'M0 {y}H{w}' for y in range(0, h+1, TILE)]
    for title, left, flip in [('Before', 32, None), ('After', w+64, (row, col))]:
        affected = []
        threads = weave(COLS, ROWS, seed, flip)
        heading = f'{title} · {sum(closed for closed, _ in threads)} closed loops' if label_ends else title
        svg += [
            f'<text x="{left}" y="{99 if label_ends else 108}" fill="#f3e8d1" font-family="serif" font-size="21">{heading}</text>',
            f'<g id="{title.lower()}" transform="translate({left} 120)">',
            f'<rect width="{w}" height="{h}" fill="#1b2631"/>',
            f'<path d="{" ".join(grid)}" fill="none" stroke="#273440"/>',
        ]
        for closed, arcs in threads:
            if touches(arcs):
                affected.append((closed, arcs))
            else:
                svg.append(f'<path d="{path_data(arcs)}" fill="none" stroke="#405362" stroke-width="2"/>')
        svg.append(f'<rect x="{col*TILE}" y="{row*TILE}" width="{TILE}" height="{TILE}" fill="#536270" stroke="#fff2cf" stroke-width="2"/>')
        caption = []
        markers = []
        for (closed, arcs), color in zip(affected, ('#ffc66d', '#85e3d0')):
            kind = 'Loop' if closed else 'Open thread'
            if label_ends and not closed:
                ends = (arcs[0][0], arcs[-1][1])
                kind = '–'.join(end_labels[p] for p in ends)
                for x, y in ends:
                    px, py = x*TILE//2, y*TILE//2
                    dx = -10 if px == 0 else 10 if px == w else 0
                    dy = -11 if py == 0 else 11 if py == h else 0
                    markers += [
                        f'<circle cx="{px}" cy="{py}" r="4" fill="{color}"/>',
                        f'<text x="{px+dx}" y="{py+dy+4}" text-anchor="middle" font-family="monospace" font-size="12" fill="{color}">{end_labels[x, y]}</text>',
                    ]
            svg.append(f'<path d="{path_data(arcs)}" fill="none" stroke="{color}" stroke-width="5"/>')
            caption.append(f'<tspan fill="{color}">{kind}: {len(arcs)} arcs</tspan>')
        svg.extend(markers)
        svg += [
            '</g>',
            f'<text x="{left}" y="{h+151}" fill="#c7d1d9" font-family="monospace" font-size="15">{" / ".join(caption)}</text>',
        ]
    return '\n'.join(svg + ['</svg>'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed', type=int, nargs='?', default=97)
    parser.add_argument('--flip', type=int, nargs=2, metavar=('ROW', 'COL'),
                        help='compare one tile flip (one-based row and column)')
    parser.add_argument('--ends', action='store_true', help='label the affected border endpoints in both panels')
    args = parser.parse_args()
    if args.flip is None:
        if args.ends:
            parser.error('--ends requires --flip')
        print(render(args.seed))
    else:
        row, col = args.flip
        if not (1 <= row <= ROWS and 1 <= col <= COLS):
            parser.error(f'--flip needs a row from 1 to {ROWS} and a column from 1 to {COLS}')
        print(render_flip(args.seed, row-1, col-1, label_ends=args.ends))


if __name__ == '__main__':
    main()
