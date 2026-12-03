'use strict';
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {runInNewContext} = require('node:vm');
const {test} = require('node:test');
const html = readFileSync(join(__dirname, 'listen.html'), 'utf8');
const {pattern, wave} = runInNewContext(html.match(/<script id="engine">([\s\S]*?)<\/script>/)[1] + '\n({pattern, wave})');
const low = [0, 6, 12, 18], on = [0, 8, 16], late = [1, 9, 17];

test('seven-slot taps meet in both phases, and the WAV follows the longer score', () => {
  const knocks = [0, 6, 12, 18, 24, 30, 36];
  for (const [phase, taps, meeting] of [[0, [0, 7, 14, 21, 28, 35], 0], [1, [1, 8, 15, 22, 29, 36], 36]]) {
    const slots = pattern(phase, 7);
    assert.deepEqual(Array.from(slots, ([a]) => a), Array.from({length: 42}, (_, i) => knocks.includes(i)));
    assert.deepEqual(Array.from(slots, ([, b]) => b), Array.from({length: 42}, (_, i) => taps.includes(i)));
    assert.deepEqual(Array.from(slots, ([a, b], i) => a && b ? i : -1).filter(i => i >= 0), [meeting]);
    const wav = Buffer.from(wave(phase, 7)), reference = Buffer.from(wave(1));
    const sample = (file, slot, frame) => file.readInt16LE(44 + 2 * (1560 * slot + frame));
    assert.equal(wav.readUInt32LE(40), 42 * 1560 * 2);
    assert.equal(wav.length, 44 + wav.readUInt32LE(40));
    for (let slot = 0; slot < 42; slot++) {
      for (let frame = 0; frame < 1560; frame++) {
        const knock = knocks.includes(slot) ? sample(reference, 0, frame) : 0;
        const tap = taps.includes(slot) ? sample(reference, 1, frame) : 0;
        assert.ok(Math.abs(sample(wav, slot, frame) - knock - tap) <= Number(slot === meeting));
      }
    }
  }
});

test('one full loop retains both speeds, but only the unshifted clocks meet', () => {
  for (const [phase, high] of [[0, on], [1, late]]) {
    const slots = pattern(phase);
    assert.equal(slots.length, 24);
    assert.deepEqual(Array.from(slots, ([a]) => a), Array.from({length: 24}, (_, i) => low.includes(i)));
    assert.deepEqual(Array.from(slots, ([, b]) => b), Array.from({length: 24}, (_, i) => high.includes(i)));
    assert.equal(slots.filter(([a,b]) => a && b).length, 1 - phase);
  }
});

test('loop files contain mono PCM and the expected pulses with silence between them', () => {
  for (const [phase, high] of [[0, on], [1, late]]) {
    const wav = Buffer.from(wave(phase));
    assert.equal(wav.toString('ascii', 0, 4), 'RIFF');
    assert.equal(wav.readUInt32LE(4), wav.length - 8);
    assert.equal(wav.toString('ascii', 8, 16), 'WAVEfmt ');
    assert.deepEqual([16, 24, 28, 40].map(i => wav.readUInt32LE(i)), [16, 24000, 48000, 74880]);
    assert.deepEqual([20, 22, 32, 34].map(i => wav.readUInt16LE(i)), [1, 1, 2, 16]);
    assert.equal(wav.toString('ascii', 36, 40), 'data');
    assert.equal(wav.length, 74924);
    for (let slot = 0; slot < 24; slot++) {
      let peak = 0;
      for (let frame = 0; frame < 1560; frame++) {
        const sample = wav.readInt16LE(44 + 2 * (1560 * slot + frame));
        if (frame === 0 || frame >= 1200) assert.equal(sample, 0);
        peak = Math.max(peak, Math.abs(sample));
      }
      if (low.includes(slot) || high.includes(slot)) assert.ok(peak > 4000 && peak < 15000);
      else assert.equal(peak, 0);
    }
  }
});

test('shifting the tap keeps its waveform and every knock; the meeting sums both', () => {
  const a = Buffer.from(wave(0)), b = Buffer.from(wave(1));
  const sample = (wav, slot, frame) => wav.readInt16LE(44 + 2 * (1560 * slot + frame));
  for (let frame = 0; frame < 1560; frame++) {
    for (const slot of [6, 12, 18]) assert.equal(sample(a, slot, frame), sample(b, slot, frame));
    for (const slot of [8, 16]) assert.equal(sample(a, slot, frame), sample(b, slot + 1, frame));
    assert.ok(Math.abs(sample(a, 0, frame) - sample(b, 0, frame) - sample(b, 1, frame)) <= 1);
  }
});
