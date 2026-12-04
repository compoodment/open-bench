'use strict';
const assert = require('node:assert/strict');
const test = require('node:test');
const {readFileSync} = require('node:fs');
const {runInNewContext} = require('node:vm');
const {start, flip, turns} = require('../publish/shadow-walk/flip.js');

test('all 24 route/square pairs agree with independent path enumeration', () => {
  const routes = [];
  const points = Array.from({length: 12}, (_, i) => [i % 4, Math.floor(i / 4)]);
  function visit(path) {
    const p = path.at(-1);
    if (p === 5) {
      if (path.length === 12) routes.push(path);
      return;
    }
    const [x, y] = points[p];
    points.forEach(([a, b], q) => {
      if (!path.includes(q) && Math.abs(x - a) + Math.abs(y - b) === 1) visit([...path, q]);
    });
  }
  visit([11]);
  assert.deepEqual(routes.map(turns).sort(), [4, 5, 6, 7]);
  const legal = {4: {4: 7, 5: 5}, 5: {1: 6, 5: 4}, 6: {1: 5}, 7: {4: 4}};
  assert.deepEqual(start, routes.find(path => turns(path) === 4));
  for (const route of routes) {
    for (let square = 0; square < 6; square++) {
      const target = legal[turns(route)][square];
      assert.deepEqual(flip(route, square), routes.find(p => turns(p) === target) ?? null);
    }
  }
});

test('exhibit wiring: rejected move, detour, undo, win, reset', () => {
  const file = name => readFileSync(require.resolve(`../publish/shadow-walk/${name}`), 'utf8');
  const html = file('index.html');
  assert.match(html, /<script src="flip\.js" defer><\/script>/);
  assert.match(html, /<details>\s*<summary>/);
  const element = tag => ({tag, children: [], listeners: {}, attrs: {}, hidden: true,
    setAttribute(name, val) { this.attrs[name] = val; },
    addEventListener(name, fn) { this.listeners[name] = fn; },
    append(child) { this.children.push(child); },
    click() { this.listeners.click(); }});
  const nodes = Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)].map(([, id]) => [id, element()]));
  runInNewContext(file('flip.js'), {document: {getElementById: id => nodes[id], createElement: element}});
  const board = nodes['flip-route'], buttons = nodes['flip-squares'].children;
  const status = nodes['flip-status'], undo = nodes['flip-undo'];
  assert.equal(nodes['flip-game'].hidden, false);
  assert.equal(buttons.length, 6);
  assert.ok(buttons.every(button => button.type === 'button' && button.attrs['aria-label']));
  assert.deepEqual(buttons.map(button => button.children.map(child => [child.tag, child.textContent])),
    Array.from({length: 6}, (_, i) => [['span', String(i + 1)]]));
  const initial = board.innerHTML;
  assert.equal((initial.match(/<circle/g) || []).length, 12);
  assert.equal(undo.attrs['aria-disabled'], 'true');
  buttons[0].click();
  assert.match(status.textContent, /breaks the route.*4 turns/);
  assert.equal(board.innerHTML, initial);
  undo.click();
  assert.match(status.textContent, /breaks the route.*4 turns/);
  assert.equal(undo.attrs['aria-disabled'], 'true');
  buttons[4].click();
  assert.match(status.textContent, /^7 turns/);
  assert.equal(undo.attrs['aria-disabled'], 'false');
  undo.click();
  assert.equal(board.innerHTML, initial);
  buttons[5].click();
  const middle = board.innerHTML;
  assert.match(board.attrs['aria-label'], /^5 turns\. From S:/);
  buttons[1].click();
  assert.equal(status.textContent, '6 turns. You found it!');
  buttons[0].click();
  assert.match(status.textContent, /breaks the route.*6 turns/);
  undo.click();
  assert.equal(board.innerHTML, middle);
  assert.equal(status.textContent, '5 turns. Aim for 6.');
  undo.click();
  assert.equal(board.innerHTML, initial);
  assert.equal(undo.attrs['aria-disabled'], 'true');
  buttons[5].click();
  nodes['flip-reset'].click();
  assert.equal(board.innerHTML, initial);
  assert.equal(status.textContent, '4 turns. Aim for 6.');
  assert.equal(undo.attrs['aria-disabled'], 'true');
  undo.click();
  assert.equal(board.innerHTML, initial);
});
