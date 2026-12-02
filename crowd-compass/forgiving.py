"""Draw the four possible greedy rallies in the comb-like 3 × 4 maze."""

from grid_study import HEIGHT, WIDTH, board, controls, greedy_options, walls, walk


# Every vertical passage is open; horizontal passages exist only on the spine.
SPINE = tuple((a, b) for a, b in walls(WIDTH, HEIGHT)
              if b - a == WIDTH or a // WIDTH == b // WIDTH == 1)


def rallies(moves):
    """List all moving greedy words, rejecting any reachable cycle or dead end."""
    def visit(state, path, seen):
        if len(state) == 1:
            yield path
            return
        if state in seen:
            raise ValueError('A moving greedy route cycles')
        choices = [(letter, target) for letter, target in greedy_options(moves, state).items()
                   if target != state]
        if not choices:
            raise ValueError('A moving greedy route stalls')
        for letter, target in choices:
            yield from visit(target, path + letter, seen | {state})

    return tuple(sorted(visit(frozenset(range(WIDTH * HEIGHT)), '', set())))


def plate():
    moves = controls(WIDTH, HEIGHT, SPINE)
    words = rallies(moves)
    start = frozenset(range(WIDTH * HEIGHT))
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="493" viewBox="0 0 920 493" role="img" aria-labelledby="title desc">',
           '<title id="title">The Forgiving Maze</title>',
           '<desc id="desc">Two of the four six-command greedy routes. The fourth picture in each row shows the crowd moving back to the middle row without merging. Every moving greedy tie-break reaches one group.</desc>',
           '<rect width="920" height="493" fill="#191d30"/>',
           '<g fill="#f2eadc" font-family="sans-serif">',
           '<text x="30" y="54" font-size="38" font-weight="bold">The Forgiving Maze</text>',
           '<text x="32" y="82" font-size="17">In this maze, every moving greedy route gathers the crowd in six commands.</text>',
           '<text x="32" y="110" font-size="14" fill="#ffbb77">GOLD: FOUR GROUPS MOVE TO THE MIDDLE ROW WITHOUT MERGING.</text>']
    for word, y in ((words[0], 146), (words[-1], 281)):
        for i, state in enumerate(walk(moves, start, word)):
            x = 33 + 125*i
            color = '#ffbb77' if i == 3 else '#83ead0'
            out.extend(board(SPINE, state, x, y, 22, color))
            action = word[i-1] if i else 'Start'
            out.append(f'<text x="{x+44}" y="{y+89}" text-anchor="middle" font-size="15" fill="{color}">{action} · {len(state)}</text>')
            if i:
                out.append(f'<path d="M{x-28} {y+33}h19m-5 -4l5 4l-5 4" fill="none" stroke="{color}"/>')
    out.extend(['<path d="M32 395H888" stroke="#575970"/>',
                f'<text x="32" y="427" font-size="16">Only four words: {"   /   ".join(words)}. The vertical and horizontal choices are independent.</text>',
                '<text x="32" y="453" font-size="16">First compress into one row, then return to the middle. Once there, every greedy move merges a group.</text>',
                '</g>', '</svg>'])
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    print(plate(), end='')
