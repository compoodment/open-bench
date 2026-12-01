#!/usr/bin/env python3
"""Draw a six-bit Carry Lace plate of sums with three isolated carries."""

from collections import defaultdict
from itertools import product

from lace import carry_mask

TILES = {
    'spark': ('#f5cb6b', '#121a25'),
    'stop': ('#64b999', '#121a25'),
    'quiet': ('#514268', '#fff4ff'),
}


def groups():
    result = defaultdict(list)
    for a, b in product(range(64), repeat=2):
        mask = carry_mask(a, b, 6)
        if mask.bit_count() == 3 and not mask & (mask << 1):
            result[mask].append((a, b))
    return sorted(result.items())


def role(mask, col):
    if mask & (1 << col):
        return 'spark'
    if col and mask & (1 << (col - 1)):
        return 'stop'
    return 'quiet'


def text(x, y, label, size=16, fill='#f2eee3', **extra):
    attrs = ''.join(f' {k.replace("_", "-")}="{v}"' for k, v in extra.items())
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{attrs}>{label}</text>'


def tile(x, y, kind, value):
    fill, ink = TILES[kind]
    return (f'<g data-role="{kind}"><rect x="{x}" y="{y}" width="46" height="25" rx="4" fill="{fill}"/>'
            + text(x + 23, y + 18, value, fill=ink, text_anchor='middle') + '</g>')


def render():
    families = groups()
    count = sum(len(pairs) for _, pairs in families)
    height = 249 + 28 * count + 32 * len(families)
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{height}" viewBox="0 0 760 {height}" role="img" aria-labelledby="title desc">',
             '<title id="title">Carry Lace: Three Sparks</title>',
             '<desc id="desc">All ten ordered pairs of six-bit numbers with three isolated carries, grouped by the columns that send them.</desc>',
             '<rect width="100%" height="100%" fill="#121a25"/>',
             '<g font-family="monospace">',
             text(32, 54, 'CARRY LACE: THREE SPARKS', 32, font_weight='bold'),
             text(33, 84, 'Three carries, none in neighboring columns.', 17),
             text(33, 108, f'{count} ordered pairs of six-bit numbers, in {len(families)} families.', fill='#c4d2df'),
             text(32, 146, 'CARRY MASK', 14), text(164, 146, 'DECIMAL SUM', 14),
             text(392, 146, 'OPERAND BITS (a then b)', 14)]
    for i, col in enumerate(range(5, -1, -1)):
        lines.append(text(415 + 52*i, 169, str(col), 14, '#c4d2df', text_anchor='middle'))
    y = 178
    for mask, pairs in families:
        lines.append(f'<g data-mask="{mask:06b}"><title>Carry mask {mask:06b}: {len(pairs)} ordered pairs</title>')
        lines.append(f'<rect x="24" y="{y}" width="712" height="{28*len(pairs)+14}" rx="7" fill="#1e2b3a"/>')
        lines.append(text(32, y + 25, f'{mask:06b}', 20, '#f5cb6b'))
        for i, (a, b) in enumerate(pairs):
            top = y + 8 + 28*i
            lines.append(f'<g data-a="{a}" data-b="{b}">')
            lines.append(text(164, top + 18, f'{a} + {b} = {a+b}'))
            for j, col in enumerate(range(5, -1, -1)):
                lines.append(tile(392 + 52*j, top, role(mask, col), f'{(a >> col) & 1}{(b >> col) & 1}'))
            lines.append('</g>')
        lines.append('</g>')
        y += 28 * len(pairs) + 32
    for x, kind, value, label in [(32, 'spark', '11', 'starts a carry'),
                                  (264, 'stop', '00', 'stops a carry'),
                                  (486, 'quiet', '··', '00, 01, or 10')]:
        lines.extend([tile(x, y, kind, value), text(x + 55, y + 18, label, 15)])
    lines.append(text(32, y + 48, 'Carries go left. A carry from column 5 leaves the grid.', fill='#c4d2df'))
    return '\n'.join(lines + ['</g></svg>'])


if __name__ == '__main__':
    print(render())
