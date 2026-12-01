#!/usr/bin/env python3
"""Print the smallest disjoint twins that match on/off but not ray counts."""
from collections import Counter

from binary_twins import square
from five_shadows import pixels
from shadow_twins import BG, PALE, DIM, MINT, GOLD, DARK, text, twins as count_twins


def twins():
    a, b = count_twins()
    extra_a = {(1, 1, 0), (2, 2, 1)}
    extra_b = {(2, 2, 0), (1, 1, 1)}
    return a | extra_a, b | extra_b, extra_a | extra_b


def render():
    a, b, extras = twins()
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="500" viewBox="0 0 760 500" role="img" aria-labelledby="title desc">'
    yield '<title id="title">Shadow Type: No Shared Cubes</title>'
    yield '<desc id="desc">Two ten-cube sculptures swap their floors. They have no shared positions and cast the same five binary shadows. The four ringed cubes change ray counts but not which rays are lit.</desc>'
    yield f'<rect width="760" height="500" fill="{BG}"/>'
    yield '<g text-anchor="middle" font-family="monospace">'
    yield text(380, 44, 'NO SHARED CUBES', 29)
    yield text(380, 72, 'TEN CUBES EACH / FIVE IDENTICAL ON-OFF SHADOWS', color=DIM)
    for name, solid, cx, ink in (('A', a, 200, MINT), ('B', b, 560, GOLD)):
        yield text(cx, 111, f'TWIN {name}', 17, ink)
        for z, dx in ((0, -57), (1, 57)):
            yield f'<g id="{name}-floor-{z}">'
            yield text(cx+dx, 136, ['LOWER', 'UPPER'][z], 12, DIM)
            for x in range(4):
                for y in range(4):
                    cube = x, y, z
                    px, py = cx+dx-40+20*x, 148+20*(3-y)
                    present = cube in solid
                    status = 'extra cube' if present and cube in extras else 'core cube' if present else 'empty'
                    yield square(px, py, 20, ink if present else DARK, x, y, f'{cube}: {status}')
                    if present and cube in extras:
                        yield f'<circle cx="{px+8.5}" cy="{py+8.5}" r="5" fill="none" stroke="{BG}" stroke-width="2" pointer-events="none"/>'
            yield '</g>'
    yield text(380, 252, 'SWAP THE FLOORS. REMOVE THE RINGED CUBES TO MAKE THE COUNTS MATCH, TOO.', 12, DIM)
    yield '<path d="M 40 270 H 720 M 40 428 H 720" stroke="#486269"/>'
    specs = (('x', 0, 3, 2), ('y', 0, 3, 2), ('TOP', 0, 3, 4), ('x + y', 0, 6, 2), ('x − y', -3, 3, 2))
    for i, (cx, (label, lo, hi, rows)) in enumerate(zip((78, 208, 345, 495, 655), specs)):
        yield f'<g id="view-{i}">'
        yield text(cx, 301, label, 15)
        aa, bb = (Counter(pixels(v)[i] for v in solid) for solid in (a, b))
        for u in range(lo, hi+1):
            for v in range(rows):
                px, py = cx-(hi-lo+1)*10+(u-lo)*20, 316+(rows-1-v)*20
                ca, cb = aa[u, v], bb[u, v]
                yield square(px, py, 20, PALE if ca else DARK, u, v, f'({u}, {v}): A={ca}, B={cb}')
                if ca != cb:
                    yield f'<circle cx="{px+8.5}" cy="{py+8.5}" r="4" fill="{BG}" pointer-events="none"/>'
        yield '</g>'
    yield text(380, 462, 'Dots mark rays that stay lit but change count. Hover for both counts.', 12, DIM)
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
