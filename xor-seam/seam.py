#!/usr/bin/env python3
"""Draw two wrapped XOR grids from the same one-cell seed."""


def history(size, ticks):
    row = tuple(i == size // 2 for i in range(size))
    yield row
    for _ in range(ticks):
        row = tuple(row[i - 1] ^ row[(i + 1) % size] for i in range(size))
        yield row


def svg():
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 590" role="img" aria-labelledby="title desc">
<title id="title">The XOR Seam</title>
<desc id="desc">The same one-light seed on two rings. The 32-slot ring goes dark at tick 16. The 31-slot ring lights 30 slots at tick 31, then returns to its tick-one pattern.</desc>
<rect width="760" height="590" fill="#101922"/>
<g font-family="monospace">
<text x="38" y="53" fill="#f2eadc" font-size="36" font-weight="bold">The XOR Seam</text>
<text x="40" y="80" fill="#adbfcb" font-size="14">A light turns on when exactly one neighbor was lit.</text>
<text x="40" y="101" fill="#adbfcb" font-size="14">Both edges wrap. Each row is one tick.</text>''']
    for size, x, color, caption in (
        (32, 63, '#73dbcb', '16: the lights go out for good'),
        (31, 421, '#fd9e88', '32: the tick-1 pattern returns'),
    ):
        width = 9 * size
        parts.append(f'<g id="ring-{size}" data-x="{x}">')
        parts.append(f'<text x="{x}" y="133" fill="{color}" font-size="17" font-weight="bold">{size} slots</text>')
        parts.append(f'<rect x="{x}" y="150" width="{width}" height="330" fill="#1a2934"/>')
        for tick, row in enumerate(history(size, 32)):
            y = 150 + tick * 10
            hot = tick in ((16,) if size == 32 else (1, 16, 31, 32))
            fill = '#ffdb83' if hot else color
            if hot:
                parts.append(f'<rect x="{x-2}" y="{y}" width="{width+4}" height="10" fill="#434039"/>')
            if tick in (0, 1, 8, 16, 24, 31, 32):
                parts.append(f'<text x="{x-9}" y="{y+8}" fill="{fill}" font-size="8" text-anchor="end">{tick}</text>')
            count = sum(row)
            parts.append(f'<g data-tick="{tick}"><title>Tick {tick}: {count} lit</title>')
            for i, lit in enumerate(row):
                if lit:
                    parts.append(f'<rect x="{x+9*i+1}" y="{y+1}" width="7" height="8" fill="{fill}"/>')
            parts.append('</g>')
        parts.append(f'<path d="M{x-3} 150v330m{width+6} 0v-330" stroke="#628091" stroke-dasharray="2 4"/>')
        parts.append(f'<text x="{x}" y="509" fill="{color}" font-size="13">{caption}</text></g>')
    parts.append('''<path d="M40 529H720" stroke="#3b505e"/>
<text x="40" y="552" fill="#f2eadc" font-size="13">At tick 16, only two copies remain: 16 slots left and 16 right.</text>
<text x="40" y="572" fill="#adbfcb" font-size="13">On 32 slots they land together and cancel. On 31 they land apart.</text>
</g></svg>''')
    return '\n'.join(parts) + '\n'


if __name__ == '__main__':
    print(svg(), end='')
