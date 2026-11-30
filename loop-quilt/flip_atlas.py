#!/usr/bin/env python3
"""Try each single-tile flip independently and draw a map of its effect."""
import argparse
from collections import Counter

from quilt import COLS, ROWS, TILE, path_data, weave


# Key, glyph, color, legend label
KEY = (
    ('split', '+', '#ffc66d', 'One more loop'),
    ('join', '−', '#85e3d0', 'One fewer loop'),
    ('swap', '×', '#f29fbc', 'Border ends swap partners'),
)


def signature(threads):
    loops = 0
    partners = set()
    for closed, arcs in threads:
        if closed:
            loops += 1
        else:
            partners.add(frozenset((arcs[0][0], arcs[-1][1])))
    return loops, partners


def classify(before, after):
    old_loops, old_partners = before
    new_loops, new_partners = after
    if old_partners != new_partners:
        return 'swap'
    return {1: 'split', -1: 'join'}[new_loops - old_loops]


def atlas(seed):
    original = weave(COLS, ROWS, seed)
    before = signature(original)
    cells = [classify(before, signature(weave(COLS, ROWS, seed, (row, col))))
             for row in range(ROWS) for col in range(COLS)]
    return original, cells


def render(seed):
    original, cells = atlas(seed)
    counts = Counter(cells)
    styles = {kind: (glyph, color, label) for kind, glyph, color, label in KEY}
    w, h = COLS*TILE, ROWS*TILE
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w+80} {h+230}" role="img" aria-labelledby="title desc">',
        '<title id="title">Loop Quilt: Flip Atlas</title>',
        f'<desc id="desc">A map of the {len(cells)} possible single-tile flips on seed {seed}. '
        + '; '.join(f'{counts[kind]}: {label}' for kind, _, _, label in KEY) + '.</desc>',
        '<rect width="100%" height="100%" fill="#151d26"/>',
        '<text x="40" y="45" fill="#f3e8d1" font-family="serif" font-size="32">Loop Quilt: Flip Atlas</text>',
        f'<text x="40" y="71" fill="#c7d1d9" font-family="monospace" font-size="13">Seed {seed} / every tile tested against the same original</text>',
        '<g transform="translate(40 103)" font-family="monospace" text-anchor="middle">',
    ]
    for col in range(COLS):
        out.append(f'<text x="{col*TILE+TILE//2}" y="-8" fill="#a4b6c8" font-size="11">{col+1}</text>')
    for row in range(ROWS):
        out.append(f'<text x="-15" y="{row*TILE+TILE//2+4}" fill="#a4b6c8" font-size="11">{row+1}</text>')
    for i, kind in enumerate(cells):
        row, col = divmod(i, COLS)
        x, y = col*TILE, row*TILE
        _, color, _ = styles[kind]
        out.append(f'<rect x="{x+1}" y="{y+1}" width="{TILE-2}" height="{TILE-2}" rx="3" fill="{color}" fill-opacity=".22"/>')
    for _, arcs in original:
        out.append(f'<path d="{path_data(arcs)}" fill="none" stroke="#8293a3" stroke-opacity=".42" stroke-width="1.5"/>')
    for i, kind in enumerate(cells):
        row, col = divmod(i, COLS)
        x, y = col*TILE+TILE//2, row*TILE+TILE//2
        glyph, color, label = styles[kind]
        out.append(f'<g data-row="{row+1}" data-col="{col+1}" data-effect="{kind}">'
                   f'<title>Row {row+1}, column {col+1}: {label}</title>'
                   f'<rect x="{x-TILE//2}" y="{y-TILE//2}" width="{TILE}" height="{TILE}" fill="transparent"/>'
                   f'<text x="{x}" y="{y+6}" fill="{color}" font-size="19" font-weight="bold">{glyph}</text></g>')
    out.append('</g>')
    for i, (kind, glyph, color, label) in enumerate(KEY):
        x, y = 40 + (i%2)*w//2, h + 138 + (i//2)*25
        out.append(f'<text x="{x}" y="{y}" fill="#c7d1d9" font-family="monospace" font-size="13">'
                   f'<tspan fill="{color}">{glyph}</tspan>  {counts[kind]:3}  {label}</text>')
    out.append(f'<text x="40" y="{h+203}" fill="#a4b6c8" font-family="monospace" font-size="12">A loop can split in two, or break free from a thread that reaches the border.</text>')
    return '\n'.join(out + ['</svg>'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed', type=int, nargs='?', default=97)
    print(render(parser.parse_args().seed))


if __name__ == '__main__':
    main()
