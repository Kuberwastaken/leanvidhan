/* The library: rooms, shelves, books, and one proof at a time. Everything is in the address, so any of it can be linked to. */
import {el, get, svg, up, num} from './viz.js';
import {card, away} from './float.js';
const $ = i => document.getElementById(i), S = $('lbs');
const D = await get('library.json'), R = D.rooms, B = D.books, Q = D.proofs, at = Object.fromEntries(B.map((b, i) => [b.k, i]));
let T = null;
const texts = async () => T ??= await get('library-text.json');
const go = h => { if (location.hash === h) route(); else location.hash = h; };
const link = (t, u, c = '') => { const a = el('a', c, t); a.href = u; return a; };
const crumb = (...x) => { const c = $('lbc'), a = link('Library', '#'); a.onclick = e => { e.preventDefault(); history.pushState(null, '', location.pathname); route(); }; c.replaceChildren(...(x.length ? [a] : [])); x.forEach(([t, h]) => c.append(' / ', h ? link(t, h) : t)); };
const bk = k => `#book=${encodeURIComponent(k)}`, title = r => /^Part /.test(r.n) ? r.d : r.n;

/* ---------------------------------------------------------------- every room, always in view */
const NV = {};
[...new Set(R.map(r => r.g))].forEach(g => { $('lnav').append(el('h3', '', g)); R.filter(r => r.g === g).forEach(r => { const a = link('', `#room=${r.k}`); a.append(el('span', '', /^Part /.test(r.n) ? `${r.s}. ${r.d}` : r.n), el('i', '', r.b.length)); $('lnav').append(a); NV[r.k] = a; }); });
const here = k => Object.entries(NV).forEach(([n, a]) => { if (n === k) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
if (innerWidth < 1000) document.querySelector('.lnav').removeAttribute('open');

/* ---------------------------------------------------------------- colours */
const KEY = /(\/-[\s\S]*?-\/|--[^\n]*)|("(?:[^"\\]|\\.)*"?)|\b(theorem|def|abbrev|structure|inductive|instance|namespace|end|import|open|variable|where|by|fun|let|have|show|match|with|if|then|else|do|return|syntax|macro|elab|opaque|unsafe|private|deriving|bill|clause|cite|test|statute|at|says|in|replace|after|insert|strike|create|add|substitute|within)\b|\b(a\d{1,3}[A-Z]{0,2})\b/g;
function paint(box, s, hit) {
  const put = (t, c) => { if (hit && t.toLowerCase().includes(hit)) { let i = 0; for (let j; (j = t.toLowerCase().indexOf(hit, i)) >= 0; i = j + hit.length) { if (j > i) box.append(el('span', c, t.slice(i, j))); box.append(el('mark', c, t.slice(j, j + hit.length))); } box.append(el('span', c, t.slice(i))); } else box.append(c ? el('span', c, t) : t); };
  let i = 0;
  for (const m of s.matchAll(KEY)) { if (m.index > i) put(s.slice(i, m.index), ''); put(m[0], m[1] ? 'c' : m[2] ? 's' : m[3] ? 'k' : 'a'); i = m.index + m[0].length; }
  put(s.slice(i), '');
}
const DICE = () => { const s = svg('svg', {viewBox: '0 0 24 24', 'aria-hidden': true}); s.append(svg('rect', {x: 3.5, y: 3.5, width: 17, height: 17, rx: 3.5}), ...[[8, 8], [16, 8], [12, 12], [8, 16], [16, 16]].map(([cx, cy]) => svg('circle', {cx, cy, r: 1.3}))); return s; };

/* ---------------------------------------------------------------- one proof */
const STAR = Q.map((p, i) => i).filter(i => /^(Cases|Model)\//.test(Q[i].b));
function proof(i, full) {
  const p = Q[i], b = B[at[p.b]], box = el('section', 'prf8'), pre = el('pre', 'leaf'), code = el('code'), row = el('div', 'row8'), again = el('button', 'btn solid dice');
  paint(code, p.c);
  pre.append(code);
  again.append(DICE(), 'Another proof');
  again.onclick = () => { let j = i; while (j === i) j = Math.floor(Math.random() * Q.length); if (full) go(`#proof=${j}`); else box.replaceWith(proof(j)); };
  row.append(again, link('See it in its book', `${bk(p.b)}&line=${p.l}`, 'pill'));
  box.append(el('p', 'k', `Proved in Lean, from “${b.t}”`), el('h2', '', p.d), pre, row);
  return box;
}

/* ---------------------------------------------------------------- the front desk */
const wrap = (t, n) => { const L = ['']; t.split(' ').forEach(w => { if ((L[L.length - 1] + ' ' + w).trim().length > n && L[L.length - 1]) L.push(w); else L[L.length - 1] = (L[L.length - 1] + ' ' + w).trim(); }); if (L.length > 4) { L.length = 4; L[3] += '…'; } return L; };
function desk() {
  crumb();
  here();
  $('lbn').textContent = `Every line of Lean behind this site: ${num(B.length)} books in ${R.length} rooms. Each room is a subject, and each book is an article, an amendment or a set of proofs.`;
  const box = el('div', 'hexes'), W = S.clientWidth;
  [...new Set(R.map(r => r.g))].forEach(g => {
    const L = R.filter(r => r.g === g), per = Math.max(2, Math.min(L.length, Math.floor((W - 60) / (W < 620 ? 112 : 148)))), w = 100, h = 115.47, s = svg('svg', {class: 'hx'}), sec = el('section');
    let row = 0, col = 0, mx = 0;
    L.forEach(r => {
      const n = row % 2 ? per - 1 || 1 : per, x = col * w + (row % 2 ? w / 2 : 0) + w / 2, y = row * h * .75 + h / 2, a = svg('a', {href: `#room=${r.k}`, class: 'rm'}), p = k => `${x + 48 * Math.cos(Math.PI / 6 + k * Math.PI / 3) * 1.12},${y + 53 * Math.sin(Math.PI / 6 + k * Math.PI / 3)}`, part = /^Part /.test(r.n), N = wrap(title(r).replace(/^Amendments of the /, 'The '), 15), top = y - (N.length - 1) * 5.5 + (part ? 8 : 2);
      a.append(svg('title', {}, `${r.n}. ${r.d}. ${r.b.length} books`), svg('polygon', {points: [0, 1, 2, 3, 4, 5].map(p).join(' ')}));
      if (part) a.append(svg('text', {x, y: top - 15, 'text-anchor': 'middle', class: 'no8'}, r.s));
      N.forEach((t, j) => a.append(svg('text', {x, y: top + j * 11, 'text-anchor': 'middle', class: 'nm8'}, t)));
      s.append(a);
      mx = Math.max(mx, x + w / 2 + 4);
      if (++col >= n) { col = 0; row++; }
    });
    const H = (row + (col ? 1 : 0)) * h * .75 + h * .28;
    s.setAttribute('viewBox', `-4 0 ${mx + 4} ${H}`);
    s.style.width = `min(100%, ${mx * (W < 620 ? 1.12 : 1.48)}px)`;
    sec.append(el('h2', '', g), el('p', 'k', D.groups[g]), s);
    box.append(sec);
  });
  S.replaceChildren(proof(STAR[Math.floor(Math.random() * STAR.length)]), box);
}

/* ---------------------------------------------------------------- one room */
function room(i) {
  const r = R[i], W = el('div', 'shelves'), n = el('nav', 'pn'), door = (j, l) => { const a = link('', `#room=${R[j].k}`); a.append(el('span', 'k', l), title(R[j])); return a; };
  crumb([r.n]);
  here(r.k);
  r.b.forEach(j => {
    const b = B[j], a = link('', bk(b.k), `book c${b.c}`), t = b.d || b.t;
    a.style.height = 208 + (b.k.length * 37 + b.l * 13) % 40 + 'px';
    if (b.d) a.append(el('b', '', b.s));
    a.append(el('span', '', t));
    a.setAttribute('aria-label', `${b.t}. ${b.d || ''}`);
    a.onmousemove = e => card(e, [el('b', '', b.t), el('p', '', b.d || ''), el('span', 'k', `${num(b.l)} line${b.l > 1 ? 's' : ''} of Lean`)]);
    a.onmouseleave = a.onclick = away;
    W.append(a);
  });
  n.append(door((i + R.length - 1) % R.length, 'The room before'), door((i + 1) % R.length, 'The next room'));
  S.replaceChildren(el('h2', 'rmh', title(r)), el('p', 'lede', /^Part /.test(r.n) ? `${r.n} of the Constitution. ${r.b.length} articles.` : `${r.d}.`), W, n);
}

/* ---------------------------------------------------------------- one book, whole */
async function book(k, hit, line) {
  const b = B[at[k]];
  if (!b) return desk();
  const r = R[b.r];
  crumb([title(r), `#room=${r.k}`], [b.t]);
  here(r.k);
  const t = (await texts())[at[k]], pre = el('pre', 'leaf'), code = el('code'), head = el('header', 'bkh'), side = el('div', 'bks'), art = /^(a\d+[A-Z]*|preamble)$/.test(k) ? k === 'preamble' ? 'PREAMBLE' : k.slice(1) : null;
  if (line) { const L = t.split('\n'), a = L.slice(0, line - 1).join('\n') + '\n', m = el('span', 'spot'); let e = line - 1; while (e + 1 < L.length && L[e + 1].trim()) e++; paint(code, a); paint(m, L.slice(line - 1, e + 1).join('\n')); code.append(m); paint(code, '\n' + L.slice(e + 1).join('\n')); } else paint(code, t, hit?.toLowerCase());
  pre.append(code);
  head.append(el('h2', '', b.t), el('p', '', b.d || ''));
  if (art) side.append(link('Change this article', `${up}write/#amend-${art}`, 'solid'));
  if (b.u !== b.f) side.append(link('Read it in plain words', up + b.u));
  side.append(link('See the file', up + b.f));
  const P = Q.map((p, i) => [p, i]).filter(([p]) => p.b === k), box = [head, side];
  if (P.length > 1) { const d = el('details', 'inb'), u = el('ul'); d.append(el('summary', '', `What it proves (${P.length})`)); P.forEach(([p]) => { const li = el('li'); li.append(link(p.d, `${bk(k)}&line=${p.l}`)); u.append(li); }); d.append(u); d.open = !line && !hit; box.push(d); }
  const i = r.b.indexOf(at[k]), nb = el('nav', 'pn'), nx = (j, l) => { if (r.b[j] == null) return el('span'); const a = link('', bk(B[r.b[j]].k)); a.append(el('span', 'k', l), B[r.b[j]].t); return a; };
  nb.append(nx(i - 1, 'The book before'), nx(i + 1, 'The next book'));
  S.replaceChildren(...box, pre, nb);
  S.querySelector('mark, .spot')?.scrollIntoView({block: 'center'});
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
    const b = B[i], t = X[i], a = el('a'), w = el('code');
    a.href = `#book=${encodeURIComponent(b.k)}&find=${encodeURIComponent(q)}`;
    if (p >= 0) w.append(t.slice(Math.max(0, p - 60), p).replace(/\s+/g, ' '), el('mark', '', t.slice(p, p + q.length)), t.slice(p + q.length, p + q.length + 90).replace(/\s+/g, ' '));
    a.append(el('b', '', b.t), el('span', 'k', `${n ? `${num(n)} time${n > 1 ? 's' : ''}. ` : ''}${R[b.r].n}`), w);
    L.append(a);
  });
  S.replaceChildren(el('p', 'say', out.length ? `Found ${num(hits)} time${hits === 1 ? '' : 's'} in ${num(out.length)} book${out.length > 1 ? 's' : ''}.${out.length > 80 ? ' The first 80 are shown.' : ''}` : 'No book contains that.'), L);
}

/* ---------------------------------------------------------------- finding the way */
function route() {
  const h = new URLSearchParams(location.hash.slice(1)), k = h.get('room');
  away();
  document.querySelector('.lib').classList.toggle('in', !!location.hash.slice(1));
  if (h.get('book')) book(h.get('book'), h.get('find'), +h.get('line')); else if (h.get('proof')) { crumb(['A proof']); here(); S.replaceChildren(proof(Math.min(Q.length - 1, +h.get('proof') || 0), true)); } else if (k) { const i = R.findIndex(r => r.k === k); if (i < 0) desk(); else room(i); } else if (h.get('search')) { $('lbq').value = h.get('search'); here(); find(h.get('search')); } else desk();
  if (innerWidth < 1000) document.querySelector('.lnav').removeAttribute('open');
  if (scrollY > 260 && !h.get('find') && !h.get('line')) document.querySelector('.libc').scrollIntoView({block: 'start'});
}
$('lbf').onsubmit = e => { e.preventDefault(); const q = $('lbq').value.trim(); if (q.length > 1) go('#search=' + encodeURIComponent(q)); };
addEventListener('hashchange', route);
let rw = innerWidth;
addEventListener('resize', () => { if (Math.abs(innerWidth - rw) > 60) { rw = innerWidth; if (!location.hash.slice(1)) desk(); } });
route();
