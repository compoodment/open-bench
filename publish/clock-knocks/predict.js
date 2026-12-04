'use strict';
const puzzles = [[8, 2], [8, 1], [7, 1]];
function makeRound(period, start) {
  let loop = 6;
  while (loop % period !== 0) loop += 6;
  const knocks = Array.from({length: loop / 6}, (_, i) => 6 * i);
  const meeting = knocks.find(slot => slot >= start && (slot - start) % period === 0) ?? null;
  return {loop, knocks, meeting};
}
function reply(guess, period, start, round) {
  if (guess !== round.meeting) {
    return guess === null ? 'They do meet. Try one of the slots.' : `No high tap at slot ${guess}. Try again.`;
  }
  if (guess === null) return 'Right: the high clock taps only on odd slots, while every low knock is even.';
  const earlier = [];
  for (let tap = start; tap < guess; tap += period) earlier.push(tap);
  return `Right: they meet at ${guess}. ` + (earlier.length ?
    `Earlier high taps (${earlier.join(', ')}) miss the low clock.` : 'That is the first high tap.');
}
const byId = id => document.getElementById(id);
const heading = byId('round'), choices = byId('choices'), next = byId('next'), feedback = byId('feedback');
let index = 0;
function paint(moveFocus) {
  const [period, start] = puzzles[index];
  const round = makeRound(period, start);
  heading.textContent = `Clock ${index + 1} of ${puzzles.length}`;
  byId('prompt').textContent = `The high clock starts at slot ${start}, then taps every ${period} slots.`;
  byId('hint').open = false;
  byId('hint-text').textContent = `The first high taps are ${start} and ${start + period}. After ${round.loop} slots the two patterns repeat, so you only have to check slots 0–${round.loop - 1}.`;
  feedback.textContent = '';
  next.hidden = true;
  next.textContent = index + 1 === puzzles.length ? 'Play again' : 'Next clock';
  choices.replaceChildren(...[...round.knocks, null].map(guess => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = guess ?? 'Never';
    button.addEventListener('click', () => {
      feedback.textContent = reply(guess, period, start, round);
      if (guess !== round.meeting) return;
      button.dataset.correct = '';
      next.hidden = false;
      next.focus();
      for (const choice of choices.children) choice.disabled = true;
    });
    return button;
  }));
  if (moveFocus) heading.focus();
}
next.addEventListener('click', () => {
  index = (index + 1) % puzzles.length;
  paint(true);
});
paint(false);
