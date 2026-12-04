'use strict';
const RATE = 24000, STEP = 1560, NOTE = 1200;
function pattern(phase, period = 8) {
  const slots = period === 7 ? 42 : 24;
  return Array.from({length: slots}, (_, i) => [i % 6 === 0, i % period === phase]);
}
function wave(phase, period = 8) {
  const slots = pattern(phase, period);
  const frames = slots.length * STEP;
  const bytes = new ArrayBuffer(44 + 2 * frames);
  const data = new DataView(bytes);
  const text = (offset, value) => [...value].forEach((letter, i) => data.setUint8(offset + i, letter.charCodeAt(0)));
  const short = (offset, value) => data.setUint16(offset, value, true);
  const word = (offset, value) => data.setUint32(offset, value, true);
  text(0, 'RIFF'); word(4, bytes.byteLength - 8); text(8, 'WAVE');
  text(12, 'fmt '); word(16, 16); short(20, 1); short(22, 1);
  word(24, RATE); word(28, RATE * 2); short(32, 2); short(34, 16);
  text(36, 'data'); word(40, frames * 2);
  slots.forEach(([low, high], slot) => {
    if (!low && !high) return;
    for (let i = 0; i < NOTE; i++) {
      const t = i / RATE;
      const envelope = Math.min(1, i / 32) * (1 - i / NOTE) ** 3;
      const knock = low ? 0.26 * Math.sin(2 * Math.PI * 167 * t) : 0;
      const tap = high ? 0.18 * Math.sin(2 * Math.PI * 731 * t) : 0;
      data.setInt16(44 + 2 * (slot * STEP + i), Math.round(32767 * envelope * (knock + tap)), true);
    }
  });
  return bytes;
}
const score = document.getElementById('score');
const button = document.getElementById('transport');
const description = document.getElementById('description');
const status = document.getElementById('status');
const why = document.getElementById('why');
let phase = 0, period = 8, sound, url, raf, cursor = -1;
function mark(slot) {
  if (cursor >= 0) score.children[cursor].classList.remove('cursor');
  if (slot >= 0) score.children[slot].classList.add('cursor');
  cursor = slot;
}
function paint() {
  const slots = pattern(phase, period);
  score.classList.toggle('long-loop', slots.length === 42);
  score.replaceChildren(...slots.map(([low, high]) => {
    const slot = document.createElement('span');
    slot.className = low && high ? 'slot meeting' : 'slot';
    for (const kind of [low ? 'low' : '', high ? 'high' : '']) {
      const dot = document.createElement('span');
      dot.className = `mark ${kind}`;
      slot.append(dot);
    }
    return slot;
  }));
  const meeting = slots.findIndex(([low, high]) => low && high);
  description.textContent = meeting < 0 ? 'No meeting.' :
    `One meeting per loop: look for the outlined hits at slot ${meeting}.`;
  why.textContent = `Slots run from 0 to ${slots.length - 1}. ` + (period === 8 ?
    'With 6 and 8, a one-slot delay puts every high tap on an odd slot. The low clock only hits even slots.' :
    'With 6 and 7, each tap advances one slot relative to the low clock’s six-slot cycle. The taps visit every position in that cycle, so even a late start finds a knock.');
}
function stop() {
  cancelAnimationFrame(raf);
  if (sound) {
    sound.pause();
    sound.removeAttribute('src');
    sound.load();
    URL.revokeObjectURL(url);
    sound = undefined;
  }
  mark(-1);
  button.textContent = 'Play loop';
}
function frame() {
  const slot = Math.min(score.children.length - 1, Math.floor(sound.currentTime * RATE / STEP));
  if (slot !== cursor) mark(slot);
  raf = requestAnimationFrame(frame);
}
button.addEventListener('click', async () => {
  if (sound) return stop();
  status.hidden = true;
  url = URL.createObjectURL(new Blob([wave(phase, period)], {type: 'audio/wav'}));
  const playing = new Audio(url);
  sound = playing;
  playing.loop = true;
  playing.volume = 0.65;
  button.textContent = 'Stop loop';
  try {
    await playing.play();
    if (sound === playing) frame();
  } catch {
    if (sound !== playing) return;
    stop();
    status.textContent = 'The browser could not play the loop. The score still shows where the clocks meet.';
    status.hidden = false;
  }
});
document.querySelectorAll('input[type="radio"]').forEach(choice => choice.addEventListener('change', () => {
  if (!choice.checked) return;
  stop();
  status.hidden = true;
  if (choice.name === 'phase') phase = Number(choice.value);
  else period = Number(choice.value);
  paint();
}));
window.addEventListener('pagehide', stop);
paint();
