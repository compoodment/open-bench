#!/usr/bin/env python3
"""Print an SVG of two voxel sculptures with the same two orthographic shadows."""
from itertools import product

H = ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#")
A = (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#")


def build(x_shadow, y_shadow, *, fill):
    voxels = set()
    for z, (row_x, row_y) in enumerate(zip(reversed(x_shadow), reversed(y_shadow), strict=True)):
        xs = [i for i, pixel in enumerate(row_x) if pixel == '#']
        ys = [i for i, pixel in enumerate(row_y) if pixel == '#']
        if bool(xs) != bool(ys):
            raise ValueError('a row cannot be lit in only one shadow')
        pairs = product(xs, ys) if fill else (
            (xs[i % len(xs)], ys[i % len(ys)]) for i in range(max(len(xs), len(ys)))
        )
        voxels.update((x, y, z) for x, y in pairs)
    return voxels


# Faces towards the viewer in this oblique projection: +x, +y, +z.
FACES = (
    ((1, 0, 0), '#306877', ((1,0,0), (1,1,0), (1,1,1), (1,0,1))),
    ((0, 1, 0), '#4c959a', ((0,1,0), (1,1,0), (1,1,1), (0,1,1))),
    ((0, 0, 1), '#a0e1cd', ((0,0,1), (1,0,1), (1,1,1), (0,1,1))),
)


def render():
    yield '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 480" role="img" aria-labelledby="title desc">'
    yield '<title id="title">Shadow Type: H and A</title>'
    yield '<desc id="desc">A sparse and a solid arrangement of cubes both project an H along one axis and an A along the other.</desc>'
    yield '<rect width="640" height="480" fill="#152328"/>'
    yield '<g font-family="monospace" fill="#edeee2" text-anchor="middle">'

    def text(x, y, size, label):
        return f'<text x="{x}" y="{y}" font-size="{size}">{label}</text>'

    yield text(320, 39, 26, 'SHADOW TYPE')
    yield text(320, 64, 13, 'TWO SCULPTURES / SAME TWO SHADOWS')
    for cx, letter, rows, color, axis in ((250, 'H', H, '#f6ba72', 'LOOK ALONG Y'), (390, 'A', A, '#c5b4f7', 'LOOK ALONG X')):
        yield f'<g id="shadow-{letter}">'
        for y, row in enumerate(rows):
            for x, pixel in enumerate(row):
                ink = color if pixel == '#' else '#23373e'
                yield f'<rect x="{cx - 35 + 14*x}" y="{87 + 14*y}" width="12" height="12" fill="{ink}"/>'
        yield text(cx, 205, 12, axis)
        yield '</g>'
    yield '<path d="M 35 225 H 605 M 320 243 V 438" stroke="#486269"/>'
    for fill, cx, label in ((False, 160, 'SPARSE'), (True, 480, 'SOLID')):
        voxels = build(H, A, fill=fill)
        yield f'<g id="{label.lower()}" data-cubes="{len(voxels)}" stroke="#152328" stroke-width="0.8" stroke-linejoin="round">'
        for x, y, z in sorted(voxels, key=lambda v: (sum(v), v)):
            for (nx, ny, nz), color, corners in FACES:
                if (x + nx, y + ny, z + nz) in voxels:
                    continue
                points = ' '.join(f'{cx + 15*(x+a-y-b)},{365 + 7*(x+a+y+b) - 16*(z+c)}' for a, b, c in corners)
                yield f'<polygon points="{points}" fill="{color}"/>'
        yield '</g>'
        yield text(cx, 468, 17, f'{label} / {len(voxels)} CUBES')
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
