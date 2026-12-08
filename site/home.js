import * as E from './engine.js';
import {minis, el, cloth} from './viz.js';

const $ = i => document.getElementById(i);
const STATUS = {
  B132: 'Passed by both Houses, 1 and 3 December 2026. Six of the fourteen States it needs had ratified by 8 December, as reported.',
  B131: 'Defeated in the Lok Sabha on 17 April 2026: 298 to 230, where 352 were needed.',
  B130: 'Before a Joint Committee since 2025.', B129: 'Before a Joint Committee since 2024.'};
const [L, text] = await Promise.all([fetch('law.json').then(r => r.json()), Promise.all(Object.keys(STATUS).map(b => fetch(`src/${b}.lean`).then(r => r.text()).then(t => [b, t]))).then(Object.fromEntries)]);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
let timers = [];

function run(name) {
  timers.forEach(clearTimeout);
  timers = [];
  const bill = E.parse(text[name]), r = E.enact(bill, L.law), tests = E.test(L.tests, r, L.law), found = E.lint(r, L.law);
  const src = $('src'), dots = $('dots');
  src.textContent = dots.textContent = $('fell').textContent = $('rat').textContent = '';
  $('fit').textContent = '0';
  $('fitof').textContent = `of ${r.steps.length} clauses fit the official text`;
  $('hold').textContent = '0';
  $('status').textContent = STATUS[name];
  const cut = s => { s = s.replace(/\s+/g, ' ').trim(); return s.length > 92 ? s.slice(0, 89) + '…' : s; };
  const head = el('div', 'hd');
  head.append(el('b', '', 'bill '), bill.name, ' ', el('i', '', `"${bill.title}"`));
  src.append(head);
  const lines = r.steps.map((s, i) => {
    const d = el('div', 'cl'), c = bill.clauses[i], k = el('span', 'ck', '');
    d.append(k, el('b', '', 'clause '), el('i', '', `"${s.sec}" `), c.op === 'create' ? el('b', '', 'create ') : 'in ', el('u', '', c.art), ' ');
    if (c.op === 'replace') d.append(el('b', '', 'replace '), el('i', '', `"${cut(c.old)}"`), el('b', '', ' with '), el('i', '', `"${cut(c.new)}"`));
    else if (c.op === 'insert') d.append(el('b', '', 'after '), el('i', '', `"${cut(c.old)}"`), el('b', '', ' insert '), el('i', '', `"${cut(c.new)}"`));
    else if (c.op === 'strike') d.append(el('b', '', 'strike '), el('i', '', `"${cut(c.old)}"`));
    else d.append(el('b', '', (c.op === 'create' ? '' : c.op) + ' '), el('i', '', `"${cut(c.new)}"`));
    src.append(d);
    return d;
  });
  const ds = tests.map(t => { const i = el('i'); i.title = t.d; dots.append(i); return i; });
  const step = calm ? 0 : 110, at = (ms, f) => { if (calm) f(); else timers.push(setTimeout(f, ms)); };
  lines.forEach((d, i) => at(250 + i * step, () => {
    d.classList.add(r.steps[i].ok ? 'ok' : 'no');
    $('fit').textContent = i + 1;
    if (!calm) src.scrollTop = Math.max(0, d.offsetTop - src.clientHeight + 60);
  }));
  const t0 = 400 + lines.length * step;
  let held = 0;
  tests.forEach((t, i) => at(t0 + i * 28, () => {
    ds[i].className = t.ok ? 'ok' : 'x';
    if (t.ok) $('hold').textContent = ++held;
    else $('fell').append(el('li', '', t.d));
  }));
  at(t0 + tests.length * 28 + 120, () => {
    if (!calm) src.scrollTop = 0;
    const n = [...new Set(found.filter(f => f.kind === 'ratify').map(f => f.art))];
    $('rat').textContent = n.length ? `Needs half the States as well: it changes article${n.length > 1 ? 's' : ''} ${n.join(', ').replace(/, (\w+)$/, ' and $1')}, which the proviso to article 368(2) protects.`
      : 'None of these articles is on the proviso to article 368(2), so on its words it needs no State.';
  });
}
$('pick').onchange = () => run($('pick').value);
$('again').onclick = () => run($('pick').value);
run('B132');
minis();
cloth($('cloth'), $('legend'), '1977-02-01');
import('./ask.js').then(async A => {
  const {ask} = await import('./asking.js'), P = await A.load();
  A.ribbons($('hrib'), A.order(ask(P, 'internal disturbance')));
});
$('haf').onsubmit = e => { e.preventDefault(); location.href = 'ask/#q=' + encodeURIComponent($('haq').value); };
