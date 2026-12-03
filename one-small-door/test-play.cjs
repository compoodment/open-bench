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

for (const [i, file, lengths, winningRoute] of [
  [0, 'puzzle.svg', [7,3,7,5,5,5], [0,1,2,6]],
  [1, 'puzzle-02.svg', [9,5,7,9,9,7], [0,1,2,3,7,11]],
]) {
  const svg = read(file);
  test(`${file}: endpoints and six door positions match the printed card`, () => {
    const labels = [...svg.matchAll(/<circle cx="([\d.]+)" cy="([\d.]+)" r="16"[^\n]*\n[^\n]*>([A-F])<\/text>/g)];
    const anchors = get(`puzzles[${i}].walls.map(([a,b], k) => [...coords(a).map((v,j) => [104,214][j] + 116*(.5+(v+coords(b)[j])/2)), letters[k]])`);
    assert.equal(labels.length, 6);
    assert.deepEqual(labels.map(([,x,y,label]) => [+x,+y,label]), anchors);
    const tokens = [...svg.matchAll(/<text x="([\d.]+)" y="([\d.]+)"[^>]+>(START|EXIT)<\/text>/g)];
    assert.deepEqual(tokens.map(([,x,y,label]) => [label, (+x-162)/116 + 4*((+y-278)/116)]),
      get(`[['START',puzzles[${i}].start], ['EXIT',puzzles[${i}].exit]]`));
  });

  test(`${file}: each door is exclusive; no diagonal or wraparound movement`, () => {
    for (let door = -1; door < 6; door++) {
      assert.deepEqual(get(`puzzles[${i}].walls.map(([a,b]) => puzzles[${i}].passable(a,b,${door}) && puzzles[${i}].passable(b,a,${door}))`),
        Array.from({length:6}, (_, k) => k === door));
      assert.deepEqual(get(`[[3,4],[0,5],[0,-1]].map(([a,b]) => puzzles[${i}].passable(a,b,${door}))`), [false,false,false]);
    }
  });

  test(`${file}: all six route lengths and the winning route`, () => {
    assert.deepEqual(get(`puzzles[${i}].routes.map(r => r.length - 1)`), lengths);
    assert.deepEqual(get(`puzzles[${i}].best`), {door:1, route:winningRoute});
    assert.equal(get(`(({routes,start,exit,passable}) => routes.every((r,k) => r[0] === start && r.at(-1) === exit && r.slice(1).every((v,j) => passable(r[j],v,k))))(puzzles[${i}])`), true);
  });
}
