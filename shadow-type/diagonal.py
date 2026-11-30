#!/usr/bin/env python3
"""Print a comparison of two diagonal projections of the cube centers."""
from collections import defaultdict

from overhead import arrangements

VIEWS = ((1, 'sum', 'x + y', 'LOOK ALONG (1, -1, 0)'),
         (-1, 'difference', 'x - y', 'LOOK ALONG (1, 1, 0)'))
INK = {'empty': '#23373e', 'original': '#a0e1cd', 'new': '#f6ba72', 'overlap': '#c5b4f7'}


def project(voxels, sign):
    bins = defaultdict(list)
    for x, y, z in sorted(voxels):
        bins[x + sign*y, z].append((x, y, z))
    return bins


def render():
    def text(x, y, label, size=13, fill='#edeee2'):
        return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}">{label}</text>'

    sparse, matching, _ = arrangements()
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="412" viewBox="0 0 720 412" role="img" aria-labelledby="title desc">'
    yield '<title id="title">Shadow Type: Two Diagonals</title>'
    yield '<desc id="desc">Three cubes leave the H, A, and overhead shadows unchanged. One diagonal projection of their centers reveals two extra pixels. The other reveals three. Purple marks an extra cube behind an original pixel.</desc>'
    yield '<rect width="720" height="412" fill="#152328"/>'
    yield '<g font-family="monospace" text-anchor="middle">'
    yield text(360, 40, 'TWO DIAGONALS', 26)
    yield text(360, 65, '18 ORIGINAL CUBES + 3 EXTRAS / PROJECT THE CUBE CENTERS')
    yield '<path d="M 360 86 V 331" stroke="#486269"/>'
    for cx, (sign, name, label, direction) in zip((180, 540), VIEWS, strict=True):
        base, extra = project(sparse, sign), project(matching - sparse, sign)
        lo = 0 if sign == 1 else -4
        yield f'<g id="{name}">'
        yield text(cx, 106, direction, 15)
        for offset in range(9):
            u = lo + offset
            px = cx - 106 + 24*offset
            yield text(px + 10, 296, str(u), 11, '#acbebe')
            for z in range(7):
                pixel = (u, z)
                if pixel in extra:
                    kind = 'overlap' if pixel in base else 'new'
                else:
                    kind = 'original' if pixel in base else 'empty'
                py = 123 + 23*(6-z)
                yield f'<rect data-u="{u}" data-z="{z}" data-kind="{kind}" x="{px}" y="{py}" width="20" height="19" rx="2" fill="{INK[kind]}">'
                if kind != 'empty':
                    yield f'<title>{label} = {u}, z = {z}; original: {base.get(pixel, [])}; added: {extra.get(pixel, [])}</title>'
                yield '</rect>'
                if kind == 'overlap':
                    yield f'<circle cx="{px+10}" cy="{py+9.5}" r="3" fill="#152328" pointer-events="none"/>'
        yield text(cx, 323, f'{label} AXIS / {len(extra.keys() - base.keys())} NEW PIXELS')
        yield '</g>'
    for x, kind, label in ((150, 'original', 'ORIGINAL PIXEL'), (360, 'new', 'NEW PIXEL'), (570, 'overlap', 'EXTRA ON OLD PIXEL')):
        yield f'<rect x="{x-9}" y="342" width="18" height="14" rx="2" fill="{INK[kind]}"/>'
        if kind == 'overlap':
            yield f'<circle cx="{x}" cy="349" r="3" fill="#152328"/>'
        yield text(x, 377, label, 12)
    yield text(360, 397, 'HOVER A LIT PIXEL FOR ITS CUBES', 11, '#acbebe')
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
