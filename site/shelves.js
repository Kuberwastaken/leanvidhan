/* The library: rooms, walls, shelves, books, pages. Everything is in the address, so any page can be linked to. */
import {el, get, svg, up, num} from './viz.js';
import {card, away} from './float.js';
const $ = i => document.getElementById(i), S = $('lbs'), LINES = 40;
const D = await get('library.json'), R = D.rooms, B = D.books, at = Object.fromEntries(B.map((b, i) => [b.k, i]));
let T = null;
const texts = async () => T ??= await get('library-text.json');

/* where a book stands */
const ROWS = r => r.b.length <= 16 ? 2 : r.b.length <= 60 ? 3 : 5, CAP = r => Math.max(1, Math.ceil(r.b.length / (4 * ROWS(r))));
const place = b => { const r = R[b.r], i = r.b.indexOf(at[b.k]), c = CAP(r), n = ROWS(r), s = Math.floor(i / c); return {wall: Math.floor(s / n) + 1, shelf: s % n + 1, vol: i % c + 1}; };
const address = b => { const p = place(b); return `${R[b.r].n}, wall ${p.wall}, shelf ${p.shelf}, volume ${p.vol}`; };
const go = h => { if (location.hash === h) route(); else location.hash = h; };
const crumb = (...x) => { const c = $('lbc'), a = el('a', '', 'All rooms'); a.href = '#'; a.onclick = e => { e.preventDefault(); history.pushState(null, '', location.pathname); route(); }; c.replaceChildren(a); x.forEach(([t, h]) => { c.append(' / '); if (h) { const l = el('a', '', t); l.href = h; c.append(l); } else c.append(t); }); };

/* ---------------------------------------------------------------- the plan of the rooms */
function plan() {
  $('lbc').textContent = `${R.length} rooms, ${num(B.length)} books, ${num(B.reduce((s, b) => s + b.l, 0))} lines. Choose a room.`;
  const box = el('div', 'hexes'), G = [...new Set(R.map(r => r.g))];
  G.forEach(g => {
    const L = R.map((r, i) => [r, i]).filter(([r]) => r.g === g), W = innerWidth, per = Math.min(L.length, W < 620 ? 4 : W < 1000 ? 7 : 11), w = 100, h = 115.47, s = svg('svg', {class: 'hx'}), sec = el('section');
    let row = 0, col = 0, mx = 0;
    L.forEach(([r, i]) => {
      const n = row % 2 ? per - 1 || 1 : per, x = col * w + (row % 2 ? w / 2 : 0) + w / 2, y = row * h * .75 + h / 2, a = svg('a', {href: `#room=${r.k}`, class: `rm c${r.c}`}), p = k => `${x + 47 * Math.cos(Math.PI / 6 + k * Math.PI / 3)},${y + 54.3 * Math.sin(Math.PI / 6 + k * Math.PI / 3) * .94}`;
      a.append(svg('title', {}, `${r.n}: ${r.d}`), svg('polygon', {points: [0, 1, 2, 3, 4, 5].map(p).join(' ')}));
      /* the books, as a floor of small marks */
      const m = Math.min(21, Math.ceil(r.b.length / 2.7)), c = Math.max(1, Math.ceil(Math.sqrt(m * 2.4))), q = Math.min(6.5, 50 / c);
      for (let j = 0; j < m; j++) a.append(svg('rect', {x: x - c * q / 2 + (j % c) * q, y: y + 10 + Math.floor(j / c) * (q + 2.2), width: q - 1.4, height: q + .8, class: 'bkk'}));
      a.append(svg('text', {x, y: y - 4, 'text-anchor': 'middle'}, r.s));
      s.append(a);
      mx = Math.max(mx, x + w / 2);
      if (++col >= n) { col = 0; row++; }
      void i;
    });
    const H = (row + (col ? 1 : 0)) * h * .75 + h * .28;
    s.setAttribute('viewBox', `0 0 ${mx} ${H}`);
    s.style.width = `min(100%, ${mx * 1.12}px)`;
    sec.append(el('h2', '', g), el('p', 'k', D.groups[g]), s);
    box.append(sec);
  });
  S.replaceChildren(box);
}

/* ---------------------------------------------------------------- one room */
function room(i) {
  const r = R[i], c = CAP(r), W = el('div', 'walls'), big = Math.max(...r.b.map(b => B[b].l));
  crumb([r.n]);
  for (let w = 0; w < 4; w++) {
    const f = el('div', 'wall');
    f.append(el('h3', '', `Wall ${w + 1}`));
    for (let s = 0; s < ROWS(r); s++) {
      const sh = el('div', 'shelf');
      r.b.slice((w * ROWS(r) + s) * c, (w * ROWS(r) + s + 1) * c).forEach(j => { const b = B[j], a = el('a', `book c${b.c}`); a.href = `#book=${encodeURIComponent(b.k)}`; a.style.flexGrow = 1 + 3 * Math.sqrt(b.l / big); a.style.height = 70 + (b.k.length * 37 + b.l * 13) % 27 + '%'; a.append(el('span', '', b.s)); a.setAttribute('aria-label', `${b.t}, ${b.l} lines`); a.onmousemove = e => card(e, [el('b', '', b.t), el('p', '', b.d || ''), el('span', 'k', `${b.l} lines of code`)]); a.onmouseleave = away; a.onclick = away; sh.append(a); });
      f.append(sh);
    }
    W.append(f);
  }
  const t = el('p', 'lbt'), n = el('nav', 'pn'), door = (j, l) => { const a = el('a'); a.href = `#room=${R[j].k}`; a.append(el('span', 'k', l), R[j].n); return a; };
  t.id = 'lbt';
  t.append(el('span', 'hintt', matchMedia('(hover:none)').matches ? 'Tap a book to open it' : 'Point at a book to see what it is, and click to open it'));
  n.append(door((i + R.length - 1) % R.length, 'Through the left door'), door((i + 1) % R.length, 'Through the right door'));
  S.replaceChildren(el('h2', 'rmh', r.n), el('p', 'lede', r.d), t, W, n);
}

/* ---------------------------------------------------------------- one book */
const KEY = /(\/-[\s\S]*?-\/|--[^\n]*)|("(?:[^"\\]|\\.)*"?)|\b(theorem|def|abbrev|structure|inductive|instance|namespace|end|import|open|variable|where|by|fun|let|have|show|match|with|if|then|else|do|return|syntax|macro|elab|opaque|unsafe|private|deriving|bill|clause|cite|test|statute|at|says|in|replace|after|insert|strike|create|add|substitute|within)\b|\b(a\d{1,3}[A-Z]{0,2})\b/g;
function paint(box, s, hit) {
  const put = (t, c) => { if (hit && t.toLowerCase().includes(hit)) { let i = 0; for (let j; (j = t.toLowerCase().indexOf(hit, i)) >= 0; i = j + hit.length) { if (j > i) box.append(el('span', c, t.slice(i, j))); box.append(el('mark', c, t.slice(j, j + hit.length))); } box.append(el('span', c, t.slice(i))); } else box.append(c ? el('span', c, t) : t); };
  let i = 0;
  for (const m of s.matchAll(KEY)) { if (m.index > i) put(s.slice(i, m.index), ''); put(m[0], m[1] ? 'c' : m[2] ? 's' : m[3] ? 'k' : 'a'); i = m.index + m[0].length; }
  put(s.slice(i), '');
}
async function book(k, page, hit) {
  const b = B[at[k]];
  if (!b) return plan();
  crumb([R[b.r].n, `#room=${R[b.r].k}`], [b.t]);
  const t = (await texts())[at[k]], L = t.split('\n'), n = Math.max(1, Math.ceil(L.length / LINES));
  page = Math.min(n, Math.max(1, page));
  const pre = el('pre', 'leaf src plainsrc'), code = el('code'), h = p => `#book=${encodeURIComponent(k)}&page=${p}${hit ? `&find=${encodeURIComponent(hit)}` : ''}`;
  paint(code, L.slice((page - 1) * LINES, page * LINES).join('\n'), hit?.toLowerCase());
  pre.append(code);
  const head = el('header', 'bkh'), side = el('div', 'bks'), turn = el('nav', 'turn'), link = (t, u) => { const a = el('a', '', t); a.href = u; return a; };
  head.append(el('h2', '', b.t), el('p', '', b.d || ''));
  side.append(el('p', 'k', address(b)), link('Read it in plain words', up + b.u), link('Open the whole file', up + b.f));
  turn.append(page > 1 ? link('Previous page', h(page - 1)) : el('span', 'k', 'First page'), el('b', '', `Page ${page} of ${n}`), page < n ? link('Next page', h(page + 1)) : el('span', 'k', 'Last page'));
  const r = R[b.r].b, i = r.indexOf(at[k]), nb = el('nav', 'pn'), nx = (j, l) => { if (r[j] == null) return el('span'); const a = el('a'); a.href = `#book=${encodeURIComponent(B[r[j]].k)}`; a.append(el('span', 'k', l), B[r[j]].t); return a; };
  nb.append(nx(i - 1, 'The book to its left'), nx(i + 1, 'The book to its right'));
  if (b.u === b.f) side.children[1].remove();
  S.replaceChildren(head, side, turn, pre, nb);
  S.querySelector('mark')?.scrollIntoView({block: 'center'});
  document.onkeydown = e => { if (/INPUT|TEXTAREA/.test(e.target.tagName) || e.target.closest?.('dialog')) return; if (e.key === 'ArrowRight' && page < n) go(h(page + 1)); if (e.key === 'ArrowLeft' && page > 1) go(h(page - 1)); };
}

/* ---------------------------------------------------------------- search */
async function find(q) {
  crumb([`Search for “${q}”`]);
  S.replaceChildren(el('p', 'k', 'Looking through every book'));
  const X = await texts(), s = q.toLowerCase(), out = [];
  let hits = 0;
  X.forEach((t, i) => { const low = t.toLowerCase(), name = `${B[i].t} ${B[i].d || ''}`.toLowerCase().includes(s); let j = low.indexOf(s), n = 0; const first = j; while (j >= 0) { n++; j = low.indexOf(s, j + s.length); } if (n || name) { hits += n; out.push([i, n, first, name]); } });
  out.sort((a, b) => (b[3] - a[3]) || (b[1] - a[1]));
  const L = el('div', 'found');
  out.slice(0, 80).forEach(([i, n, p]) => {
    const b = B[i], t = X[i], a = el('a'), ln = p < 0 ? 1 : t.slice(0, p).split('\n').length, w = el('code');
    a.href = `#book=${encodeURIComponent(b.k)}&page=${Math.ceil(ln / LINES)}&find=${encodeURIComponent(q)}`;
    if (p >= 0) w.append(t.slice(Math.max(0, p - 60), p).replace(/\s+/g, ' '), el('mark', '', t.slice(p, p + q.length)), t.slice(p + q.length, p + q.length + 90).replace(/\s+/g, ' '));
    a.append(el('b', '', b.t), el('span', 'k', `${n ? `${num(n)} time${n > 1 ? 's' : ''}. ` : ''}${address(b)}`), w);
    L.append(a);
  });
  S.replaceChildren(el('p', 'say', out.length ? `Found ${num(hits)} time${hits === 1 ? '' : 's'} in ${num(out.length)} book${out.length > 1 ? 's' : ''}.${out.length > 80 ? ' The first 80 are shown.' : ''}` : 'No book contains that.'), L);
}

/* ---------------------------------------------------------------- finding the way */
function route() {
  const h = new URLSearchParams(location.hash.slice(1));
  document.onkeydown = null;
  document.querySelector('.lib').classList.toggle('in', !!location.hash.slice(1));
  if (h.get('book')) { book(h.get('book'), +h.get('page') || 1, h.get('find')); } else if (h.get('room')) { const i = R.findIndex(r => r.k === h.get('room')); if (i < 0) plan(); else room(i); } else if (h.get('search')) { $('lbq').value = h.get('search'); find(h.get('search')); } else plan();
  if (scrollY > 260 && !h.get('find')) document.querySelector('.libc').scrollIntoView({block: 'start'});
}
$('lbf').onsubmit = e => { e.preventDefault(); const q = $('lbq').value.trim(); if (q.length > 1) go('#search=' + encodeURIComponent(q)); };
$('lbr').onclick = () => { const tot = B.reduce((s, b) => s + b.l, 0); let n = Math.random() * tot; const b = B.find(b => (n -= b.l) < 0) || B[0]; go(`#book=${encodeURIComponent(b.k)}&page=${1 + Math.floor(Math.random() * Math.ceil(b.l / LINES))}`); };
addEventListener('hashchange', route);
let rw = innerWidth;
addEventListener('resize', () => { if (Math.abs(innerWidth - rw) > 60) { rw = innerWidth; if (!location.hash.slice(1)) plan(); } });
route();
