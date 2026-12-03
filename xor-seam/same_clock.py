#!/usr/bin/env python3
"""Draw two different XOR patterns that return on the same tick."""

from odd_core import from_zero

BG, DARK, LIGHT, GOLD = '#101922', '#20313c', '#f2eadc', '#ffdb83'
PANELS = ((7, 210, '#75dec8'), (9, 565, '#ffa996'))
CELL, FIRST_Y, STEP = 32, 180, 27


def centered(slot, size):
    half = size // 2
    return (slot + half) % size - half


def svg():
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="776" height="566" viewBox="0 0 776 566" role="img" aria-labelledby="title desc">
<title id="title">Same Clock, Different Rings</title>
<desc id="desc">Seven and nine slots produce different patterns but the same seven-tick period. Tick one and tick eight match on both rings. The walks eight steps left and right land on the two neighbors, in opposite orders on the two rings.</desc>
<rect width="776" height="566" fill="{BG}"/>
<g font-family="monospace">
<text x="38" y="53" fill="{LIGHT}" font-size="34" font-weight="bold">Same Clock, Different Rings</text>
<text x="40" y="84" fill="#adbfcb" font-size="14">A slot lights up when exactly one neighbor was lit. Edges wrap.</text>
<text x="40" y="106" fill="#adbfcb" font-size="14">Gold marks a pattern and its first return: seven ticks apart.</text>''']
    for size, x, color in PANELS:
        half = size // 2
        slots = range(-half, half + 1)
        left = x - half * CELL
        parts.append(f'<g id="ring-{size}">')
        parts.append(f'<text x="{x}" y="141" text-anchor="middle" fill="{color}" font-size="17" font-weight="bold">{size} slots</text>')
        for slot in slots:
            label = f'{slot:+d}' if slot else '0'
            parts.append(f'<text x="{x+slot*CELL}" y="160" text-anchor="middle" fill="#adbfcb" font-size="11">{label}</text>')
        for tick, row in enumerate(from_zero(size, 8)):
            y = FIRST_Y + tick * STEP
            hot = tick in (1, 8)
            if hot:
                parts.append(f'<rect x="{left-22}" y="{y-12}" width="{size*CELL+12}" height="24" rx="4" fill="#494137"/>')
            parts.append(f'<text x="{left-29}" y="{y+4}" text-anchor="end" font-size="11" fill="{GOLD if hot else "#adbfcb"}">{tick}</text>')
            parts.append(f'<g data-tick="{tick}">')
            for slot in slots:
                fill = (GOLD if hot else color) if row[slot % size] else DARK
                parts.append(f'<rect x="{x+slot*CELL-12}" y="{y-8}" width="24" height="16" rx="3" fill="{fill}"/>')
            parts.append('</g>')
        landings = '    '.join(f'{step:+d} → {centered(step, size):+d}' for step in (-8, 8))
        parts.append(f'<text x="{x}" y="443" text-anchor="middle" fill="{GOLD}" font-size="14">{landings}</text></g>')
    parts.append(f'''<path d="M40 465H736" stroke="#3b505e"/>
<text x="40" y="492" fill="{LIGHT}" font-size="13">At tick 8, all walks cancel in pairs except eight left and eight right.</text>
<text x="40" y="514" fill="#adbfcb" font-size="13">On seven slots, +8 wraps to +1. On nine, +8 wraps to -1.</text>
<text x="40" y="536" fill="#adbfcb" font-size="13">Both rings get the same two neighbors back, just in opposite order.</text>
</g></svg>''')
    return '\n'.join(parts) + '\n'


if __name__ == '__main__':
    print(svg(), end='')
