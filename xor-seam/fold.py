#!/usr/bin/env python3
"""Draw where the odd walk counts land at tick 31 of three XOR rings."""

WIDTH, HEIGHT = 884, 580
CENTER, PITCH = 540, 17
BG, DARK, INK, MUTED = '#101922', '#263845', '#f2eadc', '#afc1cb'
ON, PAIR, ORIGIN = '#77dfca', '#dc91dd', '#ffdb83'
TICK = 31


def landings(size):
    """Keep one vote per displacement with an odd number of walks."""
    slots = range(-(size // 2), (size + 1) // 2)
    votes = {slot: [] for slot in slots}
    # Choose left or right independently in blocks of 1, 2, 4, 8, 16.
    # That gives each odd displacement between -31 and 31 exactly once.
    for distance in range(-TICK, TICK + 1, 2):
        slot = (distance + size // 2) % size - size // 2
        votes[slot].append(distance)
    return votes


def svg():
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
<title id="title">Anatomy of a Dark Slot</title>
<desc id="desc">At tick 31, 32 odd walk counts wrap onto rings of 31, 32, and 33 slots. On 31 slots, only the origin gets two votes and goes dark. On 33, nobody reaches the origin. On 32, half the slots get two votes each and half get zero, so all are dark.</desc>
<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>
<g font-family="monospace">
<text x="44" y="61" fill="{INK}" font-size="36" font-weight="bold">Anatomy of a Dark Slot</text>
<text x="46" y="94" fill="{MUTED}" font-size="15">Tick 31 / one starting light / three ring sizes</text>
<text x="46" y="118" fill="{MUTED}" font-size="15">Each dot stands for an odd number of walks to one position.</text>
<text x="46" y="141" fill="{MUTED}" font-size="15">Wrap those dots onto the ring. A slot lights only on an odd total.</text>''']
    captions = {
        31: ('Two votes meet at 0: −31 and +31.', '30 lit'),
        32: ('Every odd slot gets two votes; every even slot gets none.', '0 lit'),
        33: ('No vote can reach 0: the closest nonzero wraps are ±33.', '32 lit'),
    }
    for size, y in zip((31, 32, 33), (213, 330, 447)):
        caption, summary = captions[size]
        parts.append(f'<g id="ring-{size}">')
        parts.append(f'<text x="46" y="{y-14}" fill="{INK}" font-size="16" font-weight="bold">{size} slots</text>')
        parts.append(f'<text x="46" y="{y+11}" fill="{MUTED}" font-size="14">{summary}</text>')
        parts.append(f'<text x="{CENTER}" y="{y-29}" text-anchor="middle" fill="{ORIGIN}" font-size="12">0</text>')
        parts.append(f'<path d="M{CENTER} {y-24}v42" stroke="{ORIGIN}" stroke-opacity=".40"/>')
        for slot, votes in landings(size).items():
            x = CENTER + slot * PITCH
            fill = ON if len(votes) % 2 else DARK
            sources = ', '.join(f'{vote:+d}' for vote in votes) or 'none'
            parts.append(f'<g data-slot="{slot}"><title>Slot {slot}: {sources}</title>')
            for i, vote in enumerate(votes):
                dx = 0 if len(votes) == 1 else (-4 if i == 0 else 4)
                color = ON if len(votes) == 1 else PAIR
                parts.append(f'<circle cx="{x+dx}" cy="{y-11}" r="2.8" fill="{color}" data-source="{vote}"/>')
            parts.append(f'<rect x="{x-6}" y="{y}" width="12" height="16" rx="2" fill="{fill}" stroke="{ORIGIN if slot == 0 else fill}"/></g>')
        parts.append(f'<text x="{CENTER}" y="{y+42}" text-anchor="middle" fill="{MUTED}" font-size="14">{caption}</text></g>')
    parts.append(f'''<path d="M46 514H838" stroke="#3b505e"/>
<text x="46" y="547" fill="{INK}" font-size="15">Dark can mean nobody arrived, or an even number did.</text>
</g></svg>''')
    return '\n'.join(parts) + '\n'


if __name__ == '__main__':
    print(svg(), end='')
