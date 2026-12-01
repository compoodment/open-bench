#!/usr/bin/env python3
"""Draw two 36-slot rhythms that match every directed triple count.

The even motif repeats every 12 slots and the odd motif every 18. On
its own parity, each motif hits exactly once per class modulo 6 in
its period, even after shifting the even motif two slots.

For a mixed triple, first fix a residue of the start modulo the period
of the component supplying two hits. If that pair fits, there are
36 / period starts in that residue. At the third offset they visit
all residues of the other period in one class modulo gcd(12, 18) = 6.
That gives one hit if the third offset lands on the right parity,
and none otherwise. Shifting the pair together preserves the number
of fitting residues and their parity; shifting the singleton preserves
its one-hit-per-class rule. Pure triples are unchanged by rotation.
"""

N = 36
EVEN = (0, 2, 4)
ODD = (1, 3, 11)
WITNESS = (0, 1, 2, 3)


def tracks(shift):
    return (frozenset(x for x in range(N) if (x - shift) % 12 in EVEN),
            frozenset(x for x in range(N) if x % 18 in ODD))


def starts(hits, offsets):
    return tuple(x for x in range(N) if all((x + d) % N in hits for d in offsets))


def plate():
    ink, muted, teal, purple, gold, rest = '#f9eee2', '#adbed4', '#79e5d6', '#d2adff', '#ffd17c', '#47566f'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="489" viewBox="0 0 900 489" role="img" aria-labelledby="title desc">',
           '<title id="title">Double Meter</title>',
           '<desc id="desc">Two thirty-six-slot rhythms have identical directed triple counts. The even track shifts two slots; the odd track stays fixed. Four consecutive hits occur at starts zero and one in A, but only at one in B.</desc>',
           '<rect width="900" height="489" rx="18" fill="#141c2b"/>']

    def text(x, y, value, size=15, color=ink, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="monospace" text-anchor="{anchor}">{value}</text>')

    def px(slot):
        return 101 + 21 * slot

    text(32, 54, 'DOUBLE METER', 34)
    text(32, 84, 'Two 36-slot rhythms. Every directed three-hit count matches.', 17, muted)
    text(32, 108, 'The even track moves two slots; the odd track stays fixed.', 15, muted)
    for i in range(0, N, 6):
        text(px(i), 144, f'{i:02}', 13, muted, 'middle')
    for shift, label, top in ((0, 'A', 158), (2, 'B', 276)):
        even, odd = tracks(shift)
        svg.append(f'<g data-rhythm="{label}">')
        svg.append(f'<rect x="26" y="{top}" width="848" height="105" rx="10" fill="#1f2b3e"/>')
        text(45, top + 36, label, 25)
        for i in range(6, N, 6):
            x = px(i) - 10.5
            svg.append(f'<path d="M{x} {top+9}v51" stroke="#36465f"/>')
        for name, hits, color, y in (('even', even, teal, top+23), ('odd', odd, purple, top+46)):
            svg.append(f'<g data-track="{name}">')
            for i in range(N):
                active = i in hits
                svg.append(f'<circle data-slot="{i}" cx="{px(i)}" cy="{y}" r="{5 if active else 2}" fill="{color if active else rest}"/>')
            svg.append('</g>')
        for row, i in enumerate(starts(even | odd, WITNESS)):
            y = top + 66 + row * 14
            x = px(i) - 6
            svg.append(f'<path data-start="{i}" d="M{x} {y-4}v4h75v-4" fill="none" stroke="{gold}" stroke-width="2"/>')
        text(220, top + 79, 'Four in a row starts at: ' + ', '.join(map(str, starts(even | odd, WITNESS))), 15, gold)
        svg.append('</g>')
    text(32, 421, 'TEAL repeats every 12 slots', 15, teal)
    text(336, 421, 'PURPLE repeats every 18 slots', 15, purple)
    text(32, 453, 'Triples cannot see the shift. Four consecutive hits can.', 16, muted)
    return '\n'.join(svg + ['</svg>', ''])


if __name__ == '__main__':
    print(plate(), end='')
