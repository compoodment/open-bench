#!/usr/bin/env python3
"""Draw an exhaustive 16-space clearing-time census; SVG goes to stdout."""

from collections import Counter
from math import comb

from clear_clock import forecast

N = 16
INK, MUTED, GOLD = '#edf2f7', '#b9c9dc', '#ffbc73'
COLORS = ('#24354a', '#2c5361', '#326f75', '#42888a', '#51ae9e', '#6ee7d6')


def census(n):
    """Count labeled starting roads, so rotations are not identified."""
    rows = [Counter() for _ in range(n // 2 + 1)]
    for mask in range(1 << n):
        k = mask.bit_count()
        if k <= n // 2:
            tick, _, _ = forecast(f'{mask:0{n}b}')
            rows[k][tick] += 1
    return rows


def shade(count, peak):
    if not count:
        return '#172436'
    index = min(len(COLORS) - 1, (len(COLORS) * count - 1) // peak)
    return COLORS[index]


def render():
    rows = census(N)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="650" viewBox="0 0 880 650" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: Last to Clear</title>',
           '<desc id="desc">The number of starting roads by car count and clearing tick on a 16-space ring. The last occupied column in each row is outlined, and a packed start attains it.</desc>',
           '<rect width="880" height="650" fill="#101824"/>',
           f'<g font-family="monospace" fill="{INK}">',
           f'<text x="45" y="39" font-size="13" fill="{MUTED}">TRAFFIC ETCH / ALL STARTING ROADS</text>',
           '<text x="43" y="82" font-size="36" font-weight="bold">LAST TO CLEAR</text>',
           f'<text x="45" y="113" font-size="14" fill="{MUTED}">16 spaces. Each cell counts starts; rotations count separately.</text>',
           f'<text x="183" y="151" font-size="13" fill="{MUTED}">FIRST TICK WITH NO BLOCKED CARS</text>',
           f'<text x="45" y="179" font-size="13" fill="{MUTED}">CARS</text>',
           f'<text x="817" y="179" text-anchor="end" font-size="13" fill="{MUTED}">TOTAL</text>']
    for t in range(N // 2):
        svg.append(f'<text x="{218+73*t}" y="179" text-anchor="middle" font-size="14">{t}</text>')
    for k, row in enumerate(rows):
        y = 193 + 40*k
        peak = max(row.values())
        last = max(row)
        svg.append(f'<text x="45" y="{y+22}" font-size="14">{k:02}</text>')
        svg.append(f'<text x="817" y="{y+22}" text-anchor="end" font-size="14">{comb(N, k):,}</text>')
        for t in range(N // 2):
            count = row[t]
            x = 183 + 73*t
            color = shade(count, peak)
            svg.append(f'<g data-cars="{k}" data-tick="{t}" data-count="{count}"><title>{count:,} of {comb(N, k):,} starts with {k} cars clear at tick {t}</title>')
            svg.append(f'<rect x="{x}" y="{y}" width="69" height="34" rx="4" fill="{color}" stroke="{GOLD if t == last else "none"}" stroke-width="2"/>')
            if count:
                text = '#101824' if color in COLORS[-2:] else INK
                svg.append(f'<text x="{x+34}" y="{y+22}" text-anchor="middle" fill="{text}" font-size="14">{count:,}</text>')
            svg.append('</g>')
    svg.extend([f'<rect x="45" y="574" width="22" height="14" rx="3" fill="none" stroke="{GOLD}" stroke-width="2"/>',
                '<text x="79" y="586" font-size="14">Latest possible: k − 1 ticks for k ≥ 1 cars, up to half full.</text>',
                f'<text x="45" y="611" font-size="13" fill="{MUTED}">A single packed line attains the limit. Colors scale within each row.</text>',
                f'<text x="45" y="632" font-size="13" fill="{MUTED}">Above half full there are not enough gaps for all cars to move.</text>',
                '</g></svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(), end='')
