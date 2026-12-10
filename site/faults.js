import {el, get, fig, svg, up} from './viz.js';
import {diff} from './engine.js';
const $ = i => document.getElementById(i), D = await get('faults.json'), F = D.faults;
const FAM = ['Logic', 'Print', 'Reference', 'Alignment', 'Grammar', 'Status', 'Apparatus'], G = {proved: 'Proved in Lean', model: 'Proved of a model', mechanical: 'Found by script', official: 'The edition says so', read: 'Found by reading'};
let fam = null, grade = null;

/* each fault is one strip of its own words, stacked by family */
const words = f => (f.print || f.q || f.why || f.head).slice(0, 260);
FAM.forEach(k => {
  const xs = F.filter(f => f.family === k), col = el('button', 'col');
  col.dataset.fam = k;
  const pile = el('span', 'pile');
  xs.forEach(f => { const s = el('span', `st g-${f.grade}`, words(f)); pile.append(s); });
  col.append(el('b', '', xs.length), pile, el('span', 'nm', k));
  col.onclick = () => { fam = fam === k ? null : k; draw(); };
  $('stack').append(col);
});
$('stack').removeAttribute('aria-hidden');
const fl = $('filters');
const chip = (t, f, on) => { const b = el('button', 'chip', t); b.onclick = f; b.on = on; fl.append(b); return b; };
chip('Everything', () => { fam = grade = null; draw(); }, () => !fam && !grade);
Object.entries(G).forEach(([k, t]) => chip(`${t}, ${F.filter(f => f.grade === k).length}`, () => { grade = grade === k ? null : k; draw(); }, () => grade === k));

/* show what differs between the law and the print */
document.querySelectorAll('q[data-d]').forEach(q => {
  const mine = q.textContent, other = q.dataset.d;
  if (mine.length > 900 || other.length > 900) return;
  const d = diff(mine, other), same = d.filter(x => x[1] === 'same').reduce((s, x) => s + x[0].length, 0);
  if (same < mine.length * .3) return;
  q.textContent = '';
  d.forEach(([w, k]) => { if (k === 'same') q.append(w); else if (k === 'old') q.append(el('b', '', w)); });
});

let tl;
function draw() {
  let n = 0;
  document.querySelectorAll('.ft').forEach(a => { const ok = (!fam || a.dataset.fam === fam) && (!grade || a.dataset.g === grade); a.hidden = !ok; n += ok; });
  $('count').textContent = n === F.length ? `All ${n}` : `${n} of ${F.length}`;
  document.querySelectorAll('.col').forEach(c => { c.classList.toggle('dim', !!fam && c.dataset.fam !== fam); c.setAttribute('aria-pressed', fam === c.dataset.fam); });
  [...fl.children].forEach(b => b.setAttribute('aria-pressed', b.on()));
  tl?.go();
}
/* when each began */
const dated = F.filter(f => f.since && f.kind !== 'repealed law cited');
tl = fig($('when-chart'), (s, W, H) => {
  const X = y => 10 + (y - 1950) / 77 * (W - 20), bins = {};
  for (let y = 1950; y <= 2020; y += W < 600 ? 20 : 10) s.append(svg('line', {x1: X(y), x2: X(y), y1: 22, y2: H - 22, class: 'grid'}), svg('text', {x: X(y), y: H - 4, 'text-anchor': y === 1950 ? 'start' : 'middle'}, y));
  s.append(svg('line', {x1: 0, x2: W, y1: H - 22, y2: H - 22, class: 'axis'}), svg('text', {x: 0, y: 13}, 'The day each fault began, where the history shows it'));
  dated.filter(f => (!fam || f.family === fam) && (!grade || f.grade === grade)).forEach(f => {
    const y = +f.since.slice(0, 4) + (+f.since.slice(5, 7) - 1) / 12, b = Math.round(X(y) / 11), k = bins[b] = (bins[b] || 0) + 1, per = Math.floor((H - 56) / 11);
    const c = svg('circle', {cx: b * 11 - Math.floor((k - 1) / per) * 11, cy: H - 30 - ((k - 1) % per) * 11, r: 4.5, class: 'pt g-' + f.grade});
    c.append(svg('title', {}, `${f.head}. ${f.since}`));
    c.onclick = () => { location.hash = 'f' + f.id; };
    s.append(c);
  });
});
const jump = () => { const a = document.getElementById(location.hash.slice(1)); if (a) { fam = grade = null; draw(); a.scrollIntoView({block: 'center'}); a.classList.add('flash'); setTimeout(() => a.classList.remove('flash'), 1600); } };
addEventListener('hashchange', jump);
draw();
if (location.hash) jump();
