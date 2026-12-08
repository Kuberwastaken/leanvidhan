import {el, get, svg, num, ERAS, up} from './viz.js';
import {thread, ink, Loom, cloth, clothAt, piles, line, ms, T0, T1} from './weave.js';
import {strip, long, who} from './strip.js';
import * as E from './engine.js';
import * as G from './graphs.js';

const $ = i => document.getElementById(i);
const [D, S, R, B] = await Promise.all(['data.json', 'spans.json', 'refs.json', 'bills.json'].map(get));
const W = thread(D, S), L = new Loom($('loom'), W);
let C = ink(), now = T1, scene = 'hero';

/* ---- what happened, for the scroll through time ---- */
const EV = [['1950-01-26', 'It begins', 'The text adopted on 26 November 1949 comes into force: the Preamble and 395 articles.'], ['1951-06-18', 'The First Amendment', 'Sixteen months in. It widens the limits on speech, and protects land reform from the courts.'],
  ['1956-11-01', 'The Seventh', 'The States are redrawn by language. The old classes of State go, and whole articles with them.'], ['1963-10-05', 'The Sixteenth', '“The sovereignty and integrity of India” becomes a ground for restricting speech.'],
  ['1971-11-05', 'The Twenty-fourth', 'Parliament says it may amend any part of the Constitution. The Supreme Court had said otherwise.'], ['1975-08-01', 'The Emergency', 'An Emergency has been declared. The declaration is now beyond the courts.'],
  ['1977-01-03', 'The Forty-second', 'The largest of them all. It touches fundamental rights, the courts, and the Preamble.'], ['1979-06-20', 'The Forty-fourth', 'The repair. Green goes in where red was. The right to life is put beyond any emergency.'],
  ['1985-03-01', 'The Fifty-second', 'Members who cross the floor can lose their seats.'], ['1993-04-24', 'The Seventy-third and Seventy-fourth', 'Panchayats and municipalities. Two new Parts, the gold block in the middle.'],
  ['2002-01-01', 'A new century', 'Smaller repairs, new States, reservation in promotion, education as a right.'], ['2016-09-16', 'The Hundred and First', 'One goods and services tax for the whole country.'], ['2023-09-28', 'The Hundred and Sixth', 'One-third of seats for women is promised, once a census has been taken.'], ['2026-05-01', 'Today', '78,362 words in 472 provisions. 45,160 of the words are still those of 1949.']].map(e => [ms(e[0]), ...e.slice(1)]);
let evI = -1;
function clock(t) {
  let n = 0, c = 0;
  for (const a of W.A) { let s = 0; for (let i = a.first; i < a.last; i++) { const q = W.th[i]; if (q.b <= t && q.d > t) s += q.n; } if (s) { n++; c += s; } }
  $('sday').textContent = long(t);
  $('scount').textContent = `${n} provisions, about ${num(Math.round(c / 5.8 / 100) * 100)} words`;
  let k = EV.length - 1;
  while (k && EV[k][0] > t) k--;
  if (k !== evI) { evI = k; $('ev').replaceChildren(el('h3', '', EV[k][1]), el('p', '', EV[k][2])); $('ev').classList.remove('in'); void $('ev').offsetWidth; $('ev').classList.add('in'); }
}

/* ---- the pictures ---- */
const KIND = {power: 'e1', duty: 'e4', ban: 'e2', limit: 'e2', right: 'e3', immunity: 'e3'};
const O = $('over'), label = (x, y, t, at = {}) => { const e = svg('text', {x, y, ...at}); String(t).split('\n').forEach((s, i) => e.append(svg('tspan', {x, dy: i ? 18 : 0, class: i ? 'sub' : ''}, s))); O.append(e); return e; };
const faded = c => c.map((v, i) => v + (C.bg[i] - v) * .8);
const keys = list => { $('keys').replaceChildren(...list.map(([c, t]) => { const s = el('span'), i = el('i'); i.style.background = `var(--${c})`; s.append(i, t); return s; })); };
const ERK = ERAS.map((e, i) => [e[2].slice(2), i === 0 ? '1949' : innerWidth < 760 ? (i === 6 ? 'other' : e[0]) : i === 6 ? 'orders, ordinary Acts, the print' : `${e[0]}, ${e[1]}`]);
let arcs = null;
const bill = {};
B.B132.steps.forEach(s => { (bill[s.id] ??= []).push([s.pos || 0, (s.pos || 0) + (s.old || '').length]); });

const show = {
  hero: (w, h) => { keys(ERK); return cloth(W, w, h, now, q => [C.era[q.era]]); },
  time: (w, h) => { keys(ERK); return cloth(W, w, h, now, q => [C.era[q.era]]); },
  piles: (w, h) => {
    keys(ERK);
    const p = piles(W, w, h, C), sm = w < 700, v = y => p.Y[y].u * p.k / p.cw;
    O.append(svg('line', {x1: 0, x2: w, y1: p.base, y2: p.base, class: 'axis'}));
    for (let y = 1950; y <= 2020; y += sm ? 20 : 10) label(p.X(y), h - 6, y, {class: 'tick'});
    label(0, h - 6, '1949', {class: 'tick'});
    const note = (y, t, dx = 8, dy = 0) => label(p.X(y) + p.cw + dx, p.base - v(y) + 13 + dy, t);
    if (!sm) { label(p.X(1977) - 8, p.base - v(1977) + 12, '42nd Amendment\nin the Emergency', {'text-anchor': 'end'}); label(p.X(1977) + p.cw + 8, p.base + p.Y[1977].d * p.k / p.cw - 4, 'and what was undone', {class: 'sub'}); note(1993, '73rd and 74th\nvillages and towns'); label(p.X(1956) - 8, p.base - v(1956) + 12, '7th\nthe new States', {'text-anchor': 'end'}); note(1979, '44th\nthe repair'); note(2012, '97th\nco-operatives'); label(0, p.base - p.Y[1949].u * p.k / p.share - 12, 'The words of 1949'); } else { label(p.X(1977) - 6, p.base - v(1977) + 4, '42nd', {'text-anchor': 'end'}); label(p.X(1993) - 4, p.base - v(1993) + 4, '73rd, 74th', {'text-anchor': 'end'}); }
    return p.layout;
  },
  refs: (w, h) => {
    keys([['k', 'a reference that lands'], ['e2', 'one that does not']]);
    const base = h - 46, l = line(W, w, base, 22, q => C.era[q.era]), mid = id => { const i = W.ids[id]; return i == null ? null : (l.X[i][0] + l.X[i][1]) / 2; };
    arcs = {l, base, els: []};
    const arc = (a, b, bad) => { const p = mid(a), q = bad ? null : mid(b); if (p == null || (!bad && (q == null || a === b))) return; const r = Math.abs((q ?? p) - p) / 2, hh = Math.max(4, Math.min(r, 1e9) * Math.min(1, (base - 10) / (w / 2))), e = bad ? svg('path', {d: `M${p},${base - 3}v${-Math.min(90, h * .2)}`, class: 'arc bad'}) : svg('path', {d: `M${p},${base - 3}A${r},${hh} 0 0 ${q > p ? 1 : 0} ${q},${base - 3}`, class: 'arc'}); O.append(e); arcs.els.push([e, a, b]); };
    R.good.forEach(([a, b]) => arc(a, b)); R.bad.forEach(a => arc(a, null, true));
    const X = id => l.X[W.ids[id]][0];
    (w < 700 ? [['1', '1'], ['124', '124'], ['243', '243'], ['352', '352']] : [['1', 'Article 1'], ['52', '52, the President'], ['124', '124, the Supreme Court'], ['243', '243, panchayats'], ['324', '324, elections'], ['368', '368']]).forEach(([id, t]) => { label(X(id), h - 6, t, {class: 'tick'}); });
    return l.layout;
  },
  rules: (w, h) => { keys([['e1', 'may, 678'], ['e4', 'must, 471'], ['e2', 'must not or only so far, 334'], ['e3', 'rights and immunities, 147'], ['e6', 'meanings, procedure and the rest']]); return cloth(W, w, h, T1, (q, i, a, ai) => { const k = KIND[q.k]; return [k ? C[k] : C.e6, k ? 1 : .38, ai / 507]; }); },
  faults: (w, h) => {
    keys([['faint', 'as the law has it'], ['e2', 'not what any Act says']]);
    const rows = Math.max(24, Math.round(h / (w < 700 ? 6.2 : 8.4))), rh = h / rows, seen = new Set();
    W.th.forEach(q => { if (!q.f || seen.has(q.a)) return; seen.add(q.a); });
    const at = cloth(W, w, h, T1, q => [q.f ? C.e2 : faded(C.k)]), pos = {};
    at((i, x, y) => { const q = W.th[i]; if (q.f && !(q.a in pos)) pos[q.a] = [x, y]; });
    const used = [];
    Object.entries(pos).forEach(([a, [x, y]]) => { const id = W.A[a].id, g = svg('a', {href: `${up}law/${id}/`}), tw = id.length * 9 + 14, lx = Math.min(w - tw, Math.max(0, x - tw / 2)), ly = used.some(u => Math.abs(u[0] - lx) < 50 && Math.abs(u[1] - (y - 26)) < 22) ? y + 12 : Math.max(0, y - 26); used.push([lx, ly]); g.append(svg('rect', {x: lx, y: ly, width: tw, height: 21, rx: 2, class: 'flag'}), svg('text', {x: lx + tw / 2, y: ly + 15.5, 'text-anchor': 'middle', class: 'flagt'}, id)); O.append(g); });
    return cloth(W, w, h, T1, q => [q.f ? C.e2 : faded(C.k), 1, 0]);
  },
  proof: (w, h) => { keys([['e3', 'replayed from 1949 and equal to the official text']]); return cloth(W, w, h, T1, (q, i, a, ai) => [C.e3, .55 + .45 * ((ai * 7919) % 97) / 97, ai / 507]); },
  bill: (w, h) => { keys([['faint', 'untouched'], ['k', 'in an article it amends'], ['e2', 'words it removes']]); return cloth(W, w, h, T1, (q, i, a) => { const s = bill[a.id]; if (!s) return [faded(C.k)]; return [s.some(([x, y]) => x < q.p + q.n && y > q.p) ? C.e2 : C.k]; }); },
};
function paint(time) {
  const p = $('pic'), w = p.clientWidth, h = p.clientHeight;
  O.setAttribute('viewBox', `0 0 ${w} ${h}`);
  O.textContent = '';
  arcs = null;
  const l = show[scene](w, h);
  O.style.animation = 'none';
  void O.getBoundingClientRect();
  O.style.animation = time > 0 && scene !== 'hero' && scene !== 'time' ? '' : 'none';
  L.to(l, time);
  $('story').dataset.s = scene;
}

/* ---- scrolling ---- */
const ORDER = [['hero', .9], ['time', 4.2], ['piles', 1.15], ['refs', 1.15], ['rules', 1], ['faults', 1.1], ['proof', 1], ['bill', 1]], caps = Object.fromEntries([...document.querySelectorAll('.cap')].map(c => [c.dataset.c, c]));
const total = ORDER.reduce((s, o) => s + o[1], 0);
$('story').style.height = `${(total + .6) * 100}vh`;
let drag = null;
function where() { const y = Math.max(0, -$('story').getBoundingClientRect().top) / innerHeight; let s = 0; for (const [k, n] of ORDER) { if (y < s + n || k === 'bill') return [k, Math.min(1, (y - s) / n)]; s += n; } }
const T = strip($('tl'), D, v => { drag = v; now = v; if (scene === 'hero') { L.to(show.hero(L.w, L.h), 0); T.set(now); } });
function scroll() {
  const [k, p] = where(), was = scene;
  if (k === 'time') { now = T0 + (T1 - T0) * Math.min(1, Math.max(0, (p - .04) / .9)); drag = null; } else if (k !== 'hero' || drag == null) now = T1;
  if (k !== was) {
    caps[was].classList.remove('on');
    caps[k].classList.add('on');
    scene = k;
    paint(k === 'time' && was === 'hero' ? 900 : 1300);
  } else if (k === 'time') L.to(show.time(L.w, L.h), 0);
  if (k === 'time') clock(now);
  T.set(now);
}
let tick = 0;
addEventListener('scroll', () => { if (!tick) tick = requestAnimationFrame(() => { tick = 0; scroll(); }); }, {passive: true});
let rw = 0;
new ResizeObserver(() => { const w = $('pic').clientWidth * 1e4 + $('pic').clientHeight; if (w !== rw) { rw = w; T.draw(); T.set(now); paint(0); } }).observe($('pic'));
matchMedia('(prefers-color-scheme:dark)').addEventListener('change', () => { C = ink(); paint(0); T.draw(); });
clock(T0);
/* opening: the cloth is woven once, from 1949 to today */
if (!L.calm && scrollY < 40) {
  const s = performance.now(), run = n => { if (scene !== 'hero' || drag != null) { now = drag ?? T1; return; } const k = Math.min(1, (n - s) / 2600); now = T0 + (T1 - T0) * (1 - (1 - k) ** 2); L.to(show.hero(L.w, L.h), 0); T.set(now); if (k < 1) requestAnimationFrame(run); };
  now = T0;
  requestAnimationFrame(run);
}
scroll();

/* ---- pointing at a thread ---- */
const tip = $('tip'), same = (a, b) => b && a.a === b.a && a.act === b.act && a.b === b.b && a.d === b.d;
/* the words of a thread, out to whole words */
const words = i => { const q = W.th[i], p = W.th[i - 1], n = W.th[i + 1], l = same(q, p) ? p.w : '', r = same(q, n) ? n.w : ''; return (l ? '… ' + (/\S*$/.exec(l)[0]) : '') + q.w.trimEnd() + (r ? (/^\S*/.exec(q.w.endsWith(' ') ? ' ' : r)[0]) + ' …' : ''); };
$('pic').onpointermove = e => {
  const r = $('pic').getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
  if (scene === 'refs' && arcs) {
    const i = arcs.l.X.findIndex(p => x >= p[0] - .4 && x <= p[1] + .4), a = i < 0 ? null : W.A[i].id;
    if (!a) return;
    const out = new Set(), inn = new Set();
    arcs.els.forEach(([n, p, q]) => { const on = p === a || q === a; n.classList.toggle('lit', on); if (p === a && q) out.add(q); if (q === a) inn.add(p); });
    O.classList.add('pick');
    const s = $('refsay'), l = el('a', '', `${a}. ${W.A[i].t}`);
    l.href = `law/${a}/`;
    s.replaceChildren(l, `. ${out.size ? `Names ${[...out].join(', ')}. ` : ''}${inn.size ? `Named by ${[...inn].join(', ')}.` : ''}`);
    return;
  }
  const i = L.hit(x, y), q = i < 0 ? null : W.th[i];
  tip.hidden = !q;
  $('pic').style.cursor = q ? 'pointer' : '';
  if (!q) return;
  const a = W.A[q.a];
  tip.replaceChildren(el('b', '', a.id === 'PREAMBLE' ? 'Preamble' : `${a.id}. ${a.t}`), el('q', '', words(i)), el('span', '', `${who(q.act, D.acts)}${q.d < Infinity && scene === 'piles' ? `, removed ${long(q.d)}` : ''}`));
  tip.style.left = Math.max(0, Math.min(r.width - 290, x + 14)) + 'px';
  tip.style.top = (y > r.height - 130 ? y - 118 : y + 16) + 'px';
  tip.dataset.u = a.id;
};
$('pic').onpointerleave = () => { tip.hidden = true; O.classList.remove('pick'); };
$('pic').onclick = e => { if (e.target.closest('a')) return; if (!tip.hidden && e.pointerType !== 'touch') location.href = `law/${tip.dataset.u}/${scene === 'hero' || scene === 'time' ? '' : ''}`; };

/* ---- below the story ---- */
G.meaning(); G.rings(D); G.lives(W, D); G.follow(); G.machine(); G.broken(); G.size(); G.fines(); G.voice();
const {ask} = await import('./asking.js'), Q = await import('./ask.js'), P = await Q.load();
const askd = s => { $('haq').value = s; [...$('htry').children].forEach(b => b.setAttribute('aria-pressed', b.textContent === s)); const r = Q.order(ask(P, s)); $('hsay').textContent = s === 'internal disturbance' ? 'In 1975 these two words were enough to declare an Emergency. They left article 352 in 1979, and came back for Punjab in 1988.' : Q.sum(r, s); Q.ribbons($('hrib'), r.slice(0, 9)); $('hmore').href = 'docs/ask/#q=' + encodeURIComponent(s); };
const ASK = ['internal disturbance', 'Rajpramukh', 'socialist', 'Anglo-Indian', 'secret ballot', 'women'];
G.tabs($('htry'), ASK, i => askd(ASK[i]));
let tm;
$('haq').oninput = () => { clearTimeout(tm); tm = setTimeout(() => askd($('haq').value), 200); };
$('haf').onsubmit = e => { e.preventDefault(); askd($('haq').value); };

const law = await get('law.json'), TRY = [['Votes at sixteen', '326', 'clause "2" in a326 replace "eighteen years" with "sixteen years"'], ['A six-year Lok Sabha', '83', 'clause "2" in a83 replace "five years from the date appointed" with "six years from the date appointed"'], ['Abolish the Election Commission', '324', 'clause "2" strike a324'], ['A right to health', '21B', 'clause "2" create a21B "Right to health" "The State shall provide health care to every person.\\n"'], ['Let an Emergency suspend life', '359', 'clause "2" in a359 within "(1) Where a Proclamation" replace "(except articles 20 and 21) as may be" with "as may be"']];
const change = k => {
  const [n, id, c] = TRY[k], r = E.enact(E.parse(`bill X "x" at 20270101 where\n  ${c}`), law.law), t = E.test(law.tests, r, law.law), f = t.filter(x => !x.ok), loose = E.lint(r, law.law).filter(x => x.kind === 'dangling').length, was = law.law[id], d = $('wd');
  [...$('wtry').children].forEach((b, i) => b.setAttribute('aria-pressed', i === k));
  $('wt').textContent = `Article ${id}, ${r.titles[id] || law.titles[id]}`;
  d.textContent = '';
  const cut = (w, first, last) => w.length < 420 ? w : (first ? '' : w.slice(0, 150).replace(/\S*$/, '')) + '… ' + (last ? '' : w.slice(-190).replace(/^\S*\s/, ''));
  if (r.after[id] == null) d.append(el('del', '', was.slice(0, 520).replace(/\S*$/, '…'))); else if (!was) d.append(el('ins', '', r.after[id])); else { const P = E.diff(was, r.after[id]); P.forEach(([w, x], i) => d.append(x === 'same' ? cut(w, i === 0, i === P.length - 1) : el(x === 'old' ? 'del' : 'ins', '', w))); }
  $('wv').textContent = `It fits. ${f.length ? `${f.length} of ${t.length} tests would no longer hold` : `All ${t.length} tests still hold`}${loose ? `, and ${loose} other article${loose > 1 ? 's' : ''} would point at nothing` : ''}.`;
  $('wdots').replaceChildren(...t.map(x => { const i = el('i', x.ok ? 'ok' : 'x'); i.title = x.d; return i; }));
  $('wf').replaceChildren(...f.map(x => el('li', '', x.d)));
};
TRY.forEach(([n], k) => { const b = el('button', '', n); b.onclick = () => change(k); $('wtry').append(b); });
change(0);
