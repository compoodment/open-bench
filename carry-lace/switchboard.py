#!/usr/bin/env python3
"""Draw all six-bit carry masks, grouped by the number of state changes."""

from collections import defaultdict

from scattered import text

BITS = 6
# Incoming state, outgoing state -> color, number of ordered operand-bit pairs.
STATES = {
    (0, 0): ('#514268', 3),
    (0, 1): ('#f5cb6b', 1),
    (1, 0): ('#64b999', 1),
    (1, 1): ('#9b79ca', 3),
}
MUTED = '#c4d2df'


def states(mask):
    """Return columns in print order: most significant on the left."""
    return [((mask >> (col - 1)) & 1 if col else 0, (mask >> col) & 1)
            for col in reversed(range(BITS))]


def square(x, y, state):
    color, _ = STATES[state]
    return f'<rect x="{x}" y="{y}" width="11" height="13" rx="2" fill="{color}"/>'


def render():
    groups = defaultdict(list)
    for mask in range(1 << BITS):
        trace = states(mask)
        switches = sum(before != after for before, after in trace)
        groups[switches].append((mask, trace))

    lines = [text(32, 54, 'CARRY LACE: SWITCHBOARD', 32, font_weight='bold'),
             text(32, 84, 'How often does the carry switch on or off? That alone gives the number of matching sums.', 16),
             text(32, 110, 'Read each mask from right to left. Start with no carry; count the final carry out.', 15, MUTED)]
    labels = ['0→0  quiet (3 choices)', '0→1  start (1 choice)',
              '1→0  stop (1 choice)', '1→1  pass (3 choices)']
    for i, (state, label) in enumerate(zip(STATES, labels)):
        x = 32 + 240*i
        lines.extend([square(x, 131, state), text(x + 19, 143, label, 14)])

    y = 172
    for switches, group in sorted(groups.items()):
        count = 3 ** (BITS - switches)
        rows = (len(group) + 9) // 10
        height = 37 + 42*rows
        lines.append(f'<g data-switches="{switches}">')
        lines.append(f'<rect x="24" y="{y}" width="948" height="{height}" rx="8" fill="#1e2b3a"/>')
        noun = 'switch' if switches == 1 else 'switches'
        lines.append(text(36, y + 22, f'{switches} {noun} · {len(group)} masks × {count} pairs per mask = {len(group)*count:,} pairs', 15))
        for i, (mask, trace) in enumerate(group):
            x, top = 36 + (i % 10)*94, y + 32 + (i // 10)*42
            label = f'{mask:06b}'
            lines.append(f'<g data-mask="{label}" data-pairs="{count}"><title>{label}: {count} ordered pairs</title>')
            lines.extend(square(x + j*13, top, state) for j, state in enumerate(trace))
            lines.extend([text(x + 38, top + 29, label, 14, MUTED, text_anchor='middle'), '</g>'])
        lines.append('</g>')
        y += height + 8
    lines.append(text(32, y + 21, '4,096 pairs in all. One long cascade (111111) is more common than three isolated carries.', 16))
    height = y + 44
    header = [f'<svg xmlns="http://www.w3.org/2000/svg" width="996" height="{height}" viewBox="0 0 996 {height}" role="img" aria-labelledby="title desc">',
              '<title id="title">Carry Lace: Switchboard</title>',
              '<desc id="desc">The 64 possible six-bit carry masks, grouped by the number of times the carry changes state. Each unchanged column has three choices of operand bits; each switch forces one choice.</desc>',
              '<rect width="100%" height="100%" fill="#121a25"/>', '<g font-family="monospace">']
    return '\n'.join(header + lines + ['</g></svg>'])


if __name__ == '__main__':
    print(render())
