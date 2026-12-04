"""Follow fixed tie-breaking rules in Corner Lamps until dark or in a loop."""
from collections import Counter

from flat_paths import square_masks, survey
from greedy_paths import greedy_routes, path, print_path


def choices(boards, moves):
    """Use the first minimum in the given square order; stop at dark."""
    return {board: min((board ^ move for move in moves), key=int.bit_count)
            for board in boards if board}


def classify(next_board):
    """Return the eventual cycle (empty for darkness) for each start."""
    outcome = {0: ()}
    for start in next_board:
        visit = {}
        board = start
        while board not in outcome and board not in visit:
            visit[board] = len(visit)
            board = next_board[board]
        if board in outcome:
            end = outcome[board]
        else:
            cycle = list(visit)[visit[board]:]
            pivot = cycle.index(min(cycle))
            end = tuple(cycle[pivot:] + cycle[:pivot])
        outcome.update(dict.fromkeys(visit, end))
    return outcome


def report():
    n = 5
    boards = survey(n)
    moves = square_masks(n)
    first = choices(boards, moves)
    last = choices(boards, moves[::-1])
    first_result, last_result = classify(first), classify(last)
    print(f'{n} x {n}: {len(boards):,} clearable boards (including all-off)')
    for label, result in [('First', first_result), ('Last', last_result)]:
        basins = Counter(result.values())
        clears = basins.pop((), 0)
        print(f'{label} on ties: {clears:,} clear, {len(boards)-clears:,} loop; '
              f'{len(basins):,} distinct loops, lengths {sorted(set(map(len, basins)))}')
    both = sum(bool(first_result[b] and last_result[b]) for b in boards)
    print(f'Loop under both rules: {both:,}')
    example = min((b for b in first if first_result[b] and not last_result[b]
                   and first[first[b]] == b), key=lambda b: (b.bit_count(), b))
    print('Smallest lit count on an immediate first-rule loop that last-rule clears:')
    for row in range(n):
        print(''.join('#' if example & (1 << (row*n+col)) else '.' for col in range(n)))
    print_path('First-rule loop', [example, first[example], example], n)
    routes = greedy_routes(boards, moves)
    print_path('Shortest greedy escape', path(routes, example), n)
    tour = [example]
    while tour[-1]:
        tour.append(last[tour[-1]])
    print_path('Last-rule route', tour, n)


if __name__ == '__main__':
    report()
