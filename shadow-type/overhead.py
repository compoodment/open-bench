#!/usr/bin/env python3
"""Print an SVG showing what an overhead shadow does (and doesn't) reveal."""
from shadow_type import A, FACES, H, build


def footprint(voxels):
    return {(x, y) for x, y, _ in voxels}


def arrangements():
    sparse = build(H, A, fill=False)
    solid = build(H, A, fill=True)
    top = footprint(sparse)
    # Intersect the three shadow constraints. Keeping the sparse subset ensures
    # that every required pixel in all three views is still lit.
    constrained = {v for v in solid if v[:2] in top}
    return sparse, constrained, solid


def render():
    def text(x, y, size, label, color='#edeee2'):
        return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{label}</text>'

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="750" height="445" viewBox="0 0 750 445" role="img" aria-labelledby="title desc">'
    yield '<title id="title">Shadow Type: The third shadow</title>'
    yield '<desc id="desc">Three cube arrangements share the same H and A side shadows. The 18- and 21-cube arrangements also have the same eight-cell overhead shadow, while the 51-cube arrangement has a solid overhead shadow.</desc>'
    yield '<rect width="750" height="445" fill="#152328"/>'
    yield '<g font-family="monospace" text-anchor="middle">'
    yield text(375, 37, 26, 'THE THIRD SHADOW')
    yield text(375, 64, 13, 'SAME H AND A FROM THE SIDES / LOOK DOWN TO SEE WHAT CHANGES')
    yield '<path d="M 250 86 V 395 M 500 86 V 395" stroke="#486269"/>'
    sparse, constrained, solid = arrangements()
    panels = ((125, 'sparse', 'SPARSE', sparse),
              (375, 'matching', 'MAX WITH SAME FOOTPRINT', constrained),
              (625, 'solid', 'MAX WITHOUT TOP VIEW', solid))
    for cx, name, label, voxels in panels:
        top = footprint(voxels)
        yield f'<g id="{name}" data-cubes="{len(voxels)}">'
        yield text(cx, 100, 13, label)
        yield '<g class="footprint">'
        for y in range(5):
            for x in range(5):
                ink = ('#ad9de2' if name == 'solid' else '#a0e1cd') if (x, y) in top else '#23373e'
                yield f'<rect x="{cx-39+16*x}" y="{118+16*y}" width="14" height="14" fill="{ink}"/>'
        yield '</g>'
        yield text(cx, 214, 12, f'ABOVE / {len(top)} CELLS')
        yield '<g class="sculpture" stroke="#152328" stroke-width="0.8" stroke-linejoin="round">'
        for x, y, z in sorted(voxels, key=lambda v: (sum(v), v)):
            added = name == 'matching' and (x, y, z) not in sparse
            for index, ((nx, ny, nz), color, corners) in enumerate(FACES):
                if (x+nx, y+ny, z+nz) in voxels:
                    continue
                if added:
                    color = ('#a6663f', '#d48c4b', '#f6ba72')[index]
                points = ' '.join(f'{cx+13*(x+a-y-b)},{335+5*(x+a+y+b)-14*(z+c)}' for a, b, c in corners)
                yield f'<polygon points="{points}" fill="{color}"/>'
        yield '</g>'
        yield text(cx, 410, 17, f'{len(voxels)} CUBES')
        yield '</g>'
    yield text(375, 432, 12, 'GOLD: EXTRA CUBES THAT CHANGE NONE OF THE THREE SHADOWS', '#f6ba72')
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
