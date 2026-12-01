#!/usr/bin/env python3
"""Print a proof plate: which pairs of shadows pin down the sparse sculpture?"""
from collections import Counter
from itertools import combinations, product

from overhead import arrangements

LABELS = ('H', 'A', 'TOP', 'x + y', 'x − y')
GRID = tuple(product(range(5), range(5), range(7)))


def pixels(voxel):
    x, y, z = voxel
    return ((x, z), (y, z), (x, y), (x + y, z), (x - y, z))


def audit(base, views):
    """Return all allowed cubes and those with at least one pixel to themselves."""
    def rays(voxel):
        p = pixels(voxel)
        return tuple((i, p[i]) for i in views)

    lit = {ray for v in base for ray in rays(v)}
    allowed = {v for v in GRID if all(ray in lit for ray in rays(v))}
    shares = Counter(ray for v in allowed for ray in rays(v))
    forced = {v for v in allowed if any(shares[ray] == 1 for ray in rays(v))}
    # Adding all allowed cubes keeps the shadows. A cube without a unique
    # pixel can be deleted from that full set without losing any lit pixel.
    return allowed, forced


def render():
    base, _, _ = arrangements()
    bg, pale, dim, mint, gold = '#152328', '#edeee2', '#acbebe', '#a0e1cd', '#f6ba72'

    def text(x, y, label, size=13, color=pale, anchor='middle'):
        return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{label}</text>'

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="558" viewBox="0 0 640 558" role="img" aria-labelledby="title desc">'
    yield '<title id="title">Shadow Type: Two Are Enough</title>'
    yield '<desc id="desc">An audit of all ten pairs of views of the sparse 18-cube sculpture. Only the H and x minus y pair uniquely reconstructs it. Numbers show how many positions are allowed by each pair.</desc>'
    yield f'<rect width="640" height="558" fill="{bg}"/>'
    yield '<g font-family="monospace">'
    yield text(320, 41, 'TWO ARE ENOUGH', 29)
    yield text(320, 68, 'SHADOW TYPE / WHICH PAIR NAILS DOWN THE 18 CUBES?', 13, dim)
    yield text(320, 95, 'Numbers count allowed cube positions, not sculptures.', 13, dim)
    for i, label in enumerate(LABELS):
        if i:
            yield text(193+86*i, 132, label, 15)
        if i < len(LABELS)-1:
            yield text(135, 162+44*i, label, 15, pale, 'end')
    for i, j in combinations(range(5), 2):
        allowed, forced = audit(base, (i, j))
        exact = forced == allowed
        color = mint if exact else '#23373e'
        x, y = 155+86*j, 141+44*i
        yield f'<g data-pair="{i},{j}" data-allowed="{len(allowed)}" data-forced="{len(forced)}">'
        yield f'<title>{LABELS[i]} and {LABELS[j]}: {len(allowed)} allowed; {len(forced)} forced. ' + ('Unique.' if exact else 'Not unique.') + '</title>'
        yield f'<rect x="{x}" y="{y}" width="76" height="34" rx="4" fill="{color}"/>'
        yield text(x+38, y+23, f'{len(allowed)}' + (' ✓' if exact else ''), 16, bg if exact else pale)
        yield '</g>'
    yield '<path d="M 55 363 H 585" stroke="#486269"/>'
    yield text(55, 394, 'KEEP H AND x − y', 15, mint, 'start')
    yield text(55, 416, 'Only 18 positions survive. Each has a pixel to itself.', 13, pale, 'start')
    yield text(55, 438, 'Removing any cube would turn one of those pixels off.', 13, pale, 'start')
    yield text(55, 473, 'KEEP EVERYTHING EXCEPT x − y', 15, gold, 'start')
    yield text(55, 495, 'One extra cube fits: (4, 2, 3), using zero-based coordinates.', 13, pale, 'start')
    yield text(320, 535, '5 × 5 × 7 GRID / BINARY PROJECTIONS OF CUBE CENTERS', 11, dim)
    yield '</g></svg>'


if __name__ == '__main__':
    print('\n'.join(render()))
