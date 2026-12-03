"""Lockstep: print a maze puzzle, or draw the solution with --answer."""
import argparse
from collections import deque
from itertools import combinations
from random import Random

W, H = 10, 9
S, K, E = 0, 25, W*H-1
EDGES = tuple((i,i+d) for i in range(W*H) for d,valid in ((1,i%W<W-1),(W,i//W<H-1)) if valid)

def neighbors(edges):
    g=[[] for _ in range(W*H)]
    for a,b in edges:
        g[a].append(b); g[b].append(a)
    return g

def walk(g, a, b):
    q=deque([a]); prev={a:None}
    while q:
        i=q.popleft()
        if i==b:
            path=[i]
            while (p:=prev[path[-1]]) is not None: path.append(p)
            return path[::-1]
        for j in g[i]:
            if j not in prev: prev[j]=i; q.append(j)
    raise ValueError('disconnected')

def paths(tree, doors):
    g=neighbors((*tree,*doors))
    return walk(g,S,K),walk(g,K,E)

def score(tree, doors):
    a,b=paths(tree,doors)
    return len(a)+len(b)-2

def layout(seed):
    rng=Random(seed); g=neighbors(EDGES); stack=[S]; seen={S}; tree=[]
    while stack:
        a=stack[-1]; options=[b for b in g[a] if b not in seen]
        if not options: stack.pop(); continue
        b=rng.choice(options); seen.add(b); stack.append(b); tree.append(tuple(sorted((a,b))))
    pool=sorted(set(EDGES)-set(tree))
    doors=sorted(rng.sample(pool,12),key=lambda e:(sum(i//W for i in e),sum(i%W for i in e)))
    return tree,doors

SEED=339

def render(answer=False):
    tree,doors=layout(SEED)
    scores=sorted((score(tree,c),c) for c in combinations(doors,3))
    assert scores[0][0]<scores[1][0]
    best,choice=scores[0]
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="1060" viewBox="0 0 960 1060" role="img" aria-labelledby="title desc">'
    yield '<title id="title">Lockstep</title><desc id="desc">Maze puzzle: open three lettered walls and find the shortest walk through the key square to the exit.</desc>'
    yield '<rect width="960" height="1060" fill="#161f24"/><rect x="22" y="22" width="916" height="1016" rx="25" fill="#eee2c3"/>'
    def text(x,y,s,size=21,color='#29383a',bold=False,anchor='start'):
        yield f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-size="{size}" fill="{color}" font-weight="{"bold" if bold else "normal"}" text-anchor="{anchor}">{s}</text>'
    yield from text(61,67,'OPEN BENCH / PUZZLE CARD 04',21,'#45655d',True)
    yield from text(59,134,'Lockstep',64,bold=True)
    yield from text(62,183,'Open exactly three lettered walls before you start.',27)
    yield from text(62,222,'Grab the key, then reach EXIT in as few steps as possible.',24)
    x0,y0,u=80,262,80
    yield '<rect x="80" y="262" width="800" height="720" fill="#f7efd8" stroke="#29383a" stroke-width="6"/>'
    def center(i): return (x0+(i%W)*u+u//2,y0+(i//W)*u+u//2)
    def line(x,y,a,b,c,w,extra=''):
        return f'<path d="M{x},{y} L{a},{b}" stroke="{c}" stroke-width="{w}" {extra}/>'
    for col in range(1,W):
        x=x0+col*u; yield line(x,y0,x,y0+H*u,'#ae9d7c',2,'stroke-dasharray="6 7"')
    for row in range(1,H):
        y=y0+row*u; yield line(x0,y,x0+W*u,y,'#ae9d7c',2,'stroke-dasharray="6 7"')
    labels={edge:chr(65+i) for i,edge in enumerate(doors)}
    for a,b in EDGES:
        if (a,b) in tree or (answer and (a,b) in choice): continue
        x,y=center(a); h=u//2
        if b-a==1: x+=h; ends=(x,y-h,x,y+h)
        else: y+=h; ends=(x-h,y,x+h,y)
        yield line(*ends,'#29383a',6)
        if label:=labels.get((a,b)):
            yield f'<circle cx="{x}" cy="{y}" r="18" fill="#9c3e2d"/>'
            yield from text(x,y+7,label,20,'#fff6e2',True,'middle')
    if answer:
        for segment,color in zip(paths(tree,choice),('#00826c','#375dbc')):
            pts=' '.join(f'{x},{y}' for x,y in map(center,segment))
            yield f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
    for v,label,color in ((S,'START','#296b5f'),(K,'KEY','#875b19'),(E,'EXIT','#344c70')):
        x,y=center(v)
        yield f'<rect x="{x-34}" y="{y-17}" width="68" height="34" rx="8" fill="{color}"/>'
        yield from text(x,y+6,label,16,'#fff6e2',True,'middle')
    note=f'{" + ".join(labels[d] for d in choice)} wins in {best} steps.' if answer else 'One square per step. No diagonals. You may revisit squares.'
    yield from text(80,1019,note,21)
    yield '</svg>'

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--answer',action='store_true')
    print('\n'.join(render(p.parse_args().answer)))
