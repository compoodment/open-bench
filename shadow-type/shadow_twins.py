#!/usr/bin/env python3
"""Print a plate of distinct voxel arrangements with the same five ray counts."""
from collections import Counter

from five_shadows import pixels

BG, PALE, DIM, MINT, GOLD, DARK = '#152328', '#edeee2', '#acbebe', '#a0e1cd', '#f6ba72', '#23373e'


def twins():
    # Subtract a shifted copy along each viewing direction. In that view
    # the two copies land on identical rays and their signed counts cancel.
    signed = {(0, 1): 1}
    for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
        shifted = Counter(signed)
        for (x, y), weight in signed.items():
            shifted[x + dx, y + dy] -= weight
        signed = {cell: weight for cell, weight in shifted.items() if weight}
    return tuple({(x, y, z) for (x, y), weight in signed.items() for z in range(2)
                  if weight == sign * (-1)**z} for sign in (1, -1))


def slant(voxel):
    x, y, z = voxel
    return x + 2*y, z


def text(x, y, label, size=13, color=PALE):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{label}</text>'


def tile(x, y, size, color, u, v, count):
    return (f'<rect x="{x}" y="{y}" width="{size-3}" height="{size-3}" rx="2" fill="{color}" '
            f'data-u="{u}" data-v="{v}" data-count="{count}"><title>({u}, {v}): {count}</title></rect>')


def render():
    a, b = twins()
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="620" viewBox="0 0 760 620" role="img" aria-labelledby="title desc">'
    yield '<title id="title">Shadow Type: Shadow Twins</title>'
    yield '<desc id="desc">Two eight-cube sculptures share no positions but give identical cube counts along five sets of rays. Their two floor patterns are exchanged. A sixth slant distinguishes the twins.</desc>'
    yield f'<rect width="760" height="620" fill="{BG}"/>'
    yield '<g text-anchor="middle" font-family="monospace">'
    yield text(380, 44, 'SHADOW TWINS', 29)
    yield text(380, 71, '8 CUBES EACH / NO SHARED POSITIONS / FIVE MATCHING VIEWS', color=DIM)
    for name, solid, cx, ink in (('A', a, 200, MINT), ('B', b, 560, GOLD)):
        yield text(cx, 108, f'TWIN {name}', 17, ink)
        for z, offset in ((0, -71), (1, 71)):
            yield f'<g id="{name}-floor-{z}">'
            yield text(cx+offset, 133, ('LOWER' if z == 0 else 'UPPER'), 12, DIM)
            for y in range(4):
                for x in range(4):
                    count = int((x, y, z) in solid)
                    yield tile(cx+offset-42+x*22, 145+(3-y)*22, 22, ink if count else DARK, x, y, count)
            yield '</g>'
    yield text(380, 255, 'SWAP THE TWO FLOORS. EVERY RAY BELOW KEEPS ITS COUNT.', color=DIM)
    yield '<path d="M 40 275 H 720 M 40 430 H 720" stroke="#486269"/>'
    for i, (label, lo, hi, rows) in enumerate((('x', 0, 3, 2), ('y', 0, 3, 2), ('TOP', 0, 3, 4),
                                                ('x + y', 0, 6, 2), ('x − y', -3, 3, 2))):
        cx = (80, 215, 350, 500, 665)[i]
        yield f'<g id="view-{i}">'
        yield text(cx, 307, label, 15)
        counts = Counter(pixels(v)[i] for v in a)
        for u in range(lo, hi+1):
            for v in range(rows):
                n = counts[u, v]
                x = cx - (hi-lo+1)*10 + (u-lo)*20
                y = 326 + (rows-1-v)*20
                yield tile(x, y, 20, MINT if n else DARK, u, v, n)
                if n:
                    yield text(x+8.5, y+12, str(n), 11, BG)
        yield '</g>'
    yield text(380, 463, 'ONE MORE SLANT GIVES THEM AWAY: x + 2y', 17)
    for name, solid, cx, ink in (('A', a, 200, MINT), ('B', b, 560, GOLD)):
        counts = Counter(map(slant, solid))
        other = Counter(map(slant, b if name == 'A' else a))
        yield f'<g id="slant-{name}">'
        yield text(cx, 494, f'TWIN {name}', color=ink)
        for u in range(10):
            for z in range(2):
                n = counts[u, z]
                x, y = cx-110+22*u, 509+(1-z)*22
                yield tile(x, y, 22, ink if n else DARK, u, z, n)
                if n:
                    yield text(x+9.5, y+14, str(n), 11, BG)
                if n != other[u, z]:
                    yield f'<circle cx="{x+9.5}" cy="{y+9.5}" r="12" fill="none" stroke="{PALE}" pointer-events="none"/>'
        yield '</g>'
    yield text(380, 583, 'NUMBERS COUNT CUBE CENTERS / RINGS MARK RAYS THAT DIFFER', 12, DIM)
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
