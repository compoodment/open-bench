#!/usr/bin/env python3
"""Draw two half-full roads as gap profiles; SVG goes to stdout."""

from itertools import accumulate
from math import comb

BG, INK, MUTED, GOLD, TEAL = '#101824', '#edf2f7', '#b9c9dc', '#ffbc73', '#6ee7d6'


def profile(gaps):
    """For a half-full road, accumulate the difference from one hole per gap."""
    return tuple(accumulate((g - 1 for g in gaps), initial=0))[:-1]


def clearing_tick(heights):
    """The longest forward wait for a minimum in the cyclic profile."""
    floors = [i for i, h in enumerate(heights) if h == min(heights)]
    k = len(heights)
    return max(b - a - 1 for a, b in zip(floors, floors[1:] + [floors[0] + k]))


def latest_count(k):
    """Labeled half-full roads with exactly one minimum, for k >= 1."""
    return 2 * comb(2 * k - 2, k - 1)


def render():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="486" viewBox="0 0 880 486" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: The Only Valley</title>',
           '<desc id="desc">Two ring roads with the same gaps in different order. A profile with one lowest car clears at tick seven; a profile with several tied lowest cars clears at tick three.</desc>',
           f'<rect width="880" height="486" fill="{BG}"/>',
           f'<g font-family="monospace" fill="{INK}">',
           f'<text x="44" y="36" font-size="13" fill="{MUTED}">TRAFFIC ETCH / HALF-FULL RINGS</text>',
           '<text x="42" y="80" font-size="36" font-weight="bold">THE ONLY VALLEY</text>',
           f'<text x="44" y="110" font-size="14" fill="{MUTED}">Same gaps, different order. Gold marks the lowest points in each profile.</text>']
    for key, x, label, gaps in (
        ('single', 44, 'ONE LOWEST CAR', (2, 1, 1, 1, 1, 1, 1, 0)),
        ('tied', 458, 'FIVE TIED FOR LOWEST', (2, 1, 1, 0, 1, 1, 1, 1)),
    ):
        heights = profile(gaps)
        floor = min(heights)
        tick = clearing_tick(heights)
        cars = tuple(accumulate((g + 1 for g in gaps), initial=0))[:-1]
        svg.append(f'<g id="{key}" data-clear="{tick}">')
        svg.append(f'<rect x="{x}" y="138" width="378" height="222" rx="8" fill="#182639"/>')
        svg.append(f'<text x="{x+18}" y="168" font-size="16">{label}</text>')
        for slot in range(16):
            car = cars.index(slot) if slot in cars else None
            color = '#2c4057' if car is None else GOLD if heights[car] == floor else TEAL
            tip = f'Slot {slot}: empty' if car is None else f'Slot {slot}: car {car}, then {gaps[car]} empty slots'
            svg.append(f'<rect x="{x+18+21*slot}" y="185" width="17" height="13" rx="2" fill="{color}"><title>{tip}</title></rect>')
        px = lambda i: x + 24 + 44*i
        py = lambda h: 274 - 34*h
        svg.append(f'<path d="M{x+18} {py(floor)}h342" stroke="#55677d" stroke-dasharray="3 4"/>')
        points = ' '.join(f'{px(i)},{py(h)}' for i, h in enumerate(heights))
        svg.append(f'<polyline points="{points}" fill="none" stroke="{TEAL}" stroke-width="2"/>')
        svg.append(f'<path d="M{px(7)} {py(heights[-1])}L{px(8)} {py(heights[0])}" stroke="{TEAL}" stroke-dasharray="4 4"/>')
        for i, h in enumerate(heights):
            color = GOLD if h == floor else TEAL
            svg.append(f'<circle cx="{px(i)}" cy="{py(h)}" r="5" fill="{color}" data-car="{i}" data-height="{h}"><title>Car {i}: profile height {h}</title></circle>')
            svg.append(f'<text x="{px(i)}" y="298" text-anchor="middle" font-size="11" fill="{MUTED}">{i}</text>')
        svg.append(f'<text x="{x+18}" y="330" font-size="15">ALL CARS MOVE AT TICK {tick}</text></g>')
    svg.extend([f'<text x="44" y="391" font-size="14" fill="{MUTED}">From one car to the next, the profile rises by the gap size minus one.</text>',
                f'<text x="44" y="415" font-size="14" fill="{MUTED}">The dashed segment wraps back to car 0. Tied lows shorten the wait.</text>',
                f'<text x="44" y="456" font-size="16" fill="{GOLD}">{latest_count(8):,} of {comb(16, 8):,} starts have one lowest car and take all 7 ticks.</text>',
                '</g></svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(), end='')
