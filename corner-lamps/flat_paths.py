"""Count the level moves needed by shortest non-brightening Corner Lamps routes."""

from collections import Counter, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Route:
    distance: int
    flats: int | None
    next_board: int | None


def square_masks(n):
    """Grid-aligned square masks in row-major bit order."""
    return tuple((1 << (r*n+c)) | (1 << (r*n+c+d)) |
                 (1 << ((r+d)*n+c)) | (1 << ((r+d)*n+c+d))
                 for r in range(n) for c in range(n)
                 for d in range(1, n-max(r, c)))


def survey(n=5):
    moves = square_masks(n)
    routes = {0: Route(0, 0, None)}
    queue = deque([0])
    while queue:
        board = queue.popleft()
        weight = board.bit_count()
        route = routes[board]
        distance = route.distance + 1
        for move in moves:
            neighbor = board ^ move
            prior = routes.get(neighbor)
            if prior is not None and prior.distance != distance:
                continue
            # Reverse search: going FROM neighbor TO board must not brighten.
            neighbor_weight = neighbor.bit_count()
            if route.flats is not None and weight <= neighbor_weight:
                flats = route.flats + (weight == neighbor_weight)
                if prior is None or prior.flats is None or flats < prior.flats:
                    routes[neighbor] = Route(distance, flats, board)
            elif prior is None:
                routes[neighbor] = Route(distance, None, None)
            if prior is None:
                queue.append(neighbor)
    return routes


def follow(routes, start):
    """Yield the starting board and each board on a certified shortest route."""
    if routes[start].flats is None:
        raise ValueError('no shortest route without brightening')
    while start is not None:
        yield start
        start = routes[start].next_board


def report(n=5):
    routes = survey(n)
    hist = Counter(route.flats for route in routes.values())
    print(f'{n} x {n}: {len(routes):,} reachable boards (including all-off)')
    print(f'Maximum shortest distance: {max(r.distance for r in routes.values())}')
    print(f'No shortest non-brightening route: {hist.pop(None, 0):,}')
    print('Minimum flat moves on a shortest non-brightening route:')
    for flats, count in sorted(hist.items()):
        print(f'  {flats}: {count:,}')
    if hist:
        # Prefer the fewest lamps among the boards with the largest flat cost.
        most = max(hist)
        start = min((board for board, route in routes.items() if route.flats == most),
                    key=lambda board: (board.bit_count(), board))
        print('A board that needs the most flat moves:')
        for r in range(n):
            print(''.join('#' if start & (1 << (r*n+c)) else '.' for c in range(n)))
        path = list(follow(routes, start))
        print('Lamp counts:', ' -> '.join(str(board.bit_count()) for board in path))
        print('Squares:', ', '.join(square_label(a ^ b, n) for a, b in zip(path, path[1:])))


def square_label(mask, n):
    first = (mask & -mask).bit_length() - 1
    last = mask.bit_length() - 1
    return '-'.join(f'{chr(65+i%n)}{1+i//n}' for i in (first, last))


if __name__ == '__main__':
    report()
