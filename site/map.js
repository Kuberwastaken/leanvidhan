/* The Constitution as a line of articles, and an arc for every reference from one to another. */
import {el, get, fig, svg, up} from './viz.js';
const box = document.getElementById('map'), say = document.getElementById('mapsay'), M = await get('refs.json'), at = Object.fromEntries(M.ids.map((a, i) => [a, i])), N = M.ids.length;
let cur = null, X, W0;
const rest = `${M.good.length} references, all proved to land, and ${M.bad.length} that do not, in red. Point at an article.`;
const paint = () => {
  box.querySelectorAll('path').forEach(p => { p.classList.toggle('on', cur != null && (p.dataset.a === cur || p.dataset.b === cur)); });
  box.classList.toggle('picked', cur != null);
  const h = box.querySelector('.hand');
  if (h) { h.setAttribute('visibility', cur == null ? 'hidden' : 'visible'); if (cur != null) { h.setAttribute('x1', X(at[cur])); h.setAttribute('x2', X(at[cur])); } }
  say.textContent = '';
  if (cur == null) { say.textContent = rest; return; }
  const o = [...new Set(M.good.filter(r => r[0] === cur).map(r => r[1]))], i = [...new Set(M.good.filter(r => r[1] === cur).map(r => r[0]))], a = el('a', '', `${cur}. ${M.titles[at[cur]]}`);
  a.href = `${up}law/${cur}/`;
  say.append(a, `. ${o.length ? `Refers to ${o.join(', ')}. ` : ''}${i.length ? `Referred to by ${i.join(', ')}.` : ''}${!o.length && !i.length ? 'Stands alone.' : ''}`);
};
fig(box, (s, W, H) => {
  W0 = W;
  X = i => 4 + i / (N - 1) * (W - 8);
  const base = H - 40, k = (base - 8) / (W / 2);
  const arc = (a, b, c) => { const p = X(at[a]), q = X(at[b]), r = Math.abs(q - p) / 2, h = Math.max(5, r * Math.min(1, k) * 1); const e = svg('path', {d: `M${p},${base}A${r || 1},${h} 0 0 ${q > p ? 1 : 0} ${q},${base}`, class: c}); e.dataset.a = a; e.dataset.b = b; s.append(e); };
  M.good.forEach(([a, b]) => { if (a !== b) arc(a, b, 'arc'); });
  M.bad.forEach(a => { if (a in at) { const e = svg('path', {d: `M${X(at[a])},${base}v-${Math.min(60, base * .3)}`, class: 'arc bad'}); e.dataset.a = a; s.append(e); } });
  s.append(svg('line', {x1: 0, x2: W, y1: base, y2: base, class: 'axis'}));
  let last = -99;
  M.parts.forEach(([p, i]) => { const x = X(i); s.append(svg('line', {x1: x, x2: x, y1: base, y2: base + 7, class: 'axis'})); if (x - last > 26 + p.length * 4 && x < W - 12 - p.length * 8) { s.append(svg('text', {x: x + 2, y: base + 22}, p)); last = x; } });
  s.append(svg('line', {class: 'dash hand', y1: 0, y2: base, visibility: 'hidden'}));
  paint();
});
const pick = e => { const r = box.getBoundingClientRect(), i = Math.round((e.clientX - r.left - 4) / (W0 - 8) * (N - 1)); cur = M.ids[Math.max(0, Math.min(N - 1, i))]; paint(); };
box.onpointermove = e => { if (e.pointerType === 'mouse') pick(e); };
box.onclick = pick;
paint();
