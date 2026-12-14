import {el, get, svg, num, ERAS, up} from './viz.js';
import {thread, ink, Loom, cloth, piles, line, ms, T0, T1} from './weave.js';
import {strip, long, who} from './strip.js';
import * as G from './graphs.js';
import * as F from './figures.js';
import * as I from './ideas.js';
import {beside, card, away, sheet, touch} from './float.js';

const $ = i => document.getElementById(i);
/* each file is fetched once; the hero waits for its own two only */
const P8 = f => (P8[f] ??= get(f));
P8('intro.json');
const [D, S] = await Promise.all(['data.json', 'spans.json'].map(P8));
['refs.json', 'bills.json', 'faults.json', 'law.json'].forEach(P8);   /* the rest, once the hero has what it needs */
const W = thread(D, S);
let C = ink();
const small = () => innerWidth < 760, faded = c => c.map((v, i) => v + (C.bg[i] - v) * .8);
const key = (box, list) => box.replaceChildren(...list.map(([c, t]) => { const s = el('span'), i = el('i'); i.style.background = `var(--${c})`; s.append(i, t); return s; }));
const ERK = () => ERAS.map((e, i) => [e[2].slice(2), i === 0 ? '1949' : small() ? (i === 6 ? 'other' : e[0]) : i === 6 ? 'orders, ordinary Acts, the print' : `${e[0]}, ${e[1]}`]);

/* ---- the words of a thread, out to whole words ---- */
const same = (a, b) => b && a.a === b.a && a.act === b.act && a.b === b.b && a.d === b.d;
const words = i => { const q = W.th[i], p = W.th[i - 1], n = W.th[i + 1], l = same(q, p) ? p.w : '', r = same(q, n) ? n.w : ''; return (l ? '… ' + /\S*$/.exec(l)[0] : '') + q.w.trimEnd() + (r ? /^\S*/.exec(q.w.endsWith(' ') ? ' ' : r)[0] + ' …' : ''); };
/* what a thread says, beside the pointer; on a touch screen, in the sheet */
function tips(box, L) {
  const of = e => { const r = box.getBoundingClientRect(), i = L()?.hit(e.clientX - r.left, e.clientY - r.top, touch ? 9 : 4) ?? -1; return i < 0 ? null : i; };
  const nodes = i => { const q = W.th[i], a = W.A[q.a], l = el('a', '', 'Open this article'); l.href = `${up}law/${a.id}/`; return [el('b', '', a.id === 'PREAMBLE' ? 'The Preamble' : `Article ${a.id}. ${a.t}`), el('q', '', words(i)), el('span', 'k', `${q.act === 0 ? 'Written in 1949' : `Added by the ${who(q.act, D.acts)}`}${q.d < Infinity ? `, removed ${long(q.d)}` : ''}`), ...(touch ? [l] : [])]; };
  if (touch) { box.addEventListener('click', e => { if (e.target.closest('.flagg')) return; const i = of(e); if (i != null) sheet(nodes(i)); }); return; }
  box.addEventListener('pointermove', e => { if (e.target.closest('.flagg')) return; const i = of(e); box.style.cursor = i == null ? '' : 'pointer'; if (i == null) away(); else card(e, nodes(i)); });
  box.addEventListener('pointerleave', away);
  box.addEventListener('click', e => { if (e.target.closest('.flagg')) return; const i = of(e); if (i != null) location.href = `${up}law/${W.A[W.th[i].a].id}/`; });
}

/* ------------------------------------------------------------------ the hero */
const EV = [['1950-01-26', 'It begins. The text adopted on 26 November 1949 comes into force.'], ['1951-06-18', 'The First Amendment widens the limits on speech and protects land reform from the courts.'], ['1956-11-01', 'The Seventh redraws the States. The old classes of State go, and whole articles with them.'], ['1963-10-05', 'The Sixteenth makes “the sovereignty and integrity of India” a ground for restricting speech.'],
  ['1971-11-05', 'The Twenty-fourth says Parliament may amend any part of the Constitution. The Supreme Court had said otherwise.'], ['1975-08-01', 'The Emergency. Its declaration is put beyond the courts.'], ['1977-01-03', 'The Forty-second, the largest of them all, touches rights, the courts and the Preamble.'], ['1979-06-20', 'The Forty-fourth is the repair. Green goes in where red was.'],
  ['1985-03-01', 'The Fifty-second: members who cross the floor can lose their seats.'], ['1993-04-24', 'The Seventy-third and Seventy-fourth add panchayats and municipalities, the gold block in the middle.'], ['2002-01-01', 'A new century: smaller repairs, new States, education as a right.'], ['2016-09-16', 'The Hundred and First makes one goods and services tax for the whole country.'], ['2023-09-28', 'The Hundred and Sixth promises women one-third of seats, once a census has been taken.'], ['2026-05-01', 'Today: 78,362 words in 472 provisions. 45,159 of the words are still those of 1949.']].map(e => [ms(e[0]), e[1]]);
const hero = new Loom($('loom'), W), T = strip($('tl'), D, v => { stop(); at(v); });
let now = T1, raf = 0, playing = false;
function at(t) {
  now = t;
  hero.size();
  hero.to(cloth(W, hero.w, hero.h, t, q => [C.era[q.era]]), 0);
  T.set(t);
  let n = 0, c = 0;
  for (const a of W.A) { let s = 0; for (let i = a.first; i < a.last; i++) { const q = W.th[i]; if (q.b <= t && q.d > t) s += q.n; } if (s) { n++; c += s; } }
  $('sday').textContent = long(t);
  $('scount').textContent = `${n} provisions, about ${num(Math.round(c / 5.8 / 100) * 100)} words`;
  let k = EV.length - 1;
  while (k && EV[k][0] > t) k--;
  if ($('ev').textContent !== EV[k][1]) $('ev').textContent = EV[k][1];
}
const face = t => { const b = $('play'); b.title = t; b.setAttribute('aria-label', t); b.classList.toggle('on', playing); };
const stop = () => { cancelAnimationFrame(raf); playing = false; face('Play 76 years'); };
function play(time, from = now >= T1 ? T0 : now) { stop(); playing = true; face('Pause'); const s = performance.now(), d = time * (T1 - from) / (T1 - T0), f = n => { const k = Math.min(1, (n - s) / d); at(from + (T1 - from) * k); if (k < 1) raf = requestAnimationFrame(f); else stop(); }; raf = requestAnimationFrame(f); }
$('play').onclick = () => { if (playing) stop(); else play(26000); };
tips($('pic'), () => hero);
/* drag sideways across the cloth to move through time; a vertical swipe still scrolls the page */
{
  const box = $('pic');
  let x0 = null, t0 = 0, moved = false;
  box.addEventListener('pointerdown', e => { x0 = e.clientX; t0 = now; moved = false; if (e.pointerType === 'mouse') box.setPointerCapture(e.pointerId); });
  box.addEventListener('pointermove', e => {
    if (x0 == null || (e.pointerType === 'mouse' && !e.buttons)) return;
    const dx = e.clientX - x0;
    if (!moved && Math.abs(dx) < 8) return;
    moved = true; box.classList.add('scrub'); away();
    stop(); at(Math.max(T0, Math.min(T1, t0 + dx / box.clientWidth * (T1 - T0))));
  });
  const end = () => { x0 = null; box.classList.remove('scrub'); };
  ['pointerup', 'pointercancel'].forEach(k => box.addEventListener(k, end));
  box.addEventListener('click', e => { if (moved) { e.stopImmediatePropagation(); e.preventDefault(); moved = false; } }, true);
}
let hw = 0;
new ResizeObserver(() => { const k = $('pic').clientWidth * 1e4 + $('pic').clientHeight; if (k !== hw) { hw = k; T.draw(); at(now); key($('keys'), ERK()); } }).observe($('pic'));

/* ------------------------------------------------------------------ the same threads, in other arrangements */
const pics = [];
/** Starts as the cloth. Moves into its own arrangement the first time it is seen. The page scrolls as any page does. */
function picture(id, build) {
  const box = $(id), c = el('canvas'), o = svg('svg', {'aria-hidden': true}), k = el('div', 'keys');
  box.append(c, o);
  box.after(k);
  const p = {box, o, k, L: null, on: false, go(time = 0) {
    if (!p.L || !p.on) return;
    const w = box.clientWidth, h = box.clientHeight;
    if (!w) return;
    o.setAttribute('viewBox', `0 0 ${w} ${h}`);
    o.textContent = '';
    o.classList.toggle('late', time > 0);
    p.L.to(build(w, h, p), time);
  }};
  const start = () => { if (p.L) return; p.L = new Loom(c, W); p.L.size(); p.L.to(cloth(W, p.L.w, p.L.h, T1, q => [C.era[q.era]]), 0); box.classList.add('ready'); };
  new IntersectionObserver((e, io) => { if (!e[0].isIntersecting) return; io.disconnect(); start(); }, {rootMargin: '600px'}).observe(box);
  new IntersectionObserver((e, io) => { if (!e[0].isIntersecting) return; io.disconnect(); start(); p.on = true; p.go(id === 'refp' || id === 'piles' ? 2400 : 1400); }, {threshold: id === 'refp' || id === 'piles' ? .55 : .3}).observe(box);
  let was = 0;
  new ResizeObserver(() => { const z = box.clientWidth * 1e4 + box.clientHeight; if (was && z !== was) p.go(0); was = z; }).observe(box);
  pics.push(p);
  return p;
}
const label = (o, x, y, t, at = {}) => { const e = svg('text', {x, y, ...at}); String(t).split('\n').forEach((s, i) => e.append(svg('tspan', {x, dy: i ? 18 : 0, class: i ? 'sub' : ''}, s))); o.append(e); };

const P1 = picture('piles', (w, h, {o, k}) => {
  key(k, ERK());
  const p = piles(W, w, h, C), sm = w < 700, v = y => p.Y[y].u * p.k / p.cw, L = (...a) => label(o, ...a), note = (y, t) => L(p.X(y) + p.cw + 8, p.base - v(y) + 13, t);
  o.append(svg('line', {x1: 0, x2: w, y1: p.base, y2: p.base, class: 'axis'}));
  for (let y = 1950; y <= 2020; y += sm ? 20 : 10) L(p.X(y), h - 6, y, {class: 'tick'});
  L(0, p.base - p.Y[1949].u * p.k / p.share - 12, sm ? '1949' : 'The words of 1949');
  if (sm) { L(p.X(1977) - 6, p.base - v(1977) + 4, '42nd', {'text-anchor': 'end'}); L(p.X(1993) - 4, p.base - v(1993) + 4, '73rd, 74th', {'text-anchor': 'end'}); } else { L(p.X(1977) - 8, p.base - v(1977) + 12, '42nd Amendment\nin the Emergency', {'text-anchor': 'end'}); L(p.X(1977) + p.cw + 8, p.base + p.Y[1977].d * p.k / p.cw - 4, 'and what was undone', {class: 'sub'}); note(1993, '73rd and 74th\nvillages and towns'); L(p.X(1956) - 8, p.base - v(1956) + 12, '7th\nthe new States', {'text-anchor': 'end'}); note(1979, '44th\nthe repair'); note(2012, '97th\nco-operatives'); }
  return p.layout;
});
tips($('piles'), () => P1.L);

/* woven once, from 1949 to today */
if (!hero.calm && scrollY < 60) { now = T0; play(2600, T0); } else at(T1);
$('pic').classList.add('ready');

/* ------------------------------------------------------------------ everything else */
/* each figure draws when you come near it, as soon as its own data is here, and on its own, so one failure cannot blank the page */
const io8 = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) return; io8.unobserve(e.target); (async () => e.target._run())().catch(x => console.error(x)); }), {rootMargin: '1000px 0px'});
const when = (id, f) => { const t = $(id); if (!t) return; t._run = f; io8.observe(t); };
const lawP = () => P8('law.json');
when('mtabs', () => G.meaning());
when('p2c', async () => F.primer(await P8('intro.json')));
when('n8t', async () => F.numbers(await P8('intro.json')));
when('ring', () => G.rings(D));
when('life', () => G.lives(W, D));
when('mac', () => G.machine());
when('brk', () => G.broken());
when('fixf', async () => I.lasting(await P8('faults.json')));
when('al8', () => F.report());
when('fines', () => G.fines());
when('voice', () => G.voice());
when('trf', async () => I.tries(await lawP()));
when('exp', () => I.expiry());
when('pwf', () => I.power());
when('rpf', () => I.repeal());
when('ptx', async () => F.tryit(await lawP()));
{ let done = false; const go = () => { if (done) return; done = true; return F.past(); }; when('pch', go); when('ptry', go); }
when('net3d', () => I.net());
when('haq', async () => F.asking(await lawP()));
const [R, B, FA, law] = await Promise.all(['refs.json', 'bills.json', 'faults.json', 'law.json'].map(P8));

let arcs = null;
const tell = a => {
  const out = new Set(), inn = new Set(), s = $('refsay'), i = W.ids[a], l = el('a', '', `${a}. ${W.A[i].t}`);
  R.good.forEach(([p, q]) => { if (p === a && q !== a) out.add(q); if (q === a && p !== a) inn.add(p); });
  l.href = `${up}law/${a}/`;
  s.replaceChildren(l, `. ${out.size ? `Mentions articles ${[...out].join(', ')}. ` : ''}${inn.size ? `Mentioned by ${[...inn].join(', ')}.` : ''}${!out.size && !inn.size ? 'It mentions no other article, and none mentions it.' : ''}`);
};
const P2 = picture('refp', (w, h, {o, k}) => {
  key(k, [['k', 'mentions an article that exists'], ['e2', 'mentions one that was deleted']]);
  const base = h - 46, l = line(W, w, base, 22, q => C.era[q.era]), mid = id => { const i = W.ids[id]; return i == null ? null : (l.X[i][0] + l.X[i][1]) / 2; };
  arcs = {l, els: []};
  const arc = (a, b, bad) => { const p = mid(a), q = bad ? null : mid(b); if (p == null || (!bad && (q == null || a === b))) return; const r = Math.abs((q ?? p) - p) / 2, hh = Math.max(4, r * Math.min(1, (base - 10) / (w / 2))), e = bad ? svg('path', {d: `M${p},${base - 3}v${-Math.min(90, h * .2)}`, class: 'arc bad'}) : svg('path', {d: `M${p},${base - 3}A${r},${hh} 0 0 ${q > p ? 1 : 0} ${q},${base - 3}`, class: 'arc'}); o.append(e); arcs.els.push([e, a, b]); };
  R.good.forEach(([a, b]) => arc(a, b));
  R.bad.forEach(a => arc(a, null, true));
  (w < 700 ? [['1', '1'], ['124', '124'], ['243', '243'], ['352', '352']] : [['1', 'Article 1'], ['52', '52, the President'], ['124', '124, the Supreme Court'], ['243', '243, panchayats'], ['324', '324, elections'], ['368', '368']]).forEach(([id, t]) => label(o, l.X[W.ids[id]][0], h - 6, t, {class: 'tick'}));
  return l.layout;
});
const follow = e => { if (!arcs) return; const x = e.clientX - P2.box.getBoundingClientRect().left, i = arcs.l.X.findIndex(p => x >= p[0] - .4 && x <= p[1] + .4); if (i < 0) return; const a = W.A[i].id; arcs.els.forEach(([n, p, q]) => n.classList.toggle('lit', p === a || q === a)); P2.o.classList.add('pick'); if (a !== 'PREAMBLE') tell(a); };
P2.box.addEventListener('pointermove', follow);
P2.box.addEventListener('click', follow);
P2.box.addEventListener('pointerleave', () => P2.o.classList.remove('pick'));
tell('359');
beside($('refp'), $('refsay'));

const KIND = {power: 'e1', duty: 'e4', ban: 'e2', limit: 'e2', right: 'e3', immunity: 'e3'}, KT = [['All', null, 'Grey lines are definitions, procedure and other details.'], ['May', 'e1', '678 powers. The President holds 175 of them and Parliament 161, though most of the President\'s are used on the advice of Ministers.'], ['Must', 'e4', '471 things that someone must do.'], ['Must not', 'e2', '139 things that are forbidden, and 195 limits on how far someone may go.'], ['Rights', 'e3', '82 rights and 65 immunities. Most are in Part III, near the top. The rest protect people who hold office.']];
let kk = 0;
const P3 = picture('kindp', (w, h, {k}) => { key(k, [['e1', 'may'], ['e4', 'must'], ['e2', 'must not, or only so far'], ['e3', 'rights and immunities'], ['e6', 'the rest']]); return cloth(W, w, h, T1, (q, i, a, ai) => { const c = KIND[q.k], on = c && (!KT[kk][1] || KT[kk][1] === c); return [on ? C[c] : C.e6, on ? 1 : KT[kk][1] ? .2 : .38, ai / 507]; }); });
G.tabs($('kt'), KT.map(k => k[0]), i => { kk = i; $('kindsay').textContent = KT[i][2]; P3.go(700); });
tips($('kindp'), () => P3.L);

const FP = FA.faults.filter(f => f.law && f.print);
/* a typo or one wrong word, or something bigger */
const slight = f => { const a = f.law.split(/\s+/), b = f.print.split(/\s+/); let i = 0, j = 0; while (i < a.length && i < b.length && a[i] === b[i]) i++; while (j < a.length - i && j < b.length - i && a[a.length - 1 - j] === b[b.length - 1 - j]) j++; return Math.max(a.length, b.length) - i - j <= 3; }, MILD = new Set(FA.faults.filter(f => f.law && f.print && slight(f)).map(f => f.id));
const compare = f => {
  const p = (t, q, other, c) => { const d = el('div'), x = el('q', c); let i = 0, j = 0; while (i < q.length && q[i] === other[i]) i++; while (j < q.length - i && j < other.length - i && q[q.length - 1 - j] === other[other.length - 1 - j]) j++; while (i && /\S/.test(q[i - 1])) i--; while (j && /\S/.test(q[q.length - j])) j--; const a = q.slice(0, i), z = q.slice(q.length - j); x.append(a.length > 130 ? '… ' + a.slice(-120).replace(/^\S*\s/, '') : a, el('b', '', q.slice(i, q.length - j)), z.length > 130 ? z.slice(0, 120).replace(/\S*$/, '') + '…' : z); d.append(el('span', 'k', t), x); return d; };
  return [p('What the law says', f.law, f.print, 'l'), p('What was printed in 2026', f.print, f.law, '')];
};
$('cmp').append(...compare(FP.find(f => f.art === '320')));
const P4 = picture('faultp', (w, h, {o, k}) => {
  key(k, [['e4', 'a typo or one wrong word'], ['e2', 'something bigger'], ['faint', 'printed correctly']]);
  const lay = cloth(W, w, h, T1, q => [q.f ? (MILD.has(q.f) ? C.e4 : C.e2) : faded(C.k)]), pos = {}, used = [];
  lay((i, x, y) => { const q = W.th[i]; if (q.f && !(q.a in pos)) pos[q.a] = [x, y]; });
  Object.entries(pos).forEach(([a, [x, y]]) => {
    const id = W.A[a].id, f = FP.find(f => f.art === id), tw = id.length * 9 + 14, lx = Math.min(w - tw, Math.max(0, x - tw / 2));
    let ly = Math.max(0, y - 26);
    const hit = y => used.some(u => Math.abs(u[0] - lx) < (u[2] + tw) / 2 + 2 && Math.abs(u[1] - y) < 23);
    while (hit(ly) && ly < h - 46) ly += 24;
    ly = Math.min(ly, h - 22);
    while (hit(ly) && ly > 24) ly -= 24;
    used.push([lx, ly, tw]);
    const g = svg('g', {class: 'flagg', tabindex: 0, role: 'button', 'aria-label': `Article ${id}`});
    g.dataset.a = id;
    if (!FP.some(x => x.art === id && !MILD.has(x.id))) g.classList.add('mild');
    g.append(svg('rect', {x: lx, y: ly, width: tw, height: 21, rx: 2, class: 'flag'}), svg('text', {x: lx + tw / 2, y: ly + 15.5, 'text-anchor': 'middle', class: 'flagt'}, id));
    if (f) {
      const l = el('a', '', 'Open this article'), N = () => [el('b', '', `Article ${id}. ${law.titles[id]}`), ...compare(f), el('p', '', f.why), ...(touch ? [l] : [])];
      l.href = `${up}law/${id}/`;
      if (!touch) { g.onpointermove = e => { e.stopPropagation(); card(e, N(), true); }; g.onpointerleave = away; }
      g.onclick = e => { e.stopPropagation(); if (touch) sheet(N()); else location.href = l.href; };
      g.onkeydown = e => { if (e.key === 'Enter') location.href = l.href; };
    }
    o.append(g);
  });
  return lay;
});

/* ---- the bills ---- */
const BN = ['132', '131', '130', '129'], BW = {132: 'More seats, shared as they are now, and one-third of them for women. Parliament has passed it, and it now needs half the States to agree.', 131: 'The April attempt at the same thing. Defeated in the Lok Sabha, 298 to 230.', 130: 'Ministers held in custody for thirty days lose office. Before a Joint Committee.', 129: 'Elections to the Lok Sabha and every Assembly at the same time. Before a Joint Committee.'};
let bn = '132';
const P5 = picture('billp', (w, h, {k}) => {
  key(k, [['faint', 'untouched'], ['k', 'in an article it amends'], ['e2', 'words it removes']]);
  const at = {};
  B['B' + bn].steps.forEach(s => { (at[s.id] ??= []).push([s.pos || 0, (s.pos || 0) + (s.old || '').length]); });
  return cloth(W, w, h, T1, (q, i, a) => { const s = at[a.id]; return [!s ? faded(C.k) : s.some(([x, y]) => x < q.p + q.n && y > q.p) ? C.e2 : C.k]; });
});
G.tabs($('bt'), BN.map(b => `${b}${{131: 'st', 132: 'nd'}[b] || 'th'}`), i => {
  bn = BN[i];
  const b = B['B' + bn], f = new Set(b.fell);
  $('bls').textContent = `${BW[bn]} If it became law, ${f.size} of our ${law.tests.length} tests would fail. These would stop being true:`;
  $('bld').replaceChildren(...law.tests.map(t => { const e = el('i', f.has(t.n) ? 'x' : 'ok'); e.title = t.d; return e; }));
  $('blf').replaceChildren(...law.tests.filter(t => f.has(t.n)).map(t => el('li', '', t.d)));
  $('bll').href = `${up}explore/${bn}/`;
  P5.go(700);
});
tips($('billp'), () => P5.L);

addEventListener('theme', () => { C = ink(); at(now); T.draw(); pics.forEach(p => p.go(0)); });

const near = [['brk', 'bsay'], ['life', 'lsay'], ['exp', 'exsay'], ['fixf', 'fixs'], ['fines', 'nsay'], ['trf', 'trs', {keep: true}], ['ring', 'rsay']];
near.push(['pch', 'psay']);
near.forEach(([a, b, o]) => beside($(a), $(b), o));
if (touch) $('mac').addEventListener('click', e => { if (e.target.closest('.node')) setTimeout(() => sheet([$('msay').cloneNode(true), $('mlist').cloneNode(true)]), 30); });
if (location.hash.length > 1) document.getElementById(location.hash.slice(1))?.scrollIntoView();

/* a pointer rests on each figure until you have used it */
const ptrs = [...document.querySelectorAll('.ptr')], place = () => ptrs.forEach(p => { const n = p.nextElementSibling, i = p.firstElementChild; i.style.left = p.dataset.x * 100 + '%'; i.style.top = p.dataset.y * n.offsetHeight + 'px'; });
ptrs.forEach(p => ['pointerenter', 'pointerdown'].forEach(e => p.nextElementSibling.addEventListener(e, () => p.classList.add('gone'), {once: true})));
/* and appears only once there is something under it */
ptrs.forEach(p => { const n = p.nextElementSibling, ok = () => n.classList.contains('ready') || n.querySelector('svg *'); if (ok()) { p.classList.add('on'); return; } const m = new MutationObserver(() => { if (ok()) { m.disconnect(); p.classList.add('on'); place(); } }); m.observe(n, {subtree: true, childList: true, attributes: true, attributeFilter: ['class']}); });
place();
addEventListener('resize', place);
