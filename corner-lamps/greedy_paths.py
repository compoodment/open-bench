"""How much does insisting on the biggest immediate drop cost?"""
from collections import Counter, deque

from flat_paths import follow, square_label, square_masks, survey


def greedy_routes(boards, moves):
    """Return {board: (distance, next_board)} for boards with a greedy exit.

    A move must leave as few lamps lit as any single move from that board,
    and cannot brighten it. Ties are open; stop as soon as the board is dark.
    The supplied boards must be the full clearable component.
    """
    floor = {board: min((board ^ move).bit_count() for move in moves)
             for board in boards if board}
    routes = {0: (0, None)}
    queue = deque([0])
    while queue:
        dest = queue.popleft()
        weight = dest.bit_count()
        distance = routes[dest][0] + 1
        for move in moves:
            start = dest ^ move
            if start not in routes and floor[start] == weight <= start.bit_count():
                routes[start] = (distance, dest)
                queue.append(start)
    return routes


def path(routes, start):
    while start is not None:
        yield start
        start = routes[start][1]


def print_path(label, boards, n):
    boards = list(boards)
    weights = ' -> '.join(str(board.bit_count()) for board in boards)
    flips = ', '.join(square_label(a ^ b, n) for a, b in zip(boards, boards[1:]))
    print(f'{label}: {weights}')
    print(f'  Squares: {flips}')


def report(n=5):
    baseline = survey(n)
    greedy = greedy_routes(baseline, square_masks(n))
    penalty = {board: distance - baseline[board].distance
               for board, (distance, _) in greedy.items()}
    print(f'{n} x {n}: {len(baseline):,} clearable boards (including all-off)')
    print(f'No greedy route: {len(baseline) - len(greedy):,}')
    print('Extra moves, with the best possible greedy tie-breaking:')
    for extra, count in sorted(Counter(penalty.values()).items()):
        print(f'  {extra}: {count:,}')
    worst = max(penalty.values())
    start = min(board for board, extra in penalty.items() if extra == worst)
    print(f'Example costing {worst} extra moves:')
    for row in range(n):
        print(''.join('#' if start & (1 << (row*n+col)) else '.' for col in range(n)))
    print_path('Shortest non-brightening route', follow(baseline, start), n)
    print_path('Best greedy route', path(greedy, start), n)


if __name__ == '__main__':
    report()