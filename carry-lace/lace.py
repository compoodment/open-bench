#!/usr/bin/env python3
"""Draw an SVG atlas of carries in unsigned binary addition."""

import argparse
from collections import Counter


COLORS = ('#243447', '#2f6370', '#388e8b', '#64b999', '#bdd584',
          '#f5cb6b', '#f69456', '#f25f5c')
LEFT, TOP, SIDE = 64, 124, 512


def carry_mask(a, b, bits):
    """Bit i is set when column i sends a carry, even at overflow."""
    incoming = mask = 0
    for col in range(bits):
        incoming = (((a >> col) & 1) + ((b >> col) & 1) + incoming) // 2
        mask |= incoming << col
    return mask


def carries(a, b, bits):
    return carry_mask(a, b, bits).bit_count()


def longest_run(mask):
    length = 0
    while mask:
        mask &= mask >> 1  # Shorten each run by one bit.
        length += 1
    return length


def render(bits, runs=False):
    n = 1 << bits
    step = SIDE // n
    counts = Counter()
    sample = n // 2 - 1
    examples = ([(7, 1), (21, 21)] if bits >= 5 else
                [(3, 1), (5, 5)] if bits >= 3 else [(3, 1)])
    name = 'Carry Lace: Longest Run' if runs else 'Carry Lace'
    measure = ('the longest uninterrupted run of columns that send a carry' if runs
               else 'the number of columns that send a carry')
    width, height = 872, 711
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{name}</title>',
        f'<desc id="desc">Grid of ordered binary additions, colored by {measure}. Values increase down the rows and right across the columns.</desc>',
        '<rect width="100%" height="100%" fill="#121a25"/>',
        '<g fill="#f2eee3" font-family="monospace">',
        f'<text x="64" y="60" font-size="36" font-weight="bold">{name.upper()}</text>',
        f'<text x="65" y="88" font-size="15" fill="#c4d2df">Every ordered sum of two {bits}-bit numbers</text>',
        '<text x="320" y="112" text-anchor="middle" font-size="13">b →</text>',
        '<text x="17" y="380" font-size="13">a ↓</text>',
    ]
    for i in sorted({0, n // 4, n // 2, n - 1}):
        pos = step * i + step // 2
        lines.append(f'<text x="{LEFT + pos}" y="655" text-anchor="middle" font-size="12">{i}</text>')
        lines.append(f'<text x="56" y="{TOP + pos + 4}" text-anchor="end" font-size="12">{i}</text>')
    lines.extend(['</g>', '<g shape-rendering="crispEdges">'])
    for a in range(n):
        for b in range(n):
            mask = carry_mask(a, b, bits)
            total = mask.bit_count()
            c = longest_run(mask) if runs else total
            counts[c] += 1
            detail = f'{total} carries'
            if runs:
                detail += f'; longest run {c}; carry mask {mask:0{bits}b}'
            lines.append(f'<rect x="{LEFT + step*b}" y="{TOP + step*a}" width="{step}" height="{step}" fill="{COLORS[c]}"><title>{a} + {b} = {a+b}; {detail}</title></rect>')
    lines.append('</g>')
    # Outline the example without covering the cell center, even at 7 bits.
    marks = ('#fff', '#dcabff')
    for (a, b), ink in zip(examples if runs else [(sample, 1)], marks):
        lines.append(f'<rect x="{LEFT+step*b}" y="{TOP+step*a}" width="{step}" height="{step}" fill="none" stroke="{ink}" stroke-width="1" pointer-events="none"/>')
    heading = 'LONGEST RUN / PAIRS' if runs else 'CARRIES / PAIRS'
    lines += ['<g fill="#f2eee3" font-family="monospace" font-size="14">',
              f'<text x="606" y="137" font-weight="bold">{heading}</text>']
    for c in range(bits + 1):
        y = 163 + 26 * c
        lines.extend([f'<rect x="606" y="{y-13}" width="17" height="17" fill="{COLORS[c]}"/>',
                      f'<text x="636" y="{y}">{c}  /  {counts[c]:,}</text>'])
    if runs:
        lines.append('<text x="606" y="397" font-weight="bold">THE BOXED SUMS</text>' if len(examples) == 2
                     else '<text x="606" y="397" font-weight="bold">THE BOXED SUM</text>')
        for i, ((a, b), ink) in enumerate(zip(examples, marks)):
            y = 425 + 76 * i
            mask = carry_mask(a, b, bits)
            lines.extend([
                f'<text x="606" y="{y}" fill="{ink}">{a} + {b} = {a+b}</text>',
                f'<text x="606" y="{y+22}">Carry mask: {mask:0{bits}b}</text>',
                f'<text x="606" y="{y+44}">{mask.bit_count()} total; longest run {longest_run(mask)}</text>',
            ])
        lines.extend([
            '<text x="606" y="598" fill="#c4d2df">Each 1 means that column</text>',
            '<text x="606" y="619" fill="#c4d2df">sends a carry to its left.</text>',
            '<text x="64" y="688" fill="#c4d2df">Hover a square to see both counts and the carry mask.</text>',
            '</g></svg>',
        ])
        return '\n'.join(lines)
    lines.extend([
        '<text x="606" y="397" font-weight="bold">THE BOXED SUM</text>',
        f'<text x="606" y="425">{sample} + 1 = {sample+1}</text>',
        f'<text x="606" y="450">  {sample:0{bits}b}</text>',
        f'<text x="606" y="471">+ {1:0{bits}b}</text>',
        '<path d="M606 478h90" stroke="#a8b7c5"/>',
        f'<text x="606" y="498">  {sample+1:0{bits}b}</text>',
        f'<text x="606" y="527">{bits-1} carries in a row.</text>',
        '<text x="606" y="577" fill="#c4d2df">The top bit can carry</text>',
        '<text x="606" y="598" fill="#c4d2df">out of the grid of bits;</text>',
        '<text x="606" y="619" fill="#c4d2df">that carry counts too.</text>',
        '<text x="64" y="688" fill="#c4d2df">Hover a square to read the sum.</text>',
        '</g></svg>',
    ])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bits', type=int, choices=range(2, 8), default=6)
    parser.add_argument('--runs', action='store_true', help='color by the longest consecutive run of carries')
    args = parser.parse_args()
    print(render(args.bits, runs=args.runs))


if __name__ == '__main__':
    main()
