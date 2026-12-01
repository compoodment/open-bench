#!/usr/bin/env python3
"""Count half-full clearing times without enumerating roads; draw SVG to stdout."""

from math import comb

BG, INK, MUTED = '#101824', '#edf2f7', '#b9c9dc'
SERIES = ((8, '#ffbc73'), (32, '#6ee7d6'), (128, '#c2a9fa'))


def clearing_counts(k):
    """Exact labeled-road counts indexed by clearing tick, for k cars in 2k slots."""
    if k < 1:
        raise ValueError('need at least one car')
    shapes = [0] + [comb(2*j - 2, j - 1) // j for j in range(1, k + 1)]
    counts = []
    previous = 0
    for cap in range(1, k + 1):
        # Ways to complete an ordered list of excursions, each at most cap cars.
        tail = [1] + [0]*k
        for m in range(1, k + 1):
            tail[m] = sum(shapes[j] * tail[m-j] for j in range(1, min(m, cap) + 1))
        # Weight a road rooted at a minimum by the first excursion's length.
        # Summed over all minima on any given road, those lengths total k.
        rooted = sum(j * shapes[j] * tail[k-j] for j in range(1, cap + 1))
        cumulative = 2 * rooted  # 2k possible root slots, then divide by k
        counts.append(cumulative - previous)  # longest excursion cap => tick cap-1
        previous = cumulative
    return tuple(counts)


def render():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="495" viewBox="0 0 900 495" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: Against the Deadline</title>',
           '<desc id="desc">Clearing-time distributions for rings of 16, 64, and 256 slots, all half full. Over half of each set takes the full time, and nearly two thirds finish at most one tick early.</desc>',
           f'<rect width="900" height="495" fill="{BG}"/>',
           f'<g font-family="monospace" fill="{INK}">',
           f'<text x="42" y="34" font-size="13" fill="{MUTED}">TRAFFIC ETCH / HALF-FULL RINGS</text>',
           '<text x="40" y="77" font-size="36" font-weight="bold">AGAINST THE DEADLINE</text>',
           f'<text x="42" y="106" font-size="14" fill="{MUTED}">Share of starting roads that clear 0, 1, 2, … ticks before their limit.</text>']
    for i, (k, color) in enumerate(SERIES):
        x = 420 + 144*i
        svg.extend([f'<rect x="{x}" y="130" width="12" height="12" fill="{color}"/>',
                    f'<text x="{x+18}" y="141" font-size="13">{2*k} SLOTS</text>'])
    base, scale = 381, 360
    for p in (0, 20, 40, 60):
        y = base - scale*p//100
        svg.extend([f'<path d="M77 {y}H854" stroke="#35465c"/>',
                    f'<text x="67" y="{y+4}" text-anchor="end" font-size="12" fill="{MUTED}">{p}%</text>'])
    for early in range(9):
        x = 92 + early*86
        label = '8+' if early == 8 else str(early)
        svg.append(f'<text x="{x+30}" y="404" text-anchor="middle" font-size="13">{label}</text>')
    foot = []
    for i, (k, color) in enumerate(SERIES):
        counts = clearing_counts(k)[::-1]
        total = comb(2*k, k)
        bins = [*(counts + (0,)*8)[:8], sum(counts[8:])]
        foot.append(f'{sum(counts[:2])/total:.1%}')
        for early, count in enumerate(bins):
            if not count:
                continue
            x = 92 + early*86 + i*21
            height = scale * count / total
            label = '8+' if early == 8 else str(early)
            svg.append(f'<rect class="bar" x="{x}" y="{base-height:.3f}" width="18" height="{height:.3f}" fill="{color}" data-slots="{2*k}" data-early="{early}" data-count="{count}"><title>{2*k} slots · {label} ticks early: {count:,} of {total:,} ({count/total:.2%})</title></rect>')
    svg.extend([f'<text x="42" y="446" font-size="15">Within one tick of the limit: {foot[0]} / {foot[1]} / {foot[2]}</text>',
                f'<text x="42" y="473" font-size="13" fill="{MUTED}">The limit is one fewer tick than there are cars. Rotations count separately.</text>',
                '</g></svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(), end='')
