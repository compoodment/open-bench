"use strict";

const template = document.getElementById("wheel-controls");

for (const wheel of document.querySelectorAll(".turnable")) {
  const manual = wheel.querySelector(".paperless-manual");
  const bits = Array.from(manual.querySelectorAll("code"), row => row.textContent).join("");
  const width = Number(wheel.dataset.width);
  const across = wheel.hasAttribute("data-opposite");
  const doubled = bits + bits;
  const panel = template.content.firstElementChild.cloneNode(true);
  const stop = panel.querySelector(".wheel-stop");
  const opposite = panel.querySelector(".wheel-opposite");
  const [topWord, acrossWord] = panel.querySelectorAll("code");
  let position = 0;

  function show() {
    stop.textContent = `Stop ${position + 1} of ${bits.length}`;
    topWord.textContent = doubled.slice(position, position + width);
    if (across) {
      const partner = (position + bits.length / 2) % bits.length;
      acrossWord.textContent = doubled.slice(partner, partner + width);
    }
  }

  for (const button of panel.querySelectorAll("button")) {
    const step = Number(button.dataset.step);
    button.addEventListener("click", () => {
      position = step === 0 ? 0 : (position + step + bits.length) % bits.length;
      show();
    });
  }

  opposite.hidden = !across;
  show();
  manual.before(panel);
  manual.hidden = true;
}