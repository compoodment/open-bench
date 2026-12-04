'use strict';
(() => {
  const start = [11, 10, 9, 8, 4, 0, 1, 2, 3, 7, 6, 5];
  const names = ['top left', 'top middle', 'top right', 'bottom left', 'bottom middle', 'bottom right'];
  const edge = (a, b) => Math.min(a, b) * 12 + Math.max(a, b);
  function flip(path, square) {
    const a = square + Math.floor(square / 3);
    const next = new Set(path.slice(1).map((b, i) => edge(path[i], b)));
    for (const e of [edge(a, a + 1), edge(a + 1, a + 5), edge(a + 5, a + 4), edge(a + 4, a)]) {
      if (!next.delete(e)) next.add(e);
    }
    if (next.size !== 11) return null;
    const links = Array.from({length: 12}, () => []);
    for (const e of next) {
      const a = Math.floor(e / 12), b = e % 12;
      links[a].push(b);
      links[b].push(a);
    }
    const result = [11];
    while (result.length < 12) {
      const options = links[result.at(-1)].filter(p => p !== result.at(-2));
      if (options.length !== 1 || result.includes(options[0])) return null;
      result.push(options[0]);
    }
    return result.at(-1) === 5 ? result : null;
  }
  function turns(path) {
    return path.slice(2).filter((p, i) => p - path[i + 1] !== path[i + 1] - path[i]).length;
  }
  if (typeof module !== 'undefined') module.exports = {start, flip, turns};
  if (typeof document === 'undefined') return;

  const get = id => document.getElementById(id);
  const board = get('flip-route'), status = get('flip-status');
  const undo = get('flip-undo'), history = [];
  const x = p => 20 + (p % 4) * 88, y = p => 20 + Math.floor(p / 4) * 88;
  let path = start;
  function draw() {
    const count = turns(path);
    const points = path.map(p => `${x(p)},${y(p)}`).join(' ');
    const dots = path.map(p => {
      const label = p === 11 ? 'S' : p === 5 ? 'F' : '';
      return `<circle cx="${x(p)}" cy="${y(p)}" r="${label ? 12 : 4}" fill="#292621"/>` +
        (label ? `<text x="${x(p)}" y="${y(p) + 4}" fill="white" text-anchor="middle" font-family="sans-serif" font-size="12">${label}</text>` : '');
    }).join('');
    board.innerHTML = `<polyline points="${points}" fill="none" stroke="#292621" stroke-width="5" stroke-linejoin="round"/>${dots}`;
    const directions = new Map([[1, 'right'], [-1, 'left'], [4, 'down'], [-4, 'up']]);
    board.setAttribute('aria-label', `${count} turns. From S: ${path.slice(1).map((p, i) => directions.get(p - path[i])).join(', ')} to F.`);
    status.textContent = count === 6 ? '6 turns. You found it!' : `${count} turns. Aim for 6.`;
    undo.setAttribute('aria-disabled', String(history.length === 0));
  }
  names.forEach((name, i) => {
    const button = document.createElement('button');
    button.type = 'button';
    const number = document.createElement('span');
    number.textContent = String(i + 1);
    button.append(number);
    const label = `Square ${i + 1}, ${name}`;
    button.setAttribute('aria-label', label);
    button.addEventListener('click', () => {
      const next = flip(path, i);
      if (!next) {
        status.textContent = `${label}, breaks the route. Still ${turns(path)} turns.`;
        return;
      }
      history.push(path);
      path = next;
      draw();
    });
    get('flip-squares').append(button);
  });
  undo.addEventListener('click', () => {
    if (!history.length) return;
    path = history.pop();
    draw();
  });
  get('flip-reset').addEventListener('click', () => { history.length = 0; path = start; draw(); });
  draw();
  get('flip-game').hidden = false;
})();
