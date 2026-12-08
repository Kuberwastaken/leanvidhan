/* Answers appear where you are looking: in a card beside the pointer, or, on a touch screen, in a sheet at the bottom. */
import {el} from './viz.js';
export const touch = matchMedia('(hover:none)').matches;
const C = document.body.appendChild(el('div', 'flo')), S = document.body.appendChild(el('div', 'sheet')), body = el('div', 'shb'), x = el('button', 'shx', 'Close');
C.hidden = S.hidden = true;
S.setAttribute('role', 'status');
S.append(x, body);
const copy = a => [...a].map(n => n.cloneNode(true));

export function card(e, nodes, wide) {
  if (!nodes.length) { C.hidden = true; return; }
  C.classList.toggle('wide', !!wide);
  C.replaceChildren(...nodes);
  C.hidden = false;
  const w = C.offsetWidth, h = C.offsetHeight, l = e.clientX + 18 + w > innerWidth - 8 ? e.clientX - w - 18 : e.clientX + 18, t = e.clientY + 18 + h > innerHeight - 8 ? e.clientY - h - 18 : e.clientY + 18;
  C.style.left = Math.max(8, l) + 'px';
  C.style.top = Math.max(8, t) + 'px';
}
export const away = () => { C.hidden = true; };
let from = 0, at = 0;
export const shut = () => { S.hidden = true; };
export function sheet(nodes) { if (!nodes.length) return shut(); body.replaceChildren(...nodes); S.hidden = false; body.scrollTop = 0; from = scrollY; at = Date.now(); }
x.onclick = shut;
addEventListener('scroll', () => { away(); if (!S.hidden && Date.now() - at > 500 && Math.abs(scrollY - from) > innerHeight * .55) shut(); }, {passive: true});

/** `box` is a figure and `say` the line it writes to. Show that line beside the pointer instead of under the figure.
    keep: leave a copy under the figure, which holds still while you explore. also: more nodes to carry along. */
export function beside(box, say, {keep = false, also = null} = {}) {
  if (!box || !say) return;
  let on = false, still = null;
  if (keep) { still = el('p', say.className); say.after(still); const set = () => { if (!on) still.replaceChildren(...copy(say.childNodes)); }; new MutationObserver(set).observe(say, {childList: true, characterData: true, subtree: true}); set(); }
  say.classList.add('hid');
  const rest = () => keep && still.textContent === say.textContent, nodes = () => { if (!say.textContent.trim() || rest()) return []; const p = el('p'); p.append(...copy(say.childNodes)); return [p, ...(also ? copy([also]) : [])]; };
  if (touch) { box.addEventListener('click', () => { on = true; requestAnimationFrame(() => { sheet(nodes()); on = false; }); }); return; }
  box.addEventListener('pointermove', e => { on = true; requestAnimationFrame(() => { if (on) card(e, nodes()); }); });
  box.addEventListener('pointerleave', () => { on = false; away(); requestAnimationFrame(() => { if (still) still.replaceChildren(...copy(say.childNodes)); }); });
  box.addEventListener('click', () => { const a = say.querySelector('a'); if (a && !C.hidden) location.href = a.href; });
}
