#!/usr/bin/env python3
"""Draw one XOR loop, stretched in both space and time."""

from seam import history

BG, BASE, BETWEEN, MATCH = '#101922', '#75dec8', '#9187d4', '#ffdb83'
PANELS = ((1, 62, 24), (2, 277, 16), (4, 567, 8))


def from_zero(size, ticks):
    start = size // 2
    for row in history(size, ticks):
        yield row[start:] + row[:start]


def svg():
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="850" height="666" viewBox="0 0 850 666" role="img" aria-labelledby="title desc">
<title id="title">The Odd Core</title>
<desc id="desc">The seven-slot XOR pattern repeats every seven ticks. Doubling the ring stretches the same pattern across twice the slots and twice the ticks. The fourteen- and twenty-eight-slot rings repeat every fourteen and twenty-eight ticks.</desc>
<rect width="850" height="666" fill="{BG}"/>
<g font-family="monospace">
<text x="38" y="54" fill="#f2eadc" font-size="36" font-weight="bold">The Odd Core</text>
<text x="40" y="83" fill="#adbfcb" font-size="14">One light. Same XOR rule. Three ring sizes.</text>
<text x="40" y="104" fill="#adbfcb" font-size="14">On the wider rings, teal and gold rows copy the seven-slot ring.</text>''']
    # Align ticks 0–8 in the core with ticks 0–16 and 0–32 in its copies.
    for scale, x, cell in PANELS:
        size = 7 * scale
        width = size * cell
        step = 48 // scale
        parts.append(f'<g id="ring-{size}">')
        parts.append(f'<text x="{x}" y="138" fill="{BASE}" font-size="15" font-weight="bold">{size} slots / period {size}</text>')
        parts.append(f'<rect x="{x}" y="152" width="{width}" height="410" fill="#1a2934"/>')
        for tick, row in enumerate(from_zero(size, 8 * scale)):
            y = 165 + tick * step
            copied = tick % scale == 0
            matched = tick in (scale, 8 * scale)
            fill = MATCH if matched else BASE if copied else BETWEEN
            if copied:
                band = '#494137' if matched else '#233a45'
                parts.append(f'<rect x="{x}" y="{y-6}" width="{width}" height="12" fill="{band}"/>')
                parts.append(f'<text x="{x-8}" y="{y+4}" text-anchor="end" font-size="10" fill="{fill}">{tick}</text>')
            parts.append(f'<g data-tick="{tick}"><title>Tick {tick}: {sum(row)} lit</title>')
            for i, lit in enumerate(row):
                if lit:
                    parts.append(f'<rect x="{x+i*cell+1}" y="{y-4}" width="{cell-2}" height="8" fill="{fill}"/>')
            parts.append('</g>')
        parts.append('</g>')
    parts.append(f'''<text x="40" y="590" fill="{MATCH}" font-size="13">Gold marks a pattern and its return. Purple fills in the extra ticks.</text>
<path d="M40 607H810" stroke="#3b505e"/>
<text x="40" y="631" fill="#f2eadc" font-size="13">Two ticks: the two paths back to the same slot cancel.</text>
<text x="40" y="651" fill="#adbfcb" font-size="13">Only the paths two slots left and right remain. Double the ring, double the clock.</text>
</g></svg>''')
    return '\n'.join(parts) + '\n'


if __name__ == '__main__':
    print(svg(), end='')
