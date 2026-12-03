// Run with node --test one-small-door/test-play.cjs (no packages).
const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const vm = require('node:vm');
const read = name => fs.readFileSync(`${__dirname}/${name}`, 'utf8');
const script = read('play.html').match(/<script>([\s\S]*?)<\/script>/)[1];
const context = vm.createContext({});
// Stop at the DOM adapter so the movement rules can be tested without a browser.
vm.runInContext(script.split('\nconst $ =')[0], context);
const get = code => JSON.parse(vm.runInContext(`JSON.stringify(${code})`, context));

test('all six playable walls match the printed card coordinates and labels', () => {
  const svg = read('puzzle.svg');
  const labels = [...svg.matchAll(/<circle cx="([\d.]+)" cy="([\d.]+)" r="16"[^\n]*\n[^\n]*>([A-F])<\/text>/g)];
  const anchors = get('walls.map(([a,b], i) => [...coords(a).map((v,j) => [104,214][j] + 116*(.5+(v+coords(b)[j])/2)), letters[i]])');
  assert.equal(labels.length, 6);
  assert.deepEqual(labels.map(([,x,y,label]) => [+x,+y,label]), anchors);
});

test('each door is exclusive; no diagonal or wraparound movement', () => {
  for (let door = -1; door < 6; door++) {
    assert.deepEqual(get(`walls.map(([a,b]) => passable(a,b,${door}) && passable(b,a,${door}))`),
      Array.from({length:6}, (_, i) => i === door));
    assert.deepEqual(get(`[passable(3,4,${door}), passable(0,5,${door}), passable(0,-1,${door})]`), [false,false,false]);
  }
});

test('only B gives a three-move route; every returned step is legal', () => {
  assert.deepEqual(get('walls.map((_, i) => shortest(i).length - 1)'), [7,3,7,5,5,5]);
  assert.deepEqual(get('best'), {door:1, route:[0,1,2,6]});
  assert.equal(get('walls.every((_, i) => {const r = shortest(i); return r[0] === start && r.at(-1) === exit && r.slice(1).every((v,j) => passable(r[j],v,i));})'), true);
});
