#!/usr/bin/env python3
"""Four snapshots of the seed-97 pair that restores the count, not the loop."""
from quilt import COLS, ROWS, TILE, path_data, tile_ports, weave

SEED = 97
A, B = (0, 5), (1, 5)
OPEN, CLOSED = '#85e3d0', '#ffc66d'


def render():
    ports = [tile_ports(*tile) for tile in (A, B)]
    panels = []
    points = []
    for name, heading, flips in [('original', 'Original', ()), ('a', 'Flip A', (A,)),
                                 ('b', 'Flip B', (B,)), ('both', 'Flip both', (A, B))]:
        threads = []
        count = 0
        for closed, arcs in weave(COLS, ROWS, SEED, flips=flips):
            affected = any(a in p and b in p for a, b, _ in arcs for p in ports)
            threads.append((affected, closed, arcs))
            count += closed
            if affected:
                points.extend(point for arc in arcs for point in arc)
        panels.append((name, heading, flips, threads, count))

    # Same crop and scale in every panel, with room around all highlighted arcs.
    radius = TILE // 2
    left, top = [min(p[i] for p in points)*radius - 18 for i in range(2)]
    right, bottom = [max(p[i] for p in points)*radius + 18 for i in range(2)]
    w, h = right-left, bottom-top
    stride_x, stride_y = w+28, h+76
    width, height = 2*stride_x+28, 2*stride_y+123
    grid = [f'M{x} 0V{ROWS*TILE}' for x in range(0, (COLS+1)*TILE, TILE)]
    grid += [f'M0 {y}H{COLS*TILE}' for y in range(0, (ROWS+1)*TILE, TILE)]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Loop Quilt: The Loop That Came Back Smaller</title>',
        '<desc id="desc">Four views of seed 97. Either flip absorbs an eight-arc loop into an open thread. Both flips together make a new four-arc loop, restoring the original loop count.</desc>',
        '<rect width="100%" height="100%" fill="#151d26"/>',
        '<text x="28" y="44" fill="#f3e8d1" font-family="serif" font-size="31">The Loop That Came Back Smaller</text>',
        '<g font-family="monospace" font-size="13" fill="#c7d1d9">',
        '<text x="28" y="72">Seed 97 / A: row 1, column 6 / B: row 2, column 6</text>',
        '<text x="28" y="92">Solid boxes are flipped; dashed boxes are unchanged. Views are cropped.</text>',
    ]
    for i, (name, heading, flips, threads, count) in enumerate(panels):
        x, y = 28 + i%2*stride_x, 108 + i//2*stride_y
        out += [
            f'<g id="{name}" transform="translate({x} {y})">',
            f'<text y="21" font-size="16" fill="#f3e8d1">{heading} / {count} closed loops in whole quilt</text>',
            f'<svg y="32" width="{w}" height="{h}" viewBox="{left} {top} {w} {h}" overflow="hidden">',
            f'<rect x="{left}" y="{top}" width="{w}" height="{h}" fill="#18212b"/>',
            f'<rect width="{COLS*TILE}" height="{ROWS*TILE}" fill="#1e2c38"/>',
            f'<path d="{" ".join(grid)}" fill="none" stroke="#33434f"/>',
        ]
        captions = []
        for affected, closed, arcs in sorted(threads, key=lambda t: (t[0], t[1])):
            color = (CLOSED if closed else OPEN) if affected else '#425462'
            weight = 4 if affected else 1.5
            out.append(f'<path d="{path_data(arcs)}" fill="none" stroke="{color}" stroke-width="{weight}"/>')
            if affected:
                kind = 'Gold loop' if closed else 'Teal thread'
                captions.append(f'<tspan fill="{color}">{kind}: {len(arcs)} arcs</tspan>')
        for label, tile in zip('AB', (A, B)):
            row, col = tile
            gx, gy = col*TILE, row*TILE
            dash = '' if tile in flips else ' stroke-dasharray="3 3"'
            out += [
                f'<rect x="{gx+3}" y="{gy+3}" width="{TILE-6}" height="{TILE-6}" fill="none" stroke="#fff2cf" stroke-width="1.5"{dash}/>',
                f'<text x="{gx+TILE//2}" y="{gy+TILE//2+4}" text-anchor="middle" fill="#fff2cf" paint-order="stroke" stroke="#18212b" stroke-width="3">{label}</text>',
            ]
        out += ['</svg>', f'<text y="{h+54}">{" / ".join(captions)}</text>', '</g>']
    out += [f'<text x="28" y="{height-20}">Same two border ends in all four views. The gold loop moves and shrinks.</text>', '</g>', '</svg>']
    return '\n'.join(out)


if __name__ == '__main__':
    print(render())
