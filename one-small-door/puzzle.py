"""Draw a playable One Small Door card. Pass --answer for the solution."""
import argparse
from door import WIDTH, HEIGHT, EDGES, census, route

START, EXIT = 0, 6
X, Y, UNIT = 104, 214, 116
# One closed wall touches the exit and saves four steps, but another saves six.
EXIT_DOOR_MAZE = ((0, 1), (1, 5), (2, 3), (2, 6), (3, 7), (4, 5),
                  (4, 8), (6, 10), (7, 11), (8, 9), (9, 10))

def center(cell):
    return X + (cell % WIDTH + .5)*UNIT, Y + (cell // WIDTH + .5)*UNIT

def render(answer=False, card=1):
    if card == 2:
        maze, start, exit_cell = EXIT_DOOR_MAZE, 0, 11
    else:
        _, _, maze, _ = census()
        start, exit_cell = START, EXIT
    walls = sorted(set(EDGES)-set(maze))
    def walk(edges):
        path = route(edges, (start, exit_cell))
        assert path is not None
        return path
    scores = [len(walk(maze+(wall,)))-1 for wall in walls]
    best = min(scores)
    assert scores.count(best) == 1 and sum(n < len(walk(maze))-1 for n in scores) >= 3
    winner = scores.index(best)
    title = 'The Exit Door' if card == 2 else 'One Small Door'
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="672" height="674" viewBox="0 0 672 674" role="img" aria-labelledby="title desc">'
    yield f'<title id="title">{title} — the puzzle</title><desc id="desc">Choose one of six labeled interior walls to open and get from Start to Exit in the fewest steps.</desc>'
    yield '<rect width="672" height="674" fill="#182327"/><rect x="22" y="22" width="628" height="630" rx="14" fill="#efe4c5"/>'
    def text(x,y,s,size=18,color='#273336',weight='normal',anchor='start'):
        return f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{s}</text>'
    yield text(58,62,f'OPEN BENCH / PUZZLE CARD {card:02d}',15,'#48645d','bold')
    yield text(55,116,title,51,weight='bold')
    yield text(58,153,'Open exactly one lettered wall.',22)
    yield text(58,183,'Which gets you from START to EXIT in the fewest steps?',18)
    yield f'<rect x="{X}" y="{Y}" width="{WIDTH*UNIT}" height="{HEIGHT*UNIT}" fill="#ded3b6" stroke="#273336" stroke-width="6"/>'
    for col in range(1, WIDTH):
        x = X + col*UNIT
        yield f'<path d="M{x},{Y+3} V{Y+HEIGHT*UNIT-3}" stroke="#968b72" stroke-width="2" stroke-dasharray="5 7"/>'
    for row in range(1, HEIGHT):
        y = Y + row*UNIT
        yield f'<path d="M{X+3},{y} H{X+WIDTH*UNIT-3}" stroke="#968b72" stroke-width="2" stroke-dasharray="5 7"/>'
    for i,(a,b) in enumerate(walls):
        x,y=center(a); h=UNIT/2
        if b-a==1: x+=h; ends=(x,y-h,x,y+h)
        else: y+=h; ends=(x-h,y,x+h,y)
        x1,y1,x2,y2=ends
        yield f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#273336" stroke-width="6"/>'
        yield f'<circle cx="{x}" cy="{y}" r="16" fill="#a4402b"/>'
        yield text(x,y+6,chr(65+i),17,'#fff3d4','bold','middle')
    if answer:
        path=walk(maze+(walls[winner],))
        points=' '.join(f'{x},{y}' for x,y in map(center,path))
        yield f'<polyline points="{points}" stroke="#007865" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    for v,label,col in ((start,'START','#296b5f'),(exit_cell,'EXIT','#344c70')):
        x,y=center(v)
        yield f'<rect x="{x-34}" y="{y-18}" width="68" height="36" rx="8" fill="{col}"/>'
        yield text(x,y+6,label,14,'#fff4d7','bold','middle')
    note=f'Door {chr(65+winner)} wins in {best} steps.' if answer else 'Move one square at a time. No diagonals, no going outside.'
    yield text(58,613,note,18)
    yield '</svg>'

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--answer',action='store_true')
    p.add_argument('--card', type=int, choices=(1, 2), default=1)
    args = p.parse_args()
    print('\n'.join(render(args.answer, args.card)))
