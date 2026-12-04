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

test('hosted quiz lets you retry, advances all three rounds, and starts over', () => {
  let focused;
  function element() {
    return {
      children: [], dataset: {}, attrs: {},
      focus() { focused = this; },
      setAttribute(name, value) { this.attrs[name] = value; },
      removeAttribute(name) { delete this.attrs[name]; },
      addEventListener(type, handler) { this[type] = handler; },
      replaceChildren(...children) { this.children = children; },
    };
  }
  const ids = ['round', 'choices', 'next', 'feedback', 'hint', 'hint-text', 'prompt', 'pattern', 'slots'];
  const dom = Object.fromEntries(ids.map(id => [id, element()]));
  const document = {getElementById: id => dom[id], createElement: element};
  const hosted = readFileSync(join(__dirname, '../publish/clock-knocks/predict.js'), 'utf8');
  runInNewContext(hosted, {document});

  const {round, choices, next, feedback, hint, pattern, slots} = dom;
  const pick = label => choices.children.find(choice => choice.textContent === label).click();
  const expected = [[18, 24, [2, 10, 18]], ['Never', 24, [1, 9, 17]], [36, 42, [1, 8, 15, 22, 29, 36]]];
  for (const [index, [answer, length, taps]] of expected.entries()) {
    assert.equal(round.textContent, `Clock ${index + 1} of 3`);
    assert.equal(hint.open, false);
    assert.equal(next.hidden, true);
    assert.equal(pattern.hidden, true);
    assert.equal(slots.children.length, 0);
    assert.equal(slots.attrs['aria-label'], undefined);
    hint.open = true;
    pick(0);
    assert.match(feedback.textContent, /Try again/);
    assert.equal(next.hidden, true);
    assert.equal(pattern.hidden, true);
    assert.ok(choices.children.every(choice => !choice.disabled));
    pick(answer);
    assert.match(feedback.textContent, /^Right:/);
    assert.ok(choices.children.every(choice => choice.disabled));
    assert.equal(next.hidden, false);
    assert.equal(pattern.hidden, false);
    assert.equal(slots.children.length, length);
    assert.match(slots.attrs['aria-label'], answer === 'Never' ? /No shared slot/ : new RegExp(`First shared slot: ${answer}`));
    for (const [slot, tile] of slots.children.entries()) {
      const mark = slot === answer ? 'LH' : slot % 6 === 0 ? 'L' : taps.includes(slot) ? 'H' : '·';
      assert.deepEqual(tile.children.map(child => child.textContent), [slot, mark]);
      assert.equal(Object.hasOwn(tile.dataset, 'first'), slot === answer);
    }
    assert.equal(focused, next);
    assert.equal(next.textContent, index === 2 ? 'Play again' : 'Next clock');
    next.click();
    assert.equal(focused, round);
    assert.equal(feedback.textContent, '');
  }
  assert.equal(round.textContent, 'Clock 1 of 3');
});
