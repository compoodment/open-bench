'use strict';
const width = 4, height = 3;
// Match the two printable cards; closed walls are lettered by cell pair.
const cards = [
  { title: 'One Small Door', start: 0, exit: 6,
    passages: [[0,1],[0,4],[1,2],[2,3],[3,7],[4,8],[5,9],[6,10],[7,11],[8,9],[10,11]] },
  { title: 'The Exit Door', start: 0, exit: 11,
    passages: [[0,1],[1,5],[2,3],[2,6],[3,7],[4,5],[4,8],[6,10],[7,11],[8,9],[9,10]] },
];
const letters = 'ABCDEF';
const coords = cell => [cell % width, Math.floor(cell / width)];
const neighbors = cell => {
  const [x,y] = coords(cell);
  return [x > 0 ? cell-1 : -1, x < width-1 ? cell+1 : -1,
          y > 0 ? cell-width : -1, y < height-1 ? cell+width : -1];
};
const key = (a,b) => a < b ? `${a},${b}` : `${b},${a}`;
const edges = Array.from({length: width*height}, (_, a) =>
  neighbors(a).filter(b => b > a).map(b => [a,b])).flat();
function makePuzzle({title, start, exit, passages}) {
  const open = new Set(passages.map(([a,b]) => key(a,b)));
  const walls = edges.filter(([a,b]) => !open.has(key(a,b)));
  const passable = (a,b,door) => b >= 0 && neighbors(a).includes(b) &&
    (open.has(key(a,b)) || (walls[door] !== undefined && key(a,b) === key(...walls[door])));
  const routes = walls.map((_, door) => shortest(start, exit, passable, door));
  const best = routes.map((route, door) => ({door, route}))
    .reduce((a,b) => a.route.length <= b.route.length ? a : b);
  return {title, start, exit, walls, passable, routes, best};
}
function shortest(start, exit, passable, door) {
  const queue = [[start]], seen = new Set([start]);
  for (const route of queue) {
    const from = route.at(-1);
    if (from === exit) return route;
    for (const to of neighbors(from)) {
      if (!seen.has(to) && passable(from,to,door)) {
        queue.push([...route,to]);
        seen.add(to);
      }
    }
  }
}
const puzzles = cards.map(makePuzzle);
const $ = id => document.getElementById(id);
const board = $('board'), ink = $('ink'), trace = $('trace'), status = $('status');
let card = -1, puzzle, door, walk, picks = [];
const directions = ['left','right','up','down'];
const arrow = ['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'];
const center = cell => coords(cell).map(v => 100*v+50);
function label(cell) {
  const {start, exit} = puzzle;
  const [x,y] = coords(cell);
  return `row ${y+1}, column ${x+1}${cell === start ? ', Start' : cell === exit ? ', Exit' : ''}`;
}
function button(text, parent) {
  const element = document.createElement('button');
  element.type = 'button';
  if (text) element.textContent = text;
  parent.append(element);
  return element;
}
const tiles = Array.from({length: width*height}, (_, cell) => {
  const element = button('', board);
  element.className = 'cell';
  element.addEventListener('click', () => move(cell));
  element.addEventListener('keydown', event => {
    const direction = arrow.indexOf(event.key);
    if (direction === -1) return;
    event.preventDefault();
    move(neighbors(walk.at(-1))[direction]);
  });
  return element;
});
const cardButtons = puzzles.map(({title}, index) => {
  const choice = button(title, $('cards'));
  choice.addEventListener('click', () => selectCard(index));
  return choice;
});
function selectCard(index) {
  if (index === card) return;
  card = index;
  puzzle = puzzles[card];
  door = -1;
  walk = [puzzle.start];
  $('tag').textContent = `OPEN BENCH / PUZZLE CARD 0${card+1}`;
  $('title').textContent = puzzle.title;
  document.title = `${puzzle.title} — playable puzzle`;
  cardButtons.forEach((choice, i) => choice.setAttribute('aria-pressed', String(i === card)));
  tiles.forEach((tile, cell) => tile.setAttribute('aria-label', label(cell)));
  picks.forEach(({line,badge,pick}) => [line,badge,pick].forEach(element => element.remove()));
  picks = puzzle.walls.map(makePick);
  setAnswer(false);
  update();
}
function makePick([a,b], index) {
  const [ax,ay] = center(a), [bx,by] = center(b);
  const x = (ax+bx)/2, y = (ay+by)/2;
  const dx = ax === bx ? 50 : 0, dy = ay === by ? 50 : 0;
  const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
  for (const [k,v] of Object.entries({x1:x-dx, y1:y-dy, x2:x+dx, y2:y+dy, class:'wall'})) line.setAttribute(k,v);
  ink.prepend(line);
  const badge = document.createElement('span');
  badge.className = 'badge';
  badge.classList.add(`at-x-${x/50}`, `at-y-${y/50}`);
  badge.setAttribute('aria-hidden', 'true');
  badge.textContent = letters[index];
  board.append(badge);
  const pick = button(letters[index], $('doors'));
  pick.setAttribute('aria-label', `Open door ${letters[index]}`);
  pick.addEventListener('click', () => {
    if (door !== index) { door = index; walk = [puzzle.start]; update(); }
    tiles[walk.at(-1)].focus();
  });
  return {line,badge,pick};
}
function move(to) {
  const {exit, passable} = puzzle;
  const from = walk.at(-1);
  if (door < 0) { status.textContent = 'Choose a lettered door first.'; return; }
  if (from === exit) { status.textContent = 'You reached the exit. Undo a move or restart to walk again.'; return; }
  if (!passable(from,to,door)) {
    tiles[from].focus();
    status.textContent = `${to >= 0 && neighbors(from).includes(to) ? 'That wall is closed.' : 'Move one square at a time, inside the maze.'} ${progress()}`;
    return;
  }
  walk.push(to);
  update();
  tiles[to].focus();
}
function progress() {
  const {exit, best, passable} = puzzle;
  const steps = walk.length-1, cell = walk.at(-1);
  const where = `Door ${letters[door]} · ${steps} ${steps === 1 ? 'move' : 'moves'}.`;
  if (cell === exit) return `${where} ${steps === best.route.length-1 ? 'You found the shortest route!' : 'You made it! Can you get there in fewer moves?'}`;
  const moves = directions.filter((_, i) => passable(cell, neighbors(cell)[i], door));
  return `${where} From here: ${moves.join(', ')}.`;
}
function update() {
  const {start, exit} = puzzle;
  const cell = walk.at(-1);
  tiles.forEach((tile, i) => {
    tile.tabIndex = i === cell ? 0 : -1;
    tile.setAttribute('aria-current', i === cell ? 'true' : 'false');
    const token = i === start ? 'START' : i === exit ? 'EXIT' : i === cell ? 'YOU' : '';
    tile.replaceChildren();
    if (token) {
      const marker = document.createElement('span');
      marker.textContent = token;
      tile.append(marker);
    }
  });
  picks.forEach(({line,badge,pick}, i) => {
    const selected = i === door;
    line.classList.toggle('open-wall', selected);
    badge.classList.toggle('open',selected);
    pick.setAttribute('aria-pressed',String(selected));
  });
  trace.setAttribute('points',walk.map(i => center(i).join(',')).join(' '));
  $('undo').disabled = $('reset').disabled = walk.length === 1;
  status.textContent = door < 0 ? 'All six lettered walls are closed.' : progress();
}
$('undo').addEventListener('click', () => { if (walk.length > 1) walk.pop(); update(); tiles[walk.at(-1)].focus(); });
$('reset').addEventListener('click', () => { walk = [puzzle.start]; update(); tiles[puzzle.start].focus(); });
function setAnswer(show) {
  const answer = $('answer');
  answer.hidden = !show;
  $('reveal').setAttribute('aria-expanded',String(show));
  $('reveal').textContent = show ? 'Hide shortest route' : 'Show shortest route';
  if (show) {
    const {best} = puzzle;
    const steps = best.route.slice(1).map((cell,i) => directions[neighbors(best.route[i]).indexOf(cell)]);
    answer.textContent = `Door ${letters[best.door]} in ${steps.length} moves: ${steps.join(' → ')}.`;
  } else answer.textContent = '';
}
$('reveal').addEventListener('click', () => setAnswer($('answer').hidden));
selectCard(0);
