"""Try keeping one flip of memory when breaking Corner Lamps ties."""
from collections import Counter

from flat_paths import square_label, square_masks, survey
from greedy_paths import print_path


SIZE = 5
# Promote these three squares ahead of the normal first-square order.
PROMOTED = ('A1-C3', 'A3-C5', 'A2-C4')
EXAMPLE = sum(1 << i for i in (0, 2, 5, 7))


def orders():
    first = square_masks(SIZE)
    by_label = {square_label(m, SIZE): m for m in first}
    prefix = [by_label[label] for label in PROMOTED]
    yield 'First', first
    yield 'Last', first[::-1]
    yield 'Promoted', prefix + [m for m in first if m not in prefix]


def best_two(boards, order):
    """Store the first two tied best masks, repeating the first if unique."""
    options = {}
    for board in boards:
        if not board:
            continue
        best, first, second = -1, 0, 0
        for mask in order:
            score = (board & mask).bit_count()
            if score > best:
                best, first, second = score, mask, mask
            elif score == best and second == first:
                second = mask
        options[board] = first, second
    return options


def walk(start, options):
    """Return the board trace and the repeated state's first index (or None)."""
    board, previous = start, 0
    trace, seen = [], {}
    while board and (board, previous) not in seen:
        seen[board, previous] = len(trace)
        trace.append(board)
        first, second = options[board]
        previous = second if previous == first else first
        board ^= previous
    trace.append(board)
    return trace, seen.get((board, previous))


def census(boards, options):
    outcomes = Counter()
    longest_clear = 0
    for start in boards:
        trace, repeated = walk(start, options)
        moves = len(trace) - 1
        if repeated is None:
            outcomes[0] += 1
            longest_clear = max(longest_clear, moves)
        else:
            outcomes[moves - repeated] += 1
    return outcomes, longest_clear


def report():
    boards = survey(SIZE)
    print(f'{SIZE} x {SIZE}: {len(boards):,} clearable starts (including all-off)')
    for label, order in orders():
        options = best_two(boards, order)
        counts, longest = census(boards, options)
        clears = counts.pop(0, 0)
        loops = ', '.join(f'{length}-move: {count:,}' for length, count in sorted(counts.items()))
        print(f'{label}: {clears:,} clear, {len(boards)-clears:,} loop; '
              f'longest clear {longest} moves; loop lengths ({loops or "none"})')
    trace, repeated = walk(EXAMPLE, options)
    print('Four-lamp example under the promoted order:')
    for row in range(SIZE):
        print(''.join('#' if EXAMPLE & (1 << (row*SIZE+col)) else '.' for col in range(SIZE)))
    print_path('First circuit (returns to the starting board with a move remembered)',
               trace[:trace.index(EXAMPLE, 1)+1], SIZE)
    print_path('Repeated-state cycle', trace[repeated:], SIZE)


if __name__ == '__main__':
    report()
