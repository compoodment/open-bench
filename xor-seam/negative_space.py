#!/usr/bin/env python3
"""Draw two XOR rings that forget whether they started light or dark."""

from odd_core import from_zero

WIDTH, HEIGHT = 884, 586
CENTER, PITCH = 523, 16
BG, DARK, INK, MUTED = '#101922', '#263845', '#f2eadc', '#afc1cb'
ON, MATCH, ORIGIN = '#77dfca', '#ffdb83', '#dc91dd'
PANELS = ((31, 170), (33, 348))
ROWS = ((0, 0), (31, 33), (32, 83))


def svg():
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
<title id="title">Negative Space</title>
<desc id="desc">The 31- and 33-slot XOR rings start with only the center lit. At tick 31, only the center is dark. Both opposite rows lead to the same next row: just the two neighbors of the center are lit.</desc>
<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>
<g font-family="monospace">
<text x="42" y="57" fill="{INK}" font-size="38" font-weight="bold">Negative Space</text>
<text x="44" y="88" fill="{MUTED}" font-size="15">One light becomes one hole. One tick later, the difference is gone.</text>
<text x="44" y="111" fill="{MUTED}" font-size="15">Each slot lights if exactly one neighbor was lit. The edges wrap.</text>''']
    for size, base in PANELS:
        history = list(from_zero(size, 32))
        parts.append(f'<g id="ring-{size}">')
        parts.append(f'<text x="44" y="{base-23}" fill="{INK}" font-size="17" font-weight="bold">{size} slots</text>')
        parts.append(f'<text x="{CENTER}" y="{base-23}" text-anchor="middle" fill="{ORIGIN}" font-size="11">0</text>')
        parts.append(f'<path d="M{CENTER} {base-18}v113" stroke="{ORIGIN}" stroke-opacity=".35"/>')
        parts.append(f'<path d="M226 {base-7}h12v40h-12 M238 {base+13}h13v70h-19 m5 -4l-5 4 5 4" fill="none" stroke="{MATCH}" stroke-width="1.5"/>')
        for (tick, offset), label in zip(ROWS, ('00 / one light', '31 / one hole', '01 = 32 / next')):
            y = base + offset
            color = MATCH if tick == 32 else ON
            parts.append(f'<text x="44" y="{y+4}" fill="{MATCH if tick == 32 else MUTED}" font-size="14">{label}</text>')
            parts.append(f'<g data-tick="{tick}">')
            for slot in range(-(size // 2), size // 2 + 1):
                x = CENTER + slot * PITCH
                fill = color if history[tick][slot % size] else DARK
                stroke = ORIGIN if slot == 0 else fill
                parts.append(f'<rect x="{x-6}" y="{y-8}" width="12" height="16" rx="2" fill="{fill}" stroke="{stroke}"/>')
            parts.append('</g>')
        parts.append('</g>')
    parts.append(f'''<path d="M44 471H840" stroke="#3b505e"/>
<text x="44" y="500" fill="{INK}" font-size="14">Flip both neighbors and they still agree or disagree as before.</text>
<text x="44" y="525" fill="{MUTED}" font-size="14">So a lone light and a lone hole give the very same next row.</text>
<text x="44" y="550" fill="{MUTED}" font-size="14">Neither ring sees its original seed again: both loop from tick 1.</text>
</g></svg>''')
    return '\n'.join(parts) + '\n'


if __name__ == '__main__':
    print(svg(), end='')
