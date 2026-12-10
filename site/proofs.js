import {el} from './viz.js';
/* 711 edits by five mutations: one square each, hollow where the mutation does not apply, hot where it survived */
const K = [['Leave the edit out', 711, 5], ['Make the cut one byte further on', 565, 1], ['Misquote the words it removes', 428, 0], ['Misspell the words it puts in', 563, 12], ['Make the edit twice', 711, 1]], M = document.getElementById('mut');
for (const [t, n, s] of K) { const r = el('div', 'mr'), c = el('canvas'); r.append(el('span', '', t), c, el('b', '', `${n - s} of ${n} rejected`)); M.append(r); c.dataset.n = n; c.dataset.s = s; }
const paint = () => document.querySelectorAll('.mr canvas').forEach(c => {
  const W = c.clientWidth, n = 711, rows = 5, cols = Math.ceil(n / rows), g = W / cols, d = devicePixelRatio || 1, x = c.getContext('2d'), css = getComputedStyle(document.body), col = v => { const p = document.body.appendChild(el('i')); p.style.color = `var(${v})`; const r = getComputedStyle(p).color; p.remove(); return r; };
  c.width = W * d; c.height = rows * g * d; c.style.height = rows * g + 'px'; x.scale(d, d);
  const ok = col('--e3'), bad = col('--e2'), no = col('--line');
  for (let i = 0; i < n; i++) { x.fillStyle = i < +c.dataset.s ? bad : i < +c.dataset.n ? ok : no; x.fillRect(Math.floor(i / rows) * g, (i % rows) * g, g - 1, g - 1); }
});
paint();
new ResizeObserver(paint).observe(M);
