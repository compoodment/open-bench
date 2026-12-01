#!/usr/bin/env python3
"""Draw what changes when the low bit of one six-bit operand goes 0→1."""

from collections import Counter

from scattered import text

BITS = 6
LIMIT = 1 << BITS
GOLD, TEAL, DARK, MUTED = '#f5cb6b', '#64b999', '#334254', '#c4d2df'


def carries(a, b):
    """Bit i records the carry out of operand column i, including overflow."""
    carry = mask = 0
    for i in range(BITS):
        carry = (((a >> i) & 1) + ((b >> i) & 1) + carry) // 2
        mask |= carry << i
    return mask


def counts():
    return Counter((carries(a, b) ^ carries(a + 1, b)).bit_count()
                   for a in range(0, LIMIT, 2) for b in range(LIMIT))


def example(y, a, b, note):
    before, after = carries(a, b), carries(a + 1, b)
    yield f'<g data-example="{a},{b}">'
    yield f'<rect x="24" y="{y}" width="752" height="115" rx="8" fill="#1e2b3a"/>'
    yield text(40, y + 26, f'{a} + {b}  →  {a+1} + {b}', 18, font_weight='bold')
    yield text(40, y + 54, note, 14, MUTED)
    for mask, label, top in [(before, 'before', y + 64), (after, 'after', y + 88)]:
        yield text(472, top + 14, label, 14, MUTED)
        for col in reversed(range(BITS)):
            x = 540 + (BITS - 1 - col)*38
            value = (mask >> col) & 1
            changed = ((before ^ after) >> col) & 1
            color = GOLD if changed else TEAL if value else DARK
            ink = '#121a25' if color != DARK else '#eaf2fa'
            yield (f'<rect data-row="{label}" data-col="{col}" data-bit="{value}" '
                   f'x="{x}" y="{top}" width="32" height="20" rx="3" fill="{color}">'
                   f'<title>Column {col}: carry out {value}</title></rect>')
            yield text(x + 16, top + 15, str(value), 14, ink, text_anchor='middle')
    yield '</g>'


def render():
    hist = counts()
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="834" '
           'viewBox="0 0 800 834" role="img" aria-labelledby="title desc">',
           '<title id="title">Carry Lace: Ripple</title>',
           '<desc id="desc">Flip the low bit of the first operand from zero to one. '
           'Gold marks changed carries, which always form an unbroken run from the right. '
           'The chart counts all 2048 eligible six-bit pairs.</desc>',
           '<rect width="100%" height="100%" fill="#121a25"/>',
           '<g font-family="monospace">',
           text(32, 54, 'CARRY LACE: RIPPLE', 32, font_weight='bold'),
           text(32, 84, 'Flip the low bit of the first operand from 0 to 1.', 17),
           text(32, 111, 'Gold = changed carry. Read the strips right to left.', 15, MUTED),
           text(540, 142, 'out ← carry columns ← low', 14, MUTED)]
    for i, (a, b, note) in enumerate([
        (42, 20, 'No collision at the low bit.'),
        (22, 13, 'Two changes; the next column already carries.'),
        (42, 21, 'Six changes; the new carry leaves the grid.'),
    ]):
        out.extend(example(155 + i*123, a, b, note))
    out.extend([text(32, 553, 'ALL 2,048 STARTING PAIRS', 18, font_weight='bold'),
                text(32, 578, 'Changed columns', 14, MUTED), text(682, 578, 'Pairs', 14, MUTED)])
    for length in range(BITS + 1):
        y = 588 + length*24
        count = hist[length]
        width = 512 * count // max(hist.values())
        out.extend([text(104, y + 14, str(length), 15, text_anchor='middle'),
                    f'<rect data-length="{length}" data-pairs="{count}" x="150" y="{y}" '
                    f'width="{width}" height="16" rx="2" fill="{GOLD if length else DARK}"/>',
                    text(726, y + 14, f'{count:,}', 15, text_anchor='end')])
    out.extend([text(32, 783, 'A mismatch passes through 01 or 10; either 00 or 11 stops it.', 15, MUTED),
                text(32, 807, 'The last two bars tie: a mismatch that reaches the edge cannot go farther.', 15, MUTED),
                '</g></svg>'])
    return '\n'.join(out)


if __name__ == '__main__':
    print(render())