/* The explainer, and the figures that let people put their own question. */
import {el, get, svg, fig, num, up, eraOf, ERAS} from './viz.js';
import {ms, T0, T1} from './weave.js';
import {long, who} from './strip.js';
import {tabs} from './graphs.js';
import * as E from './engine.js';
import {painter} from './editor.js';
import {pane} from './play.js';
const $ = i => document.getElementById(i), yr = t => new Date(t).getUTCFullYear();

/* ------------------------------------------------------------------ how it works */
export function primer(law) {
  const Q = ['life or personal liberty', 'life and personal liberty'];
  tabs($('p2t'), ['A correct quote', 'A wrong quote'], i => {
    $('p2c').textContent = `cite liberty : a21 at 20260501 says\n  "${Q[i]}"`;
    const ok = law.law['21'].includes(Q[i]), r = $('p2r');
    r.className = 'res8 ' + (ok ? 'ok' : 'no');
    r.replaceChildren(el('b', '', ok ? 'Accepted' : 'Refused'), ok ? ' The quote is correct, so Lean carries on.' : ' Lean says: ', ok ? '' : el('q', '', `these words are not in the article on that day. It reads: ${law.law['21'].trim()}`));
  });
  const day = Array(45).fill(false), B = day.map((_, i) => { const b = el('button', '', i + 1); b.onclick = () => { day[i] = !day[i]; draw(); }; $('p3d').append(b); return b; });
  const draw = () => { let run = 0, best = 0, end = -1; day.forEach((d, i) => { run = d ? run + 1 : 0; if (run > best) best = run; if (run === 30 && end < 0) end = i; }); B.forEach((b, i) => { b.className = day[i] ? (end >= 0 && i <= end && i > end - 30 ? 'in hit' : 'in') : ''; b.setAttribute('aria-pressed', day[i]); }); const r = $('p3r'), n = day.filter(Boolean).length; r.className = 'res8 ' + (end >= 0 ? 'no' : 'ok'); r.replaceChildren(el('b', '', end >= 0 ? 'Yes, removed.' : 'No, still a Minister.'), ` ${n} of 45 days in custody, and at most ${best} in a row.`); };
  tabs($('p3t'), ['One day out in thirty', 'Thirty in a row', 'Clear'], i => { day.forEach((_, d) => { day[d] = i === 0 ? d % 30 !== 29 : i === 1 ? d >= 8 && d < 38 : false; }); draw(); });
  $('p4n').replaceChildren(...Array.from({length: 45}, (_, i) => el('i', i % 2 ? 'ok' : 'x', i + 1)));
}

/* ------------------------------------------------------------------ count any word */
export function count(D, law) {
  const V = D.arts.map(a => { let t = a.a || ''; const v = [[T0, t]]; a.o.forEach(o => { const d = ms(o[2]); t = o[3] === 'omit' ? '' : o[3] === 'create' ? o[6] : t.slice(0, o[4]) + o[6] + t.slice(o[4] + o[5]); if (v[v.length - 1][0] === d) v[v.length - 1][1] = t; else v.push([d, t]); }); return {id: a.id, v}; });
  const series = w => { const re = new RegExp(`(?<![\\p{L}])${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/\s+/g, '\\s+')}(?![\\p{L}])`, 'giu'), dl = {}; V.forEach(a => { let p = 0; a.v.forEach(([d, t]) => { const n = (t.match(re) || []).length; if (n !== p) dl[d] = (dl[d] || 0) + n - p; p = n; }); }); let c = 0; const s = Object.keys(dl).map(Number).sort((a, b) => a - b).map(d => [d, c += dl[d]]); return s.length && s[0][0] === T0 ? s : [[T0, 0], ...s]; };
  const SET = ['women, children, citizens', 'Governor, President, Parliament', 'tax, duty, grants', 'Scheduled Castes, Scheduled Tribes, backward classes', 'shall, may', 'Rajpramukh, Ruler, Rulers', 'court, courts'], COL = ['e1', 'e2', 'e3', 'e4', 'e5'];
  let L = [], hov = null;
  const val = (s, t) => { let v = 0; for (const [d, c] of s) if (d <= t) v = c; return v; };
  const F = fig($('ng'), (s, w, h) => {
    if (!L.length) return;
    const sm = w < 700, m = {l: sm ? 30 : 44, r: sm ? 92 : 190, t: 14, b: 28}, top = Math.max(4, ...L.flatMap(l => l.s.map(p => p[1]))), X = t => m.l + (t - T0) / (T1 - T0) * (w - m.l - m.r), Y = v => h - m.b - v / top * (h - m.t - m.b), st = 10 ** Math.floor(Math.log10(top / 2)), step = [1, 2, 5, 10].map(k => k * st).find(k => top / k <= 5) || st * 10;
    for (let v = 0; v <= top; v += Math.max(1, step)) s.append(svg('line', {x1: m.l, x2: w - m.r, y1: Y(v), y2: Y(v), class: v ? 'hair' : 'axis'}), svg('text', {x: 0, y: Y(v) + 5, class: 'tick'}, v));
    for (let y = 1950; y <= 2020; y += sm ? 20 : 10) s.append(svg('text', {x: X(y === 1950 ? T0 : Date.UTC(y, 0, 1)), y: h - 6, class: 'tick', 'text-anchor': y === 1950 ? 'start' : 'middle'}, y));
    const used = [], t = hov ?? T1;
    [...L].sort((a, b) => b.s[b.s.length - 1][1] - a.s[a.s.length - 1][1]).forEach(l => {
      let d = `M${X(T0)},${Y(l.s[0][1])}`;
      l.s.slice(1).forEach(([a, c]) => { d += `H${X(a).toFixed(1)}V${Y(c).toFixed(1)}`; });
      s.append(svg('path', {d: d + `H${X(T1)}`, class: 'vl', style: `stroke:var(--${l.c})`}));
      const v = val(l.s, t);
      let y = Y(l.s[l.s.length - 1][1]) + 5;
      while (used.some(u => Math.abs(u - y) < 20)) y += 20;
      used.push(y);
      s.append(svg('circle', {cx: X(t), cy: Y(v), r: 4.5, style: `fill:var(--${l.c})`}), svg('text', {x: w - m.r + 10, y, style: `fill:var(--${l.c})`, class: 'nl'}, `${sm && l.w.length > 8 ? l.w.slice(0, 7) + '…' : l.w} ${num(v)}`));
    });
    if (hov) s.append(svg('line', {x1: X(hov), x2: X(hov), y1: m.t, y2: h - m.b, class: 'dash'}));
    s.onpointermove = e => { const x = e.clientX - s.getBoundingClientRect().left; hov = Math.min(T1, Math.max(T0, T0 + (x - m.l) / (w - m.l - m.r) * (T1 - T0))); say(); F.go(); };
    s.onpointerleave = () => { hov = null; say(); F.go(); };
  });
  const said = n => n === 0 ? 'not said' : n === 1 ? 'said once' : `said ${num(n)} times`;
  const say = () => { $('ngs').textContent = !L.length ? 'Type a word.' : hov ? `On ${long(hov)}: ${L.map(l => `${l.w} ${num(val(l.s, hov))}`).join(', ')}.` : L.map(l => `“${l.w}” was ${said(l.s[0][1])} in 1950 and is ${said(l.s[l.s.length - 1][1])} today`).join('. ') + '.'; };
  const run = q => { L = [...new Set(q.split(',').map(x => x.trim()).filter(Boolean))].slice(0, 5).map((w, i) => ({w, c: COL[i], s: series(w)})); say(); F.go(); };
  tabs($('ngt'), SET.map(s => s), i => { $('ngq').value = SET[i]; run(SET[i]); });
  let tm;
  $('ngq').oninput = () => { [...$('ngt').children].forEach(b => b.setAttribute('aria-pressed', false)); clearTimeout(tm); tm = setTimeout(() => run($('ngq').value), 220); };
  $('ngf').onsubmit = e => { e.preventDefault(); run($('ngq').value); };
}

/* ------------------------------------------------------------------ where it changes */
export function heat(D) {
  const P = [], M = {};
  D.arts.forEach(a => { if (a.id === 'PREAMBLE') return; if (!P.includes(a.p)) P.push(a.p); a.o.forEach(o => { const k = `${a.p}|${o[2].slice(0, 4)}`, m = M[k] ??= {n: 0, a: new Set(), l: new Set()}; m.n += (o[6] || '').length + (o[5] || 0); m.a.add(a.id); m.l.add(o[0]); }); });
  const NAME = {I: 'The Union', II: 'Citizenship', III: 'Fundamental rights', IV: 'Directive principles', IVA: 'Fundamental duties', V: 'The Union government', VI: 'The States', VII: 'Part B States', VIII: 'Union territories', IX: 'Panchayats', IXA: 'Municipalities', IXB: 'Co-operatives', X: 'Scheduled areas', XI: 'Union and States', XII: 'Finance', XIII: 'Trade', XIV: 'Services', XIVA: 'Tribunals', XV: 'Elections', XVI: 'Certain classes', XVII: 'Language', XVIII: 'Emergency', XIX: 'Miscellaneous', XX: 'Amendment', XXI: 'Special provisions', XXII: 'Commencement'};
  let cur = 'III|1977';
  const top = Math.max(...Object.values(M).map(m => m.n)), tot = p => Object.entries(M).filter(([k]) => k.startsWith(p + '|')).reduce((s, [, m]) => s + m.n, 0), tt = Math.max(...P.map(tot));
  const tell = () => { const [p, y] = cur.split('|'), m = M[cur], s = $('hts'); if (!m) { s.textContent = `${NAME[p] || 'Part ' + p}, ${y}: no change.`; return; } const A = [...m.l]; s.replaceChildren(el('b', '', `${NAME[p]}, ${y}`), `: about ${num(Math.max(1, Math.round(m.n / 5.8)))} words changed in article${m.a.size > 1 ? 's' : ''} ${[...m.a].slice(0, 12).join(', ')}${m.a.size > 12 ? ' and others' : ''}, by `); A.slice(0, 4).forEach((l, i) => { const x = typeof l === 'number' ? el('a', '', who(l, D.acts).replace(/,.*/, '')) : el('span', '', who(l, D.acts)); if (typeof l === 'number') x.href = `${up}explore/${l}/`; s.append(i ? ', ' : 'the ', x); }); s.append('.'); };
  const F = fig($('heat'), (s, w, h) => {
    const sm = w < 760, l = sm ? 46 : 190, r = sm ? 30 : 120, ch = (h - 26) / P.length, cw = (w - l - r) / 77;
    for (let y = 1950; y <= 2020; y += sm ? 20 : 10) s.append(svg('text', {x: l + (y - 1950) * cw, y: 14, class: 'tick'}, y));
    P.forEach((p, i) => {
      const y = 24 + i * ch;
      s.append(svg('text', {x: l - 12, y: y + ch / 2 + 5, 'text-anchor': 'end', class: cur.startsWith(p + '|') ? 'gh2' : 'tick'}, sm ? p : NAME[p] || p), svg('rect', {x: l, y: y + 1, width: w - l - r, height: ch - 2, class: 'hbg'}), svg('rect', {x: w - r + 8, y: y + ch * .28, width: Math.max(1, tot(p) / tt * (r - 10)), height: ch * .44, class: 'sol'}));
    });
    Object.entries(M).forEach(([k, m]) => { const [p, y] = k.split('|'), i = P.indexOf(p), e = [...m.l].map(x => eraOf(x)).sort()[0]; s.append(svg('rect', {x: l + (y - 1950) * cw, y: 25 + i * ch, width: Math.max(2, cw - .6), height: ch - 2, style: `fill:var(${ERAS[e][2]});opacity:${(.25 + .75 * Math.sqrt(m.n / top)).toFixed(2)}`, class: k === cur ? 'cell on' : 'cell'})); });
    s.onpointermove = s.onclick = e => { const b = s.getBoundingClientRect(), i = Math.floor((e.clientY - b.top - 24) / ch), y = 1950 + Math.floor((e.clientX - b.left - l) / cw); if (i < 0 || i >= P.length || y < 1950 || y > 2026) return; const k = `${P[i]}|${y}`; if (k !== cur) { cur = k; tell(); F.go(); } };
  });
  tell();
}

/* ------------------------------------------------------------------ look up an Act */
export async function report() {
  const [S, R] = await Promise.all([get('statutes.json'), get('report.json')]), A = S.acts.map((a, i) => ({...a, i, p: 1000 * a.e / a.w, r: R[i] || []})), f = {};
  S.fines.forEach(([i, sec, v, q]) => (f[i] ??= []).push([v, sec, q]));
  const SORT = [['Most problems', (a, b) => b.e - a.e], ['Most for their length', (a, b) => b.p - a.p, a => a.w > 800], ['Oldest', (a, b) => a.y - b.y], ['Longest', (a, b) => b.w - a.w], ['No problems', (a, b) => b.w - a.w, a => !a.e]], KN = {dead: 'mentions a repealed law', missing: 'mentions a section that does not exist', fossil: 'mentions something that no longer exists', oldname: 'uses an old name for a State'}, short = v => v >= 1e7 ? `₹${v / 1e7} crore` : v >= 1e5 ? `₹${v / 1e5} lakh` : `₹${num(v)}`;
  let k = 0, n = 14, cur = null;
  const show = a => {
    cur = a;
    const box = $('ar8'), by = {};
    a.r.forEach(([kind, sec, what]) => ((by[kind] ??= {})[what] ??= []).push(sec.toUpperCase()));
    const fs = (f[a.i] || []).sort((x, y) => x[0] - y[0]);
    box.replaceChildren(el('h3', '', a.t), el('p', 'k', `${num(a.w)} words in ${num(a.s)} sections. ${a.e ? `${a.e} problem${a.e > 1 ? 's' : ''}, or ${a.p.toFixed(2)} for every 1,000 words.` : 'Nothing found.'}`));
    Object.entries(by).forEach(([kind, W]) => { const u = el('ul'); Object.entries(W).sort((x, y) => y[1].length - x[1].length).forEach(([what, secs]) => { const li = el('li'); li.append(el('b', '', what), ` in section${secs.length > 1 ? 's' : ''} ${secs.slice(0, 24).join(', ')}${secs.length > 24 ? ` and ${secs.length - 24} more` : ''}`); u.append(li); }); box.append(el('h4', '', `It ${KN[kind]}`), u); });
    if (fs.length) box.append(el('h4', '', 'Its fines'), el('p', '', fs.length === 1 ? `One, of ${short(fs[0][0])}, in section ${fs[0][1].toUpperCase()}.` : `${fs.length}, from ${short(fs[0][0])} (section ${fs[0][1].toUpperCase()}) to ${short(fs[fs.length - 1][0])} (section ${fs[fs.length - 1][1].toUpperCase()}).`));
    [...$('al8').querySelectorAll('button[data-i]')].forEach(b => b.setAttribute('aria-pressed', +b.dataset.i === a.i));
    if (innerWidth < 760) $('al8').querySelector(`button[data-i="${a.i}"]`)?.after(box); else $('al8').after(box);
  };
  const list = () => {
    const q = $('aq8').value.trim().toLowerCase(), [, by, only] = SORT[k], L = A.filter(a => (!only || only(a)) && (!q || a.t.toLowerCase().includes(q))).sort(by), m = Math.max(1, ...A.map(a => a.e));
    $('al8').after($('ar8'));
    $('al8').replaceChildren(...L.slice(0, n).map(a => { const b = el('button'), x = el('i'); b.dataset.i = a.i; x.style.width = Math.sqrt(a.e / m) * 100 + '%'; const w = el('span', 'bw8'); w.append(x); b.append(el('span', 'an8', a.t.replace(/^The /, '')), w, el('em', '', k === 1 ? a.p.toFixed(1) : k === 2 ? a.y : k === 3 || k === 4 ? num(a.w) : a.e)); b.onclick = () => show(a); return b; }));
    if (!L.length) $('al8').append(el('p', 'k', 'No Act has that in its name.'));
    if (L.length > n) { const b = el('button', 'more8', `Show more of ${num(L.length)}`); b.onclick = () => { n += 30; list(); }; $('al8').append(b); }
    if (L.length) show(L.includes(cur) ? cur : L[0]);
  };
  tabs($('as'), SORT.map(s => s[0]), i => { k = i; n = 14; cur = null; list(); });
  $('aq8').oninput = () => { n = 14; cur = null; list(); };
}

/* ------------------------------------------------------------------ who cites whom */
export async function cites() {
  const D = await get('central.json'), A = D.acts, dead = new Set(), crim = new Set(), n = s => s.toLowerCase().replace(/[^a-z]+/g, ' ').replace(/\bthe /g, ' ').trim();
  for (const k in A) { const t = n(A[k][0].replace(/,?\s*\d{4}.*$/, '')); if (D.stale.some(s => s.act === t && s.year === A[k][1])) dead.add(k); if (/penal code|indian evidence|code of criminal procedure/.test(t) && !/amend|extension/.test(t) && A[k][1] < 1980) crim.add(k); }
  const seed = (a, b) => { let h = 7; for (const c of a + b) h = h * 31 + c.charCodeAt(0) | 0; return ((h >>> 0) % 1000) / 1000 - .5; }, ED = D.edges.filter(e => !crim.has(e[0])).map(([a, b, k]) => ({a, b, k, c: crim.has(b) ? 2 : dead.has(b) ? 1 : 0, x: A[a][1] + seed(a, b) * 1.6, y: A[b][1] + seed(b, a) * 1.6})).sort((p, q) => p.c - q.c), T = [['All of them', () => true], ['The old criminal codes', e => e.c === 2], ['Any repealed law', e => e.c > 0], ['Laws not repealed', e => e.c === 0]];
  let f = 0, cur = null;
  const tell = () => { const s = $('cits'); if (cur) { s.replaceChildren(el('b', '', A[cur.a][0]), ` mentions ${A[cur.b][0].replace(/^The /, 'the ')}${cur.k > 1 ? ` in ${cur.k} sections` : ' once'}${cur.c ? ', which has been repealed' : ''}.`); return; } const X = ED.filter(T[f][1]), by = {}; X.forEach(e => { by[e.b] = (by[e.b] || 0) + 1; }); s.textContent = `${num(X.length)} mentions. Mentioned by the most laws: ${Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([i, c]) => `${A[i][0].replace(/^The /, 'the ')} (${c})`).join(', ')}.`; };
  const F = fig($('cit'), (s, W, H) => {
    const m = {l: 46, r: 6, t: 10, b: 28}, X = y => m.l + (y - 1835) / 190 * (W - m.l - m.r), Y = y => H - m.b - (y - 1835) / 190 * (H - m.t - m.b);
    for (let y = 1850; y <= 2000; y += 50) s.append(svg('line', {x1: X(y), x2: X(y), y1: m.t, y2: H - m.b, class: 'hair'}), svg('line', {x1: m.l, x2: W, y1: Y(y), y2: Y(y), class: 'hair'}), svg('text', {x: X(y), y: H - 6, class: 'tick', 'text-anchor': 'middle'}, y), svg('text', {x: 0, y: Y(y) + 5, class: 'tick'}, y));
    const L = ED.filter(T[f][1]);
    L.forEach(e => s.append(svg('circle', {cx: X(e.x), cy: Y(e.y), r: (e === cur ? 4 : 0) + Math.min(7, 1.7 + Math.sqrt(e.k) * .9), class: 'sp ' + ['e', 'dk', 'hot'][e.c] + (e === cur ? ' on' : '')})));
    s.onpointermove = s.onclick = ev => { const b = s.getBoundingClientRect(), x = ev.clientX - b.left, y = ev.clientY - b.top; let g = null, d = 300; L.forEach(e => { const q = (X(e.x) - x) ** 2 + (Y(e.y) - y) ** 2; if (q < d) { d = q; g = e; } }); if (g !== cur) { cur = g; tell(); F.go(); } };
    s.onpointerleave = () => { cur = null; tell(); F.go(); };
  });
  tabs($('cf'), T.map(t => t[0]), i => { f = i; cur = null; tell(); F.go(); });
}

/* ------------------------------------------------------------------ the tries */
export async function tries(law) {
  const B = (await get('attempts.json')).bills, K = {law: 'ok', passed: 'ok', negatived: 'hot', pending: 'pend'}, W = {law: 'became law', passed: 'passed', negatived: 'defeated', pending: 'recorded as pending', lapsed: 'lapsed', withdrawn: 'withdrawn'};
  let g = false, art = null, cur = null;
  const top = () => { const m = {}; B.filter(b => b.g === g).forEach(b => [...b.a, ...b.n].forEach(a => { m[a] = (m[a] || 0) + 1; })); return Object.entries(m).sort((a, b) => b[1] - a[1]).slice(0, 16); };
  const tell = () => { const X = B.filter(b => b.g === g && (!art || b.a.includes(art) || b.n.includes(art))), ok = X.filter(b => K[b.f] === 'ok').length, s = $('trs'); if (cur) { s.textContent = `${cur.y}: ${cur.t.replace(/\s+/g, ' ').replace(/^THE CONSTITUTION/, 'The Constitution').slice(0, 170)}. ${(W[cur.f] || 'No outcome recorded').replace(/^./, c => c.toUpperCase())}.`; return; } s.textContent = art ? `${X.length} bills name article ${art}${law.titles[art] ? `, ${law.titles[art].toLowerCase()}` : ', which does not exist'}. ${ok || 'None'} became law.` : `${num(X.length)} bills. ${ok ? `${ok} passed or became law` : 'None became law'}.`; };
  const F = fig($('trf'), (s, w, h) => {
    const X = y => 8 + (y - 1952) / 75 * (w - 16), by = {};
    B.filter(b => b.g === g).sort((a, b) => (K[b.f] ? 1 : 0) - (K[a.f] ? 1 : 0)).forEach(b => (by[b.y] ??= []).push(b));
    const m = Math.max(...Object.values(by).map(v => v.length)), cw = Math.max(3, (w - 16) / 75 - 1.5), hh = Math.min(16, (h - 34) / m);
    for (let y = 1960; y <= 2020; y += w < 700 ? 20 : 10) s.append(svg('text', {x: X(y), y: h - 4, class: 'tick', 'text-anchor': 'middle'}, y));
    s.append(svg('line', {x1: 0, x2: w, y1: h - 22, y2: h - 22, class: 'axis'}));
    for (const y in by) by[y].forEach((b, i) => { const off = art && !b.a.includes(art) && !b.n.includes(art), c = svg('rect', {x: X(+y) - cw / 2, y: h - 24 - (i + 1) * hh, width: cw, height: Math.max(1, hh - 1), class: (art && !off ? 'lit7 ' : '') + (K[b.f] || 'dim') + (off ? ' off7' : '')}); c.onpointerenter = c.onclick = () => { cur = b; tell(); }; s.append(c); });
    s.onpointerleave = () => { cur = null; tell(); };
  });
  const chips = () => $('tra').replaceChildren(...top().map(([a, n]) => { const b = el('button'); b.append(el('b', '', a), ` ${n}`); b.title = law.titles[a] || 'A new article'; b.setAttribute('aria-pressed', a === art); b.onclick = () => { art = art === a ? null : a; cur = null; chips(); tell(); F.go(); }; return b; }));
  tabs($('tt'), ['Private members', 'The Government'], i => { g = i === 1; art = null; cur = null; chips(); tell(); F.go(); });
}

/* ------------------------------------------------------------------ ask, and change */
export async function asking(law) {
  const {ask} = await import('./asking.js'), Q = await import('./ask.js'), P = await Q.load();
  const askd = s => { $('haq').value = s; const r = Q.order(ask(P, s)); $('hsay').textContent = s === 'internal disturbance' ? 'In 1975 these two words were enough to declare an Emergency. They left article 352 in 1979, and came back for Punjab in 1988.' : Q.sum(r, s); Q.ribbons($('hrib'), r.slice(0, 9)); $('hmore').href = `${up}docs/ask/#q=` + encodeURIComponent(s); };
  const ASK = ['internal disturbance', 'Rajpramukh', 'socialist', 'Anglo-Indian', 'secret ballot', 'women'];
  tabs($('htry'), ASK, i => askd(ASK[i]));
  let tm;
  $('haq').oninput = () => { [...$('htry').children].forEach(b => b.setAttribute('aria-pressed', false)); clearTimeout(tm); tm = setTimeout(() => askd($('haq').value), 200); };
  $('haf').onsubmit = e => { e.preventDefault(); askd($('haq').value); };
}

/* on a phone, an answer opens under the button that asked for it */
function under(b, box) {
  const home = box.home ||= box.parentNode;
  if (innerWidth > 760) { if (box.parentNode !== home) home.append(box); return; }
  const was = b.getBoundingClientRect().top;
  b.after(box);
  if (b === document.activeElement || b.matches(':hover')) scrollBy({top: b.getBoundingClientRect().top - was, behavior: 'instant'});
}

/* ------------------------------------------------------------------ write a law, and test it */
export async function tryit(law) {
  const one = c => `bill MyBill "My bill" at 20270101 where\n  ${c}`, real = async b => (await fetch(`${up}src/${b}.lean`).then(r => r.text())).replace(/^[\s\S]*?(?=^bill \w+ ")/m, '').replace(/\n#lint[\s\S]*$/, ''), ta = $('code'), draw = painter(ta, $('hl'), 300);
  const TRY = [
    ['Let people vote at sixteen', '326', one('clause "2" in a326 replace "eighteen years" with "sixteen years"'), 'This failure is expected. Lowering the voting age is the whole point of the change, and nothing else is affected.'],
    ['Let Parliament sit for six years', '83', one('clause "2" in a83 replace "five years from the date appointed" with "six years from the date appointed"'), 'Parliament really did this. From 1977 to 1979 the Lok Sabha had a six-year term, until a later amendment changed it back.'],
    ['Abolish the Election Commission', '324', one('clause "2" strike a324'), 'Deleting one article is enough to leave nobody in charge of elections. Three other articles would also still mention a Commission that no longer exists.'],
    ['Add a right to health', '21B', one('clause "2" create a21B "Right to health" "The State shall provide health care to every person.\\n"'), 'Nothing fails. This change only adds something, and doesn\'t disturb anything already there.'],
    ['Let an Emergency suspend the right to life', '359', one('clause "2" in a359 within "(1) Where a Proclamation" replace "(except articles 20 and 21) as may be" with "as may be"'), 'Five words in brackets, added in 1979, are what protect the right to life during an Emergency. Take them out of this clause and the protection goes.'],
    ['The real one: the 132nd Amendment', null, 'B132', 'Parliament passed this in December 2026, and it now needs half the States to agree. It adds seats to the Lok Sabha, so some of these are the point. But it also ends the rule that seats wait for a new census.'],
  ];
  let why = '';
  const cut = (w, first, last) => w.length < 300 ? w : (first ? '' : w.slice(0, 110).replace(/\S*$/, '')) + '… ' + (last ? '' : w.slice(-130).replace(/^\S*\s/, ''));
  const say = (c, t, m) => { $('wv').className = 'vd8 ' + c; $('wv').textContent = t; $('wm').textContent = m; };
  const tests = t => { $('wth').textContent = `The ${t.length} tests`; $('wtests').replaceChildren(...[...t.filter(x => !x.ok), ...t.filter(x => x.ok)].map(x => { const p = el('p', x.ok ? 'ok' : 'no'); p.append(el('b', '', x.ok ? 'Still there' : 'No longer there'), x.d); return p; })); };
  const run = empty => {
    const s = ta.value;
    $('wopen').href = `${up}write/#b=` + btoa(String.fromCharCode(...new TextEncoder().encode(s))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
    $('wd').textContent = $('wt').textContent = '';
    if (empty) { draw([]); say('', 'Nothing changed yet', 'Change some words above.'); tests(E.test(law.tests, {after: {}, steps: [], titles: {}}, law.law)); return null; }
    let bill;
    try { bill = E.parse(s); } catch (e) { draw(e.at != null ? [e.at] : []); say('no', 'Lean can\'t read that yet', `Line ${s.slice(0, e.at ?? 0).split('\n').length}: ${e.message}`); return null; }
    const r = E.enact(bill, law.law), off = r.steps.filter(x => !x.ok);
    draw(off.map(x => x.at));
    if (off.length) { say('no', 'That doesn\'t fit the Constitution', `Clause ${off[0].sec}: ${off[0].error}`); return null; }
    const t = E.test(law.tests, r, law.law), bad = t.filter(x => !x.ok).length, ids = Object.keys(r.after), a = ids.includes(P.at) ? P.at : ids[0], was = law.law[a], d = $('wd');
    say(bad ? 'no' : 'ok', bad ? `${bad} of ${t.length} tests fail` : `All ${t.length} tests pass`, why || (bad ? 'The Constitution would no longer say these things in the words we look for.' : 'None of the basic facts we test is affected.'));
    $('wt').textContent = ids.length > 1 ? `What changes: ${ids.length} articles. This is article ${a}` : a === 'PREAMBLE' ? 'What changes in the Preamble' : `What changes in article ${a}`;
    if (r.after[a] == null) d.append(el('del', '', was.slice(0, 300).replace(/\S*$/, '…'))); else if (!was) d.append(el('ins', '', r.after[a])); else { const X = E.diff(was, r.after[a]); X.slice(0, 13).forEach(([w, x], i) => d.append(x === 'same' ? cut(w, i === 0, i === X.length - 1) : el(x === 'old' ? 'del' : 'ins', '', w))); }
    tests(t);
    return r;
  };
  const off = () => { why = ''; $('wtry').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', false)); };
  const P = pane(law, {tx: $('ptx'), art: $('part'), list: $('plist8'), name: $('pname'), ta, changed: empty => { off(); run(empty); }});
  let tm = 0;
  ta.oninput = () => { draw([]); clearTimeout(tm); tm = setTimeout(() => { off(); const r = run(); if (r) P.sync(r); }, 160); };
  $('pclr').onclick = () => { off(); ta.value = 'bill MyBill "My bill" at 20270101 where'; P.sync({after: {}, titles: {}}); run(true); };
  tabs($('wtry'), TRY.map(t => t[0]), async k => { const [, id, c, m] = TRY[k]; ta.value = c === 'B132' ? await real('B132') : c; why = m; P.go(id || '81'); const r = run(); if (r) P.sync(r); run(); });
}

/* ------------------------------------------------------------------ a text is a number */
export function numbers(law) {
  const enc = new TextEncoder(), big = s => enc.encode(s).reduceRight((n, b) => n * 256n + BigInt(b), 0n), sup = n => String(n).replace(/\d/g, d => '⁰¹²³⁴⁵⁶⁷⁸⁹'[d]), fmt = n => String(n).replace(/\B(?=(\d{3})+$)/g, ' ');
  let k = 13;
  const draw = () => {
    const s = $('n8').value.replace(/[^ -~]/g, ''), n = big(s);
    k = Math.max(0, Math.min(s.length, k));
    $('n8t').replaceChildren(...[...s].map((c, i) => { const b = el('button', i < k ? 'l' : 'r'); b.append(el('b', '', c === ' ' ? '·' : c), el('i', '', c.charCodeAt(0))); if (i === k) b.classList.add('cut'); b.title = 'Cut here'; b.setAttribute('aria-label', `Cut before ${c === ' ' ? 'the space' : c}`); b.onclick = () => { k = i; draw(); }; return b; }));
    const p = 256n ** BigInt(k), l = n % p, r = n / p, back = v => { let o = ''; while (v > 0n) { o += String.fromCharCode(Number(v % 256n)); v /= 256n; } return o; };
    $('n8n').textContent = fmt(n);
    $('n8a').textContent = `N mod 256${sup(k)}`; $('n8l').textContent = fmt(l); $('n8lw').textContent = back(l) || ' ';
    $('n8b').textContent = `N ÷ 256${sup(k)}`; $('n8r').textContent = fmt(r); $('n8rw').textContent = back(r) || ' ';
  };
  $('n8').oninput = draw;
  draw();
  const a = String(big(law.law['21'])), all = Object.values(law.law).reduce((t, x) => t + (x ? enc.encode(x).length : 0), 0) * Math.log10(256);
  $('n8w').textContent = a;
  $('n8k').textContent = `${a.length} digits. The whole Constitution takes about ${(all / 1e6).toFixed(1)} million.`;
}

/* ------------------------------------------------------------------ amendments that should have failed */
export async function past() {
  const D = await get('hindsight.json'), long2 = d => long(ms(d)), nth = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th'), by = n => typeof n === 'number' ? `the ${nth(n)} Amendment` : n.replace(/^The/, 'the');
  let cur = null, hov = null;
  const F = fig($('pch'), (s, w, h) => {
    const sm = w < 760, l = sm ? 0 : Math.min(560, w * .4), X = d => l + (ms(d) - T0) / (T1 - T0) * (w - l), rh = (h - 26) / D.tests.length;
    for (let y = 1950; y <= 2020; y += sm ? 20 : 10) s.append(svg('text', {x: X(y === 1950 ? '1950-01-26' : `${y}-01-01`), y: h - 5, class: 'tick', 'text-anchor': y === 1950 ? 'start' : 'middle'}, y));
    D.tests.forEach((t, i) => {
      const y = i * rh, bh = sm ? 10 : rh * .56, by0 = sm ? y + rh - 15 : y + (rh - bh) / 2;
      s.append(svg('text', {x: 0, y: sm ? y + rh - 21 : y + rh / 2 + 5, class: 'ptx'}, sm ? t.s || t.t : t.t), svg('rect', {x: l, y: by0, width: w - l, height: bh, class: 'ok'}));
      t.off.forEach(o => { const on = cur && o[2] === cur.n, r = svg('rect', {x: X(o[0]), y: by0 - (on ? 3 : 0), width: Math.max(4, X(o[1]) - X(o[0])), height: bh + (on ? 6 : 0), class: 'hot' + (on ? ' pon' : '')}), g = svg('rect', {x: X(o[0]) - 6, y, width: Math.max(16, X(o[1]) - X(o[0]) + 12), height: rh, class: 'grab'}); g.onpointerenter = g.onclick = () => { hov = [t, o]; tell(); }; g.onpointerleave = e => { if (e.pointerType === 'mouse') { hov = null; tell(); } }; s.append(r, g); });
    });
  });
  const tell = () => { const s = $('psay'); if (!hov) { s.textContent = ''; return; } const [t, o] = hov; s.replaceChildren(el('b', '', t.t), `: not true from ${long2(o[0])} to ${long2(o[1])}. ${o[2] ? `Taken away by ${by(o[2])}` : 'The Constitution did not protect this at first'}, ${o[2] ? 'restored' : 'and it was added'} by ${by(o[3])}.`); };
  const P = D.laws, B = P.map((a, i) => { const b = el('button', '', a.t); b.onclick = () => { show(i); under(b, $('pv').closest('.tryb')); }; $(a.g === 'life' ? 'ptry' : 'ptry2').append(b); return b; });
  const span = a => { const m = Math.round(((a.to ? ms(a.to) : T1) - ms(a.f)) / 2629800000); return m < 12 ? `${m} months` : `about ${Math.round(m / 12)} years`; };
  const show = i => {
    const a = P[i], T = a.n ? D.tests.filter(t => t.off.some(o => o[2] === a.n)) : [];
    cur = a.n ? a : null;
    B.forEach((b, j) => b.setAttribute('aria-pressed', i === j));
    $('pv').textContent = a.t;
    $('pd').textContent = `${a.n ? `${nth(a.n)} Amendment. ` : ''}${a.to ? `Lasted ${span(a)}, from ${long2(a.f)} to ${long2(a.to)}` : `Since ${long2(a.f)}, and still not fixed`}`;
    $('pw').textContent = a.what;
    $('pq').hidden = !a.law; $('pq').textContent = a.law ? `“… ${a.law} …”` : '';
    $('pk').textContent = a.q;
    $('pc').textContent = a.caught;
    $('pt').replaceChildren(...T.map(t => { const o = t.off.find(o => o[2] === a.n), p = el('p', 'no'); p.append(t.t, el('b', '', `Not true from ${long2(o[0])} to ${long2(o[1])}`)); return p; }));
    $('pn').textContent = a.next;
    $('pl').textContent = a.n ? 'Read the whole amendment' : a.src[0];
    $('pl').href = a.n ? `${up}explore/${a.n}/` : a.src[1];
    $('pf').href = `${up}docs/lean/${a.n ? 'Model/Hindsight' : 'Cases/CaughtEarly'}/`;
    F.go();
  };
  show(0);
  under(B[0], $('pv').closest('.tryb'));
}
