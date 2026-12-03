'use strict';
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {runInNewContext} = require('node:vm');
const {test} = require('node:test');
const html = readFileSync(join(__dirname, 'predict.html'), 'utf8');
const {puzzles, makeRound, reply} = runInNewContext(html.match(/<script id="engine">([\s\S]*?)<\/script>/)[1] + '\n({puzzles, makeRound, reply})');

test('changing just one parameter gives an earlier meeting, no meeting, or a late meeting', () => {
  assert.deepEqual(Array.from(puzzles, ([p, s]) => makeRound(p, s).meeting), [18, null, 36]);
});

test('independently mark the high taps and compare every offered low slot', () => {
  for (const [period, start] of puzzles) {
    const round = makeRound(period, start);
    const taps = new Set();
    for (let t = start; t < 3 * round.loop; t += period) taps.add(t);
    const hits = [];
    for (let t = 0; t < 3 * round.loop; t += 6) if (taps.has(t)) hits.push(t);
    assert.deepEqual(hits, round.meeting === null ? [] : [0, 1, 2].map(n => round.meeting + n * round.loop));
    assert.deepEqual(Array.from(round.knocks), [0, 6, 12, 18, 24, 30, 36].filter(t => t < round.loop));
    for (const answer of [...round.knocks, null]) {
      assert.equal(reply(answer, period, start, round).startsWith('Right:'), answer === round.meeting);
    }
  }
});
