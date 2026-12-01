#!/usr/bin/env python3
"""Print a plate of six-cube twins that fool on/off shadows, but not counts."""
from collections import Counter

from five_shadows import pixels
from shadow_twins import BG, PALE, DIM, MINT, GOLD, DARK, text


def twins():
    shared = {(0, 0, 0), (1, 2, 0), (2, 1, 0), (0, 1, 1), (1, 0, 1)}
    return shared | {(0, 1, 0)}, shared | {(1, 0, 0)}


def square(x, y, size, ink, u, v, title):
    return (f'<rect x="{x}" y="{y}" width="{size-3}" height="{size-3}" rx="2" fill="{ink}" '
            f'data-u="{u}" data-v="{v}"><title>{title}</title></rect>')


def render():
    a, b = twins()
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="515" viewBox="0 0 760 515" role="img" aria-labelledby="title desc">'
    yield '<title id="title">Shadow Type: One Cube Moves</title>'
    yield '<desc id="desc">Two six-cube arrangements differ by one cube on the lower floor. All five on/off shadows match, but counting cubes on the lower x equals zero ray reveals the move.</desc>'
    yield f'<rect width="760" height="515" fill="{BG}"/>'
    yield '<g font-family="monospace" text-anchor="middle">'
    yield text(380, 43, 'ONE CUBE MOVES', 29)
    yield text(380, 71, 'SIX CUBES EACH / FIVE IDENTICAL ON-OFF SHADOWS', color=DIM)
    for name, solid, center in (('A', a, 200), ('B', b, 560)):
        yield text(center, 110, f'TWIN {name}', 17)
        for z, cx in ((0, center-62), (1, center+62)):
            yield f'<g id="{name}-floor-{z}">'
            yield text(cx, 135, ('LOWER' if z == 0 else 'UPPER'), 12, DIM)
            for x in range(3):
                for y in range(3):
                    cube = (x, y, z)
                    ink = MINT if cube in a & b else GOLD if cube in solid else DARK
                    status = {MINT: 'shared cube', GOLD: 'moved cube', DARK: 'empty'}[ink]
                    yield square(cx-36+x*25, 147+(2-y)*25, 25, ink, x, y, f'{cube}: {status}')
            yield '</g>'
    yield text(380, 248, 'GOLD MOVES ON THE LOWER FLOOR. THE UPPER FLOOR COVERS BOTH SPOTS.', 12, DIM)
    yield '<path d="M 45 271 H 715 M 45 411 H 715" stroke="#486269"/>'
    specs = (('x', 0, 2, 2), ('y', 0, 2, 2), ('TOP', 0, 2, 3), ('x + y', 0, 4, 2), ('x − y', -2, 2, 2))
    for i, (cx, (label, lo, hi, rows)) in enumerate(zip((82, 226, 370, 514, 658), specs)):
        yield f'<g id="view-{i}">'
        yield text(cx, 304, label, 15)
        counts_a = Counter(pixels(v)[i] for v in a)
        counts_b = Counter(pixels(v)[i] for v in b)
        for u in range(lo, hi+1):
            for v in range(rows):
                ca, cb = counts_a[u, v], counts_b[u, v]
                x = cx - (hi-lo+1)*11 + (u-lo)*22
                y = 317 + (rows-1-v)*22
                yield square(x, y, 22, MINT if ca else DARK, u, v,
                             f'({u}, {v}): A={ca}, B={cb}')
                if ca != cb:
                    yield f'<circle cx="{x+9.5}" cy="{y+9.5}" r="4" fill="{BG}" pointer-events="none"/>'
        yield '</g>'
    yield text(380, 447, 'COUNT THE CUBES AND THE TRICK BREAKS.', 16, PALE)
    yield text(380, 474, 'Dots mark rays that stay lit but change count. Hover for both counts.', 12, DIM)
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
