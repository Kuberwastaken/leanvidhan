/* Time limits the Constitution set itself, repealing a law, and what members of Parliament keep proposing. */
import {el, get, svg, fig, num, up} from './viz.js';
import {tabs, auto} from './graphs.js';
import {card, away, sheet, touch} from './float.js';

const $ = i => document.getElementById(i);
const nth = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');

/* ------------------------------------------------------------------ expiry dates */
export async function expiry() {
  const D = await get('sunsets.json'), NOW = 2026.4, R = D.rows;
  let cur = null;
  const tell = r => {
    const s = $('exsay'), a = el('a', '', `Read article ${r.a}`), lim = r.y < 1 ? 'three months' : `${r.y} year${r.y > 1 ? 's' : ''}`;
    a.href = `${up}law/${r.a}/`;
    s.replaceChildren(el('b', '', r.t), `. Limit: ${lim}. ${r.w} `, a);
  };
  const long = r => !r.end || r.end > 1970, rowh = (r, sm) => long(r) ? (sm ? 45 : 50) : sm ? 27 : 29, head = sm => sm ? 34 : 14;
  const tall = sm => 26 + D.groups.reduce((h, [g]) => h + head(sm) + R.filter(r => r.g === g).reduce((n, r) => n + rowh(r, sm), 0) + 10, 0);
  const box = $('exp'), fit = () => { const h = tall(box.clientWidth < 760) + 'px'; if (box.style.height !== h) box.style.height = h; };
  fit();
  addEventListener('resize', fit);
  const F = fig(box, (s, w, h) => {
    const sm = w < 760, l = sm ? 0 : Math.min(290, w * .23), X = y => l + (y - 1950) / 81 * (w - l - 2);
    let y = 26;
    for (let t = 1950; t <= 2030; t += sm ? 20 : 10) s.append(svg('line', {x1: X(t), x2: X(t), y1: 20, y2: h, class: 'hair'}), svg('text', {x: X(t), y: 13, class: 'tick', 'text-anchor': t === 1950 ? 'start' : t === 2030 ? 'end' : 'middle'}, t));
    s.append(svg('line', {x1: X(NOW), x2: X(NOW), y1: 20, y2: h, class: 'dash'}));
    D.groups.forEach(([g, name]) => {
      const L = R.filter(r => r.g === g);
      if (sm) { s.append(svg('text', {x: 0, y: y + 22, class: 'gh'}, name), svg('text', {x: w, y: y + 22, class: 'gh', 'text-anchor': 'end'}, L.length)); }
      else s.append(svg('text', {x: 0, y: y + 33, class: 'gh'}, name), svg('text', {x: l - 22, y: y + 33, class: 'gh', 'text-anchor': 'end'}, L.length));
      y += head(sm);
      L.forEach(r => {
        const hh = rowh(r, sm), up2 = long(r), bh = sm ? 13 : 17, by = y + (up2 ? hh - bh - 5 : (hh - bh) / 2), first = 1950 + r.y, b = (x0, x1, c, st = '') => { const e = svg('rect', {x: X(x0), y: by, width: Math.max(2.5, X(x1) - X(x0) - 1.5), height: bh, class: 'ex ' + c + (cur === r ? ' on' : ''), style: st}); s.append(e); return e; };
        if (r.g === 'cut') { b(1950, r.end, 'x0'); b(r.end, first, 'xc'); } else b(1950, first, 'x0');
        let at = first;
        r.x.forEach(([to, n]) => { b(at, to, 'x1'); if (!sm && to - at > 5) s.append(svg('text', {x: (X(at) + X(to)) / 2, y: by + bh - 4, class: 'exn', 'text-anchor': 'middle'}, nth(n))); at = to; });
        if (r.g === 'law') b(first, NOW, 'x2');
        if (r.g === 'late') b(first, r.end, 'x3');
        const name2 = sm && r.s || r.t;
        s.append(svg('text', up2 ? {x: X(1950), y: by - 6, class: 'exl'} : {x: X(Math.max(r.end, first)) + 8, y: by + bh / 2 + 5, class: 'exl'}, name2));
        const g8 = svg('rect', {x: l, y, width: w - l, height: hh, class: 'grab'});
        g8.onpointerenter = g8.onclick = () => { if (cur !== r) { cur = r; tell(r); F.go(); } };
        s.append(g8);
        y += hh;
      });
      y += 10;
      s.append(svg('line', {x1: 0, x2: w, y1: y - 3, y2: y - 3, class: 'hair'}));
    });
  });
  cur = R[0];
  tell(cur);
  F.go();

  /* the reason given for each extension: the marked words are the only ones that change */
  tabs($('exy'), D.reasons.map(r => r.y), i => {
    const r = D.reasons[i], l = el('a', '', r.u ? 'Read it' : `Read the ${nth(r.n)} Amendment`);
    $('exq').replaceChildren(...r.q.split(/[[\]]/).map((t, j) => j % 2 ? el('mark', '', t) : document.createTextNode(t)));
    l.href = r.u || `${up}explore/${r.n}/`;
    $('exn').replaceChildren(r.s ? r.s + ' ' : '', l);
  });

  /* article 336 shrinks by a tenth every two years, then stops */
  const P = [100, 90, 81, 72.9, 65.61, 0];
  fig($('exs'), (s, w, h) => {
    const cw = w / 6, Y = v => h - 26 - v / 100 * (h - 56);
    P.forEach((v, i) => { s.append(svg('rect', {x: i * cw, y: Y(v), width: cw - 4, height: Math.max(2, h - 26 - Y(v)), class: i === 5 ? 'hot' : 'sol'}), svg('text', {x: i * cw + (cw - 4) / 2, y: Y(v) - 8, class: 'num', 'text-anchor': 'middle'}, i === 5 ? '0' : `${Math.round(v)}%`), svg('text', {x: i * cw + (cw - 4) / 2, y: h - 6, class: 'tick', 'text-anchor': 'middle'}, 1950 + 2 * i)); });
  });
}

/* ------------------------------------------------------------------ repeal a law */
export async function repeal() {
  const D = await get('central.json'), A = D.acts, K = Object.keys(A).sort((a, b) => A[a][1] - A[b][1] || a.localeCompare(b, 'en', {numeric: true})), ix = Object.fromEntries(K.map((k, i) => [k, i])), into = {}, secs = {};
  D.edges.forEach(([a, b, n]) => { if (a === b) return; (into[b] ??= []).push(a); secs[b] = (secs[b] || 0) + n; });
  const name = k => A[k][0].replace(/^The /, ''), top = Math.max(...K.map(k => (into[k] || []).length)), find = t => K.find(k => A[k][0].includes(t));
  const EG = [['Penal Code', 'Indian Penal Code'], ['Income-tax', 'Income-Tax Act, 1961'], ['Reserve Bank', 'Reserve Bank of India Act'], ['Societies', 'Societies Registration Act'], ['Labour disputes', 'Industrial Disputes Act'], ['Contracts', 'Indian Contract Act']].map(([s, t]) => [s, find(t)]).filter(e => e[1]);
  let cur = null, one = new Set(), two = new Set(), hov = null, T = [];
  const list = $('rpl');
  list.append(...K.map(k => { const o = el('option'); o.value = A[k][0]; return o; }));
  const F = fig($('rpf'), (s, w, h) => {
    let z = 60;
    while (Math.ceil(K.length / Math.floor(w / z)) * z > h) z -= .25;
    const n = Math.floor(w / z), g = w / n;
    T = K.map((k, i) => { const r = svg('rect', {x: (i % n) * g, y: Math.floor(i / n) * z, width: g - (z > 14 ? 3 : 2), height: z - (z > 14 ? 3 : 2), rx: 1.5, class: 'rp'}); r.style.setProperty('--o', .16 + .6 * Math.sqrt((into[k] || []).length / top)); s.append(r); return r; });
    const at = e => { const b = s.getBoundingClientRect(), x = Math.floor((e.clientX - b.left) / g), y = Math.floor((e.clientY - b.top) / z), i = y * n + x; return x >= 0 && x < n ? K[i] : null; };
    s.onpointermove = e => { const k = at(e); if (k === hov) return; hov = k; const q = $('rph'); if (!k) { q.textContent = ''; return; } q.replaceChildren(el('b', '', A[k][0]), k === cur ? '. The law you repealed.' : one.has(k) ? `. Mentions ${name(cur)}.` : two.has(k) ? `. Mentions a law that mentions ${name(cur)}.` : `. ${(into[k] || []).length || 'No'} other laws mention it.`); };
    s.onpointerleave = () => { hov = null; $('rph').textContent = ''; };
    s.onclick = e => { const k = at(e); if (k) go(k); };
    paint(n);
  });
  function paint(n, wave) {
    const c = cur ? ix[cur] : 0;
    T.forEach((r, i) => { const k = K[i], d = wave ? Math.hypot(i % n - c % n, Math.floor(i / n) - Math.floor(c / n)) * 14 : 0; r.style.transitionDelay = wave && (one.has(k) || two.has(k)) ? `${d + (two.has(k) ? 900 : 0)}ms` : '0ms'; r.setAttribute('class', 'rp' + (k === cur ? ' me' : one.has(k) ? ' a' : two.has(k) ? ' b' : '')); });
  }
  function go(k) {
    cur = k;
    one = new Set(into[k] || []);
    two = new Set([...one].flatMap(x => into[x] || []).filter(x => x !== k && !one.has(x)));
    $('rpq').value = '';
    $('rpn').textContent = one.size ? num(one.size) : 'No';
    $('rpt').textContent = `other law${one.size === 1 ? '' : 's'} mention${one.size === 1 ? 's' : ''} ${A[k][0].replace(/^The /, 'the ')}`;
    const ex = [...one].sort((a, b) => (into[b] || []).length - (into[a] || []).length).slice(0, 3).map(name);
    $('rpw').textContent = one.size ? `In ${num(secs[k])} section${secs[k] === 1 ? '' : 's'}${ex.length > 2 ? `, including parts of the ${ex[0]}, the ${ex[1]} and the ${ex[2]}` : ''}. ${two.size ? `${num(two.size)} more mention one of those.` : ''}` : 'Repeal it and no other law in this set would point at something missing.';
    [...$('rpe').children].forEach((b, i) => b.setAttribute('aria-pressed', EG[i][1] === k));
    const w = T.length ? T.findIndex((r, i) => i && r.getAttribute('y') !== T[0].getAttribute('y')) : 1;
    paint(w > 0 ? w : T.length, true);
  }
  auto($('rpe'), EG.map(([s, k]) => { const b = el('button', '', s); b.onclick = () => go(k); $('rpe').append(b); return b; }));
  $('rpq').oninput = () => { const v = $('rpq').value, k = K.find(k => A[k][0] === v); if (k) go(k); };
  $('rpq').onkeydown = e => { if (e.key !== 'Enter') return; const v = $('rpq').value.trim().toLowerCase(), k = v && K.filter(k => A[k][0].toLowerCase().includes(v)).sort((a, b) => (into[b] || []).length - (into[a] || []).length)[0]; if (k) go(k); };
  go(EG[0][1]);
}

/* ------------------------------------------------------------------ the tries */
const ABOUT = {'21B': 'A new right 21B: health, housing, water and more', '16A': 'A new article 16A: a right to work, or new job quotas', '30A': 'A new article 30A, next to minority schools', 124: 'The Supreme Court and its judges', 16: 'Equal chances at government jobs', 15: 'Discrimination', '51A': 'The duties of citizens', 217: 'High Court judges', 130: 'Where the Supreme Court sits', 85: 'How often Parliament must meet', 324: 'The Election Commission', 75: 'Union Ministers', 72: 'The President\'s power to pardon', 164: 'State Ministers', 80: 'The Rajya Sabha', 348: 'The language of the courts', 84: 'Who can be an MP', 174: 'How often State Assemblies must meet'};
export async function tries(law) {
  const [{bills: B}, PR] = await Promise.all([get('attempts.json'), get('proposals.json')]), K = {law: 'ok', passed: 'ok', negatived: 'hot', pending: 'pend'}, W = {law: 'became law', passed: 'passed', negatived: 'defeated', pending: 'recorded as pending', lapsed: 'lapsed', withdrawn: 'withdrawn'};
  let g = false, art = null, cur = null;
  const has = (b, a) => b.a.includes(a) || b.n.includes(a), about = a => ABOUT[a] || law.titles[a] || `A new article ${a}`;
  const top = () => { const m = {}; B.filter(b => b.g === g).forEach(b => new Set([...b.a, ...b.n]).forEach(a => { m[a] = (m[a] || 0) + 1; })); delete m[0]; return Object.entries(m).sort((a, b) => b[1] - a[1]).slice(0, 12); };
  const tell = () => {
    const X = B.filter(b => b.g === g && (!art || has(b, art))), ok = X.filter(b => K[b.f] === 'ok').length, s = $('trs'), Y = X.map(b => b.y);
    if (cur) { const w = PR.bills[cur.k]; s.replaceChildren(el('b', '', `${cur.y}${w && !/not readable|different bill/.test(w) ? '' : `: ${cur.t.replace(/\s+/g, ' ').replace(/^THE CONSTITUTION/, 'The Constitution').slice(0, 150)}`}`), `${w && !/not readable|different bill/.test(w) ? `: ${w}` : '.'} ${(W[cur.f] || 'No outcome recorded').replace(/^./, c => c.toUpperCase())}.`); return; }
    s.textContent = art ? `${about(art)}: proposed ${X.length} times between ${Math.min(...Y)} and ${Math.max(...Y)}. ${ok || 'None'} became law.` : `${num(X.length)} bills. ${ok ? `${ok} passed or became law` : 'None became law'}.`;
  };
  const F = fig($('trf'), (s, w, h) => {
    const X = y => 8 + (y - 1952) / 75 * (w - 16), by = {};
    B.filter(b => b.g === g).sort((a, b) => (K[b.f] ? 1 : 0) - (K[a.f] ? 1 : 0)).forEach(b => (by[b.y] ??= []).push(b));
    if (art) for (const y in by) by[y].sort((a, b) => has(b, art) - has(a, art));
    const m = Math.max(...Object.values(by).map(v => v.length)), cw = Math.max(3, (w - 16) / 75 - 1.5), hh = Math.min(16, (h - 34) / m);
    for (let y = 1960; y <= 2020; y += w < 700 ? 20 : 10) s.append(svg('text', {x: X(y), y: h - 4, class: 'tick', 'text-anchor': 'middle'}, y));
    s.append(svg('line', {x1: 0, x2: w, y1: h - 22, y2: h - 22, class: 'axis'}));
    for (const y in by) by[y].forEach((b, i) => { const off = art && !has(b, art), c = svg('rect', {x: X(+y) - cw / 2, y: h - 24 - (i + 1) * hh, width: cw, height: Math.max(1, hh - 1), class: (art && !off ? 'lit7 ' : '') + (K[b.f] || 'dim') + (off ? ' off7' : '')}); c.onpointerenter = c.onclick = () => { cur = b; tell(); }; s.append(c); });
    s.onpointerleave = () => { cur = null; tell(); };
  });
  const about8 = () => { const p = $('trp'), t = art && PR.targets[art]; if (!t) { p.replaceChildren(); return; } const m = t.ideas[0]?.[1] || 1, e = t.eg[0]; p.replaceChildren(el('p', '', t.sum), ...t.ideas.slice(0, 5).map(([i, n]) => { const r = el('div', 'idea8'), b = el('i'); b.style.width = n / m * 100 + '%'; r.append(b, el('span', '', i), el('em', '', n)); return r; }), ...(e ? [el('h4', '', `For example, ${e.y}`), el('q', '', e.q)] : []), el('p', 'k', `From the ${t.read} of ${t.n} bills whose text we could read.`)); };
  const rows = () => { about8(); const L = top(), m = L[0][1]; $('tra').parentNode.hidden = g; $('tra').closest('.trg').classList.toggle('solo', g); $('tra').replaceChildren(...L.map(([a, n]) => { const b = el('button'), i = el('i'); i.style.width = n / m * 100 + '%'; b.append(i, el('span', '', about(a)), el('em', '', n)); b.setAttribute('aria-pressed', a === art); b.onclick = () => { art = art === a ? null : a; cur = null; rows(); tell(); F.go(); }; return b; })); };
  tabs($('tt'), ['MPs on their own', 'The Government'], i => { g = i === 1; art = null; cur = null; rows(); tell(); F.go(); });
}

/* ------------------------------------------------------------------ how long a mistake lasts before it is fixed */
export async function lasting(FA) {
  const H = await get('hindsight.json'), yr = d => +d.slice(0, 4) + (+d.slice(5, 7) - 1) / 12 + (+d.slice(8, 10) - 1) / 365, span = (a, b) => { const y = yr(b) - yr(a); return y < 1 / 12 ? `${Math.max(1, Math.round(y * 365))} days` : y < 1 ? `${Math.round(y * 12)} months` : `${Math.round(y)} year${Math.round(y) === 1 ? '' : 's'}`; };
  const R = [...FA.faults.filter(f => f.since && f.until).map(f => ({t: f.head, a: f.since, b: f.until, w: f.why, by: 'a later amendment or order', k: 'Constitution'})),
    ...H.laws.filter(l => l.to).map(l => ({t: l.t, a: l.f, b: l.to, w: l.next, k: l.n ? 'Constitution' : 'law'}))].sort((p, q) => (yr(q.b) - yr(q.a)) - (yr(p.b) - yr(p.a)));
  const yrs = R.map(r => yr(r.b) - yr(r.a)).sort((a, b) => a - b), med = yrs[Math.floor(yrs.length / 2)];
  let cur = R[0];
  const tell = () => $('fixs').replaceChildren(el('b', '', cur.t), `: ${span(cur.a, cur.b)}, from ${cur.a.slice(0, 4)} to ${cur.b.slice(0, 4)}. ${cur.w}`);
  const box = $('fixf'), fit = () => { const v = R.length * (box.clientWidth < 760 ? 38 : 30) + 34 + 'px'; if (box.style.height !== v) box.style.height = v; };
  fit();
  addEventListener('resize', fit);
  const F = fig(box, (s, w, h) => {
    const sm = w < 760, rh = sm ? 38 : 30, l = sm ? 0 : Math.min(470, w * .34), X = y => l + (y - 1950) / 77 * (w - l - 8);
    for (let t = 1950; t <= 2020; t += sm ? 20 : 10) s.append(svg('line', {x1: X(t), x2: X(t), y1: 20, y2: h, class: 'hair'}), svg('text', {x: X(t), y: 13, class: 'tick', 'text-anchor': t === 1950 ? 'start' : 'middle'}, t));
    R.forEach((r, i) => {
      const y = 26 + i * rh, by = sm ? y + 19 : y + 8, on = r === cur;
      s.append(svg('text', {x: 0, y: sm ? y + 13 : y + 19, class: 'ptx'}, r.t), svg('rect', {x: X(yr(r.a)), y: by, width: Math.max(3, X(yr(r.b)) - X(yr(r.a))), height: 11, class: (r.k === 'law' ? 'hot' : 'sol') + (on ? ' pon' : '')}), svg('text', sm ? {x: w, y: y + 13, class: 'tick', 'text-anchor': 'end'} : {x: l - 18, y: y + 19, class: 'tick', 'text-anchor': 'end'}, span(r.a, r.b)));
      const g = svg('rect', {x: 0, y, width: w, height: rh, class: 'grab'});
      g.onpointerenter = g.onclick = () => { if (cur !== r) { cur = r; tell(); F.go(); } };
      s.append(g);
    });
  });
  $('fixs').dataset.med = med;
  tell();
}

/* ------------------------------------------------------------------ who gained powers, and who lost them */
export async function power() {
  const P = await get('powers.json'), T = P.dates.map(d => +d.slice(0, 4) + (+d.slice(5, 7) - 1) / 12), K = [['Powers', 'powers'], ['Duties', 'duties'], ['Rights and immunities', 'rights and immunities']];
  let k = 0, sel = 'State Legislatures', hov = null;
  const v = (g, i) => P.n[g][k][i], last = T.length - 1, order = () => [...P.groups].sort((a, b) => (v(b, last) - v(b, 0)) - (v(a, last) - v(a, 0)) || v(b, last) - v(a, last));
  const tell = () => {
    const g = sel, b = P.big.filter(x => x.actor === g && (k === 0 ? x.kind === 'power' : k === 1 ? x.kind === 'duty' : /right|immunity/.test(x.kind))), s = $('pws'), lo = Math.min(...P.n[g][k]), hi = Math.max(...P.n[g][k]);
    s.replaceChildren(el('b', '', g), `: ${v(g, 0)} ${K[k][1]} in 1950, ${v(g, last)} today${hi > Math.max(v(g, 0), v(g, last)) ? `, at most ${hi}` : ''}${lo < Math.min(v(g, 0), v(g, last)) ? `, at least ${lo}` : ''}.`);
    if (b.length) { const x = b[0]; s.append(` The biggest change: the ${x.amendment}, ${x.date.slice(0, 4)}, ${x.change > 0 ? '+' : ''}${x.change}. For example, article ${x.art}: `, el('q', '', x.q)); }
  };
  const F = fig($('pwf'), (s, w, h) => {
    const sm = w < 760, rr = sm ? 6 : 150, top = Math.max(...P.groups.map(g => Math.max(...P.n[g][k]))), X = y => (y - 1950) / 77 * (w - rr), Y = n => h - 24 - n / top * (h - 40);
    for (let t = 1950; t <= 2020; t += sm ? 20 : 10) s.append(svg('line', {x1: X(t), x2: X(t), y1: 6, y2: h - 22, class: 'hair'}), svg('text', {x: X(t), y: h - 5, class: 'tick', 'text-anchor': t === 1950 ? 'start' : 'middle'}, t));
    const path = g => P.n[g][k].map((n, i) => `${i ? `H${X(T[i])}V` : `M${X(T[i])},`}${Y(n)}`).join('') + `H${X(2026.4)}`;
    P.groups.filter(g => g !== sel).forEach(g => s.append(svg('path', {d: path(g), class: 'pwl'})));
    s.append(svg('path', {d: path(sel), class: 'pwl on'}));
    if (!sm) { const L = order().slice(0, 4).concat(sel).filter((g, i, a) => a.indexOf(g) === i).map(g => [g, Y(v(g, last)) + 5]).sort((a, b) => a[1] - b[1]); L.forEach((p, i) => { if (i && p[1] < L[i - 1][1] + 17) p[1] = L[i - 1][1] + 17; }); const over = Math.max(0, L[L.length - 1][1] - (h - 26)); L.forEach(([g, y]) => s.append(svg('text', {x: X(2026.4) + 8, y: y - over, class: g === sel ? 'pwt on' : 'pwt'}, `${g} ${v(g, last)}`))); }
    P.big.filter(x => x.actor === sel && Math.abs(x.change) >= 5).forEach(x => { const i = P.dates.indexOf(x.date); if (i < 0) return; s.append(svg('circle', {cx: X(T[i]), cy: Y(P.n[sel][k][i]), r: 4, class: 'dot'})); });
    s.onpointermove = s.onclick = e => { const b = s.getBoundingClientRect(), y = 1950 + (e.clientX - b.left) / (w - rr) * 77, i = Math.max(0, T.findLastIndex(t => t <= y)), q = $('pws'); if (i === hov) return; hov = i; const ch = P.groups.map(g => [g, P.n[g][k][i] - (i ? P.n[g][k][i - 1] : 0)]).filter(c => c[1]); q.replaceChildren(el('b', '', `${P.dates[i].slice(0, 4)}, ${P.acts[i]}`), ch.length ? `: ${ch.map(([g, c]) => `${g} ${c > 0 ? '+' : ''}${c}`).join(', ')}.` : ': no change here.'); };
    s.onpointerleave = () => { hov = null; tell(); };
  });
  const rows = () => { const L = order(), m = Math.max(...L.map(g => Math.abs(v(g, last) - v(g, 0)))) || 1; $('pwr').replaceChildren(...L.map(g => { const b = el('button'), d = v(g, last) - v(g, 0), i = el('i'); i.style.width = Math.abs(d) / m * 50 + '%'; i.className = d < 0 ? 'neg' : ''; b.append(i, el('span', '', g), el('em', '', `${v(g, 0)} → ${v(g, last)}`)); b.setAttribute('aria-pressed', g === sel); b.onclick = () => { sel = g; rows(); tell(); F.go(); }; return b; })); };
  tabs($('pwk'), K.map(x => x[0]), i => { k = i; rows(); tell(); F.go(); });
}

/* ------------------------------------------------------------------ the articles as a slowly turning network you can point at */
export async function net() {
  const R = await get('refs.json'), c = $('net3d'), x = c.getContext('2d'), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const n = R.ids.length, ix = Object.fromEntries(R.ids.map((a, i) => [a, i])), deg = new Array(n).fill(0), E = [], out = R.ids.map(() => []), inn = R.ids.map(() => []);
  R.good.forEach(([a, b]) => { const p = ix[a], q = ix[b]; if (p == null || q == null || p === q) return; E.push([p, q]); deg[p]++; deg[q]++; out[p].push(q); inn[q].push(p); });
  const part = new Array(n).fill(0);
  R.parts.forEach(([, s], k) => { for (let i = s; i < n; i++) part[i] = k; });
  /* articles spread on a sphere in their order, so each Part is a band */
  const P = R.ids.map((_, i) => { const y = 1 - 2 * (i + .5) / n, r = Math.sqrt(1 - y * y), t = i * 2.399963; return [Math.cos(t) * r, y, Math.sin(t) * r]; });
  const probe = document.body.appendChild(el('i')), css = v => { probe.style.color = `var(${v})`; return getComputedStyle(probe).color; }, col = () => ['--e1', '--e3', '--e4', '--e5', '--e2', '--k'].map(css);
  probe.hidden = true;
  let C = col(), ink = css('--ink'), a = .6, tilt = .35, on = false, raf = 0, W = 0, H = 0, Q = [], hov = -1, drag = null, held = false;
  const name = i => R.ids[i] === 'PREAMBLE' ? 'The Preamble' : `Article ${R.ids[i]}. ${R.titles[i]}`;
  const size = () => { const r = c.getBoundingClientRect(), d = devicePixelRatio || 1; W = r.width; H = r.height; c.width = W * d; c.height = H * d; x.setTransform(d, 0, 0, d, 0, 0); };
  function draw() {
    if (!W) size();
    const s = Math.min(W, H) * .46, cx = W / 2, cy = H / 2, ca = Math.cos(a), sa = Math.sin(a), ct = Math.cos(tilt), st = Math.sin(tilt), lit = hov >= 0 ? new Set([hov, ...out[hov], ...inn[hov]]) : null;
    Q = P.map(([px, py, pz]) => { const X = px * ca + pz * sa, Z = -px * sa + pz * ca, Y = py * ct - Z * st, Z2 = py * st + Z * ct, k = 2.6 / (2.6 + Z2); return [cx + X * s * k, cy + Y * s * k, Z2]; });
    x.clearRect(0, 0, W, H);
    E.forEach(([p, q]) => {
      const z = (Q[p][2] + Q[q][2]) / 2, mine = lit && (p === hov || q === hov);
      x.globalAlpha = mine ? .95 : (lit ? .04 : .1 + .22 * (1 - (z + 1) / 2)); x.lineWidth = mine ? 1.6 : .7; x.strokeStyle = mine ? ink : C[part[p] % 5];
      x.beginPath(); x.moveTo(Q[p][0], Q[p][1]); x.lineTo(Q[q][0], Q[q][1]); x.stroke();
    });
    [...Q.keys()].sort((i, j) => Q[j][2] - Q[i][2]).forEach(i => {
      const z = Q[i][2], r = (1.1 + Math.sqrt(deg[i]) * .9) * (1.15 - z * .3) + (i === hov ? 3 : 0);
      x.globalAlpha = lit ? (lit.has(i) ? 1 : .12) : .35 + .6 * (1 - (z + 1) / 2); x.fillStyle = i === hov ? ink : deg[i] ? C[part[i] % 5] : ink;
      x.beginPath(); x.arc(Q[i][0], Q[i][1], r, 0, 7); x.fill();
    });
    x.globalAlpha = 1;
  }
  const tick = () => { if (!held) a += .0022; draw(); if (on) raf = requestAnimationFrame(tick); };
  const near = e => { const b = c.getBoundingClientRect(), px = e.clientX - b.left, py = e.clientY - b.top; let best = -1, d = 14 * 14; Q.forEach(([qx, qy, z], i) => { if (z > .35) return; const k = (qx - px) ** 2 + (qy - py) ** 2; if (k < d) { d = k; best = i; } }); return best; };
  const info = i => { const l = el('a', '', 'Open this article'); l.href = `${up}law/${R.ids[i]}/`; return [el('b', '', name(i)), el('p', '', `${out[i].length ? `Mentions ${out[i].length} other article${out[i].length > 1 ? 's' : ''}` : 'Mentions no other article'}, and ${inn[i].length ? `is mentioned by ${inn[i].length}` : 'none mentions it'}.`), ...(touch ? [l] : [])]; };
  c.addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY, a, tilt, false]; if (e.pointerType === 'mouse') c.setPointerCapture(e.pointerId); });
  c.addEventListener('pointermove', e => {
    if (drag && (e.pointerType !== 'mouse' || e.buttons)) { const dx = e.clientX - drag[0], dy = e.clientY - drag[1]; if (Math.abs(dx) + Math.abs(dy) > 6) drag[4] = true; a = drag[2] + dx / 120; tilt = Math.max(-1.2, Math.min(1.2, drag[3] + dy / 160)); hov = -1; away(); draw(); return; }
    if (touch) return;
    const i = near(e); held = i >= 0; c.classList.toggle('on8', i >= 0);
    if (i !== hov) { hov = i; draw(); }
    if (i >= 0) card(e, info(i)); else away();
  });
  c.addEventListener('pointerleave', () => { held = false; hov = -1; away(); c.classList.remove('on8'); draw(); });
  c.addEventListener('pointerup', e => {
    const moved = drag && drag[4]; drag = null;
    if (moved) return;
    const i = near(e);
    if (touch) { hov = i; held = i >= 0; draw(); if (i >= 0) sheet(info(i)); }
    else if (i >= 0) location.href = `${up}law/${R.ids[i]}/`;
  });
  addEventListener('theme', () => { C = col(); ink = css('--ink'); draw(); });
  new ResizeObserver(() => { size(); draw(); }).observe(c);
  new IntersectionObserver(([e]) => { on = e.isIntersecting && !calm; cancelAnimationFrame(raf); if (on) raf = requestAnimationFrame(tick); }).observe(c);
  document.addEventListener('visibilitychange', () => { if (document.hidden) { on = false; cancelAnimationFrame(raf); } });
  size(); draw();
}
