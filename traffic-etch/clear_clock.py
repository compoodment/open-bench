#!/usr/bin/env python3
"""Predict traffic clearing from the starting ring, with no simulation ticks."""

import argparse
import json
from dataclasses import dataclass

from jam_peel import START, pairs


@dataclass(frozen=True, order=True)
class Meeting:
    tick: int
    gap: int
    car: int


def forecast(bits):
    """Return (first tick with no blocked cars, meetings, remaining car pairs).

    In the frame traveling left with the car pairs, the gaps advance by two.
    Walk each orbit of +2. Scan from a minimum prefix of gap (+1) and
    car (-1) counts, so the stack can match across the road seam without a
    second lap. Ignore empty slots except when measuring distance.
    """
    n = len(bits)
    if n < 2 or any(bit not in '01' for bit in bits):
        raise ValueError('ring must contain at least two 0/1 slots')
    cars, gaps = pairs(bits)
    meetings, survivors = [], []
    lanes = 2 if n % 2 == 0 else 1
    length = n // lanes
    for start in range(lanes):
        marks = [(step, slot, 1 if slot in gaps else -1)
                 for step in range(length)
                 if (slot := (start + 2 * step) % n) in gaps or slot in cars]
        balance = lowest = cut = 0
        for index, (_, _, sign) in enumerate(marks, start=1):
            balance += sign
            if balance < lowest:
                lowest, cut = balance, index
        stack = []
        for lap, section in enumerate((marks[cut:], marks[:cut])):
            for step, slot, sign in section:
                distance = step + length * lap
                if sign == 1:
                    stack.append((distance, slot))
                elif stack:
                    earlier, gap = stack.pop()
                    meetings.append(Meeting(distance - earlier, gap, slot))
                else:
                    survivors.append(slot)
    # Sort for presentation; matching itself visits each slot only once per pass.
    meetings.sort()
    return (None if survivors else max((m.tick for m in meetings), default=0),
            meetings, sorted(survivors))


def render():
    clear, meetings, _ = forecast(START)
    cars, gaps = pairs(START)
    ink, muted, gold, blue = '#edf2f7', '#b9c9dc', '#ffbc73', '#a8bbff'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="500" viewBox="0 0 920 500" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: The Clearing Clock</title>',
           f'<desc id="desc">The starting markers are shown in two lanes. Six arcs pair the approaching markers. The longest takes {clear} ticks.</desc>',
           '<rect width="920" height="500" fill="#101824"/>',
           f'<g font-family="monospace" fill="{ink}">',
           f'<text x="45" y="39" font-size="13" fill="{muted}">TRAFFIC ETCH / NO TIME STEPS</text>',
           '<text x="43" y="82" font-size="36" font-weight="bold">THE CLEARING CLOCK</text>',
           f'<text x="45" y="113" font-size="14" fill="{muted}">Hold the car pairs still. The empty pairs move two spaces per tick.</text>']
    for lane, y in enumerate((236, 384)):
        svg.extend([f'<rect x="44" y="{y-95}" width="832" height="128" rx="8" fill="#172436"/>',
                    f'<text x="60" y="{y-70}" font-size="12" fill="{muted}">{("EVEN", "ODD")[lane]} SLOTS</text>',
                    f'<path d="M159 {y}H847" stroke="#344762"/>'])
        for m in meetings:
            if m.car % 2 != lane:
                continue
            x1, x2 = (169 + 44 * (slot // 2) for slot in (m.gap, m.car))
            middle = (x1 + x2) // 2
            rise = 24 + 6 * m.tick
            color = gold if m.tick == clear else muted
            svg.extend([f'<path data-gap="{m.gap}" data-car="{m.car}" data-tick="{m.tick}" d="M{x1} {y}Q{middle} {y-2*rise} {x2} {y}" fill="none" stroke="{color}" stroke-width="{2.8 if m.tick == clear else 1.4}"><title>Empty pair at {m.gap} meets car pair at {m.car} on tick {m.tick}</title></path>',
                        f'<text x="{middle}" y="{y-rise-6}" text-anchor="middle" fill="{color}" font-size="12">{m.tick}t</text>'])
        for slot in range(lane, len(START), 2):
            x = 169 + 44 * (slot // 2)
            if slot in cars:
                svg.append(f'<rect data-slot="{slot}" data-kind="11" x="{x-5}" y="{y-5}" width="10" height="10" rx="1" fill="{gold}"/>')
            elif slot in gaps:
                svg.append(f'<circle data-slot="{slot}" data-kind="00" cx="{x}" cy="{y}" r="5" fill="{blue}"/>')
            else:
                svg.append(f'<circle cx="{x}" cy="{y}" r="2" fill="#5a6e89"/>')
            svg.append(f'<text x="{x}" y="{y+22}" text-anchor="middle" font-size="11" fill="{muted}">{slot:02}</text>')
    svg.extend([f'<circle cx="51" cy="443" r="5" fill="{blue}"/>',
                '<text x="64" y="448" font-size="13">00  empty pair</text>',
                f'<rect x="233" y="438" width="10" height="10" rx="1" fill="{gold}"/>',
                '<text x="252" y="448" font-size="13">11  car pair</text>',
                f'<text x="872" y="448" text-anchor="end" font-size="15" fill="{gold}">ALL CARS CAN MOVE AT TICK {clear}</text>',
                f'<text x="45" y="475" font-size="13" fill="{muted}">Match the nearest unmatched empty pair behind each car pair, within its lane.</text>',
                '</g></svg>'])
    return '\n'.join(svg) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ring', nargs='?', help='0/1 occupancy string; omit for the example SVG')
    args = parser.parse_args()
    if args.ring is None:
        print(render(), end='')
        return
    try:
        clear, meetings, survivors = forecast(args.ring)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps({'clear_tick': clear, 'meetings': [vars(m) for m in meetings],
                      'surviving_car_pair_start_slots': survivors}, indent=2))


if __name__ == '__main__':
    main()
