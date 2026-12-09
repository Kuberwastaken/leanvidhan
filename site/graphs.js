/* The pictures below the cloth. */
import {el, get, svg, fig, tax, inr, num, up, eraOf, ERAS} from './viz.js';
import {ink, ms, T0, T1} from './weave.js';
import {long, who} from './strip.js';
const $ = i => document.getElementById(i);
/* tabs marked data-auto="n" step through their first n choices while they are in view, until someone touches the section */
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
export function auto(box, B) {
  const n = Math.min(B.length, +box.dataset.auto || 0), sec = box.closest('section') || box.parentNode;
  if (!n || calm || n < 2) return;
  let i = 0, t = 0, seen = false, done = false;
  const stop = () => { done = true; clearInterval(t); };
  ['pointerdown', 'keydown'].forEach(e => sec.addEventListener(e, ev => { if (ev.isTrusted) stop(); }, {passive: true}));
  new IntersectionObserver(([e]) => { if (done) return; if (e.isIntersecting && !seen) { seen = true; t = setInterval(() => { i = (i + 1) % n; B[i].click(); if (i === 0) stop(); }, 2600); } else if (!e.isIntersecting && seen) { clearInterval(t); seen = false; } }, {rootMargin: '-25% 0px -35% 0px'}).observe(box);
}
export const tabs = (box, names, pick, first = 0) => { const B = names.map((n, i) => { const b = el('button', '', n); b.onclick = () => on(i); box.append(b); return b; }), on = i => { B.forEach((b, j) => b.setAttribute('aria-pressed', i === j)); if (box.scrollWidth > box.clientWidth) box.scrollTo({left: B[i].offsetLeft - box.offsetLeft - 60, behavior: 'smooth'}); pick(i); }; on(first); auto(box, B); };

/* ---------------------------------------------------------------- what it means */
export function meaning() { const M = [...document.querySelectorAll('.mean')]; tabs($('mtabs'), M.map(m => m.dataset.m), i => M.forEach((m, j) => { m.hidden = i !== j; })); }

/* ---------------------------------------------------------------- the tree */
export function rings(D) {
  const c = $('ring'), g = c.getContext('2d'), A = D.arts.filter(a => a.id !== 'PREAMBLE'), N = A.length, GAP = .13, A0 = -Math.PI / 2 + GAP / 2, SP = (Math.PI * 2 - GAP) / N;
  const V = A.map(a => { const v = a.a ? [[T0, 0]] : []; a.o.forEach(o => { const t = ms(o[2]), s = o[3] === 'omit' ? null : o[0], l = v[v.length - 1]; if (l && l[0] === t) l[1] = s; else v.push([t, s]); }); return v; });
  let R0, R1, w, pick = null, grown = 0, C = ink();
  const rad = t => R0 + (t - T0) / (T1 - T0) * (R1 - R0);
  const draw = () => {
    w = c.clientWidth;
    if (!w) return;
    const d = Math.min(2, devicePixelRatio || 1), m = w / 2;
    c.width = c.height = w * d;
    g.scale(d, d);
    R1 = m - (w < 500 ? 18 : 26); R0 = R1 * .2;
    const lim = T0 + (T1 - T0) * grown;
    V.forEach((v, i) => v.forEach(([t, s], j) => {
      if (s == null || t > lim) return;
      const e = Math.min(lim, v[j + 1]?.[0] ?? T1), r0 = rad(t), r1 = rad(e), a = A0 + i * SP;
      if (r1 - r0 < .05) return;
      g.beginPath(); g.arc(m, m, r1, a, a + SP * (w < 500 ? .98 : .86)); g.arc(m, m, r0, a + SP * (w < 500 ? .98 : .86), a, true); g.closePath();
      g.globalAlpha = pick == null || pick[0] === i ? 1 : .28;
      g.fillStyle = `rgb(${C.era[s === 0 ? 0 : eraOf(s)].map(Math.round)})`;
      g.fill();
    }));
    g.globalAlpha = 1;
    g.fillStyle = getComputedStyle(c).color;
    g.font = `${w < 500 ? 11 : 13}px Anek, sans-serif`;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    let last = -9;
    A.forEach((a, i) => { if (i && A[i - 1].p === a.p) return; const th = A0 + i * SP, n = A.slice(i).findIndex(b => b.p !== a.p), mid = th + (n < 0 ? N - i : n) * SP / 2; if (mid - last < (w < 500 ? .17 : .1)) return; last = mid; g.fillText(a.p, m + Math.cos(mid) * (R1 + (w < 500 ? 9 : 14)), m + Math.sin(mid) * (R1 + (w < 500 ? 9 : 14))); });
    if (w > 560) [1950, 1977, 2000, 2026].forEach(y => { const r = y === 1950 ? R0 : y === 2026 ? R1 : rad(Date.UTC(y, 0, 1)); g.fillText(y, m, m - r + (y === 2026 ? 6 : 0)); });
  };
  const say = () => {
    const s = $('rsay');
    if (!pick) { s.textContent = ''; return; }
    const [i, t] = pick, a = A[i], v = V[i].filter(x => x[0] <= t).pop(), l = el('a', '', `${a.id}. ${a.t}`);
    l.href = `${up}law/${a.id}/`;
    s.replaceChildren(l, el('br'), `${long(t)}: ${!v ? 'not yet written' : v[1] == null ? 'removed' : v[1] === 0 ? 'the words of 1949' : `as left by the ${who(v[1], D.acts).replace(/^The /, '')}`}. ${V[i].length - 1 + (a.a ? 0 : 1)} change${V[i].length - 1 + (a.a ? 0 : 1) === 1 ? '' : 's'} in all.`);
  };
  const at = e => { const b = c.getBoundingClientRect(), x = e.clientX - b.left - w / 2, y = e.clientY - b.top - w / 2, r = Math.hypot(x, y); let th = Math.atan2(y, x) - A0; if (th < 0) th += Math.PI * 2; const i = Math.floor(th / SP); return r < R0 * .9 || r > R1 + 4 || i >= N || i < 0 ? null : [i, Math.min(T1, Math.max(T0, T0 + (r - R0) / (R1 - R0) * (T1 - T0)))]; };
  let q = 0;
  c.onpointermove = e => { const p = at(e), moved = p?.[0] !== pick?.[0]; pick = p; c.style.cursor = p ? 'pointer' : ''; say(); if (moved && !q) q = requestAnimationFrame(() => { q = 0; draw(); }); };
  c.onpointerleave = e => { if (e.pointerType === 'touch') return; pick = null; draw(); };
  c.addEventListener('click', e => { pick = at(e); draw(); say(); });
  new ResizeObserver(draw).observe(c);
  addEventListener('theme', () => { C = ink(); draw(); });
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  say();
  new IntersectionObserver((e, o) => { if (!e[0].isIntersecting) return; o.disconnect(); if (calm) { grown = 1; draw(); return; } const s = performance.now(), f = n => { const k = Math.min(1, (n - s) / 2400); grown = 1 - (1 - k) ** 2.2; draw(); if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); }, {threshold: .2}).observe(c);
}

/* ---------------------------------------------------------------- the machine */
const AT = {President: [.3, .13], 'Union Government': [.15, .3], 'Union Ministers': [.1, .1], Parliament: [.5, .2], 'Lok Sabha': [.44, .05], 'Rajya Sabha': [.58, .05], 'Election Commission': [.7, .13], 'Finance Commission': [.31, .36], 'Comptroller and Auditor-General': [.04, .43],
  'Supreme Court': [.88, .22], 'High Court': [.9, .42], 'Subordinate courts': [.95, .6], Tribunals: [.8, .56], 'All courts': [.76, .33], Judges: [.96, .08], Governor: [.36, .55], 'State Government': [.18, .57], 'State Legislature': [.57, .5], 'Legislative Assembly': [.47, .68], 'Legislative Council': [.64, .67],
  Panchayat: [.42, .84], Municipality: [.55, .86], 'Co-operative society': [.68, .82], 'Autonomous council': [.3, .76], 'The State': [.13, .79], Citizens: [.1, .95], Everyone: [.24, .95], 'Scheduled Castes and Tribes': [.4, .97], 'Backward classes': [.56, .98], 'Women and children': [.7, .96], Minorities: [.83, .96], Workers: [.93, .92], 'Public Service Commission': [.05, .65], 'Public servants': [.04, .24]};
const VERB = {duty: 'must', ban: 'must not', power: 'may', right: 'right:', immunity: 'immune:', limit: 'limit:', procedure: 'procedure:', effect: 'effect:', definition: 'meaning:', override: 'overrides:', goal: 'aim:', creation: 'sets up:', qualification: 'who qualifies:', saving: 'saves:'}, KC = k => k === 'power' ? 'e1' : k === 'duty' ? 'e4' : k === 'ban' || k === 'limit' ? 'e2' : k === 'right' || k === 'immunity' ? 'e3' : 'e6';
export async function machine() {
  const R = (await get('machine.json')).filter(r => AT[r[0]] && AT[r[1]] && r[0] !== r[1]), KS = [['All of it', null], ['May', ['power']], ['Must', ['duty']], ['Must not', ['ban', 'limit']], ['Rights', ['right', 'immunity']]];
  let kinds = null, cur = 'President', held = false, F;
  const list = a => {
    const X = R.filter(r => (!kinds || kinds.includes(r[2])) && (r[0] === a || r[1] === a)), o = X.filter(r => r[0] === a), i = X.length - o.length, sm = $('mlist');
    $('msay').replaceChildren(el('b', '', a), `: ${o.length} rule${o.length === 1 ? '' : 's'} where it acts on someone else, ${i} where someone acts on it.`);
    sm.replaceChildren(...[...o, ...X.filter(r => r[0] !== a)].slice(0, 12).map(r => { const li = el('li'), l = el('a', '', `art. ${r[3]}`), k = el('i', '', VERB[r[2]]); k.style.color = `var(--${KC(r[2])})`; l.href = `${up}law/${r[3]}/`; li.append(`${r[0]} `, k, ` ${r[4]} `, el('span', 'k', `(${r[1]}) `), l); return li; }));
  };
  F = fig($('mac'), (s, W, H) => {
    const sm = W < 760, P = a => sm ? [8 + AT[a][0] * (W - 16), 10 + AT[a][1] * (H - 30)] : [70 + AT[a][0] * (W - 170), 18 + AT[a][1] * (H - 44)], E = {};
    R.forEach(r => { if (kinds && !kinds.includes(r[2])) return; const k = `${r[0]}|${r[1]}`, e = E[k] ??= {a: r[0], b: r[1], n: 0, c: {}}; e.n++; const c = KC(r[2]); e.c[c] = (e.c[c] || 0) + 1; });
    const n = {};
    Object.values(E).sort((a, b) => b.n - a.n).forEach(e => {
      n[e.a] = (n[e.a] || 0) + e.n; n[e.b] = n[e.b] || 0;
      const [x0, y0] = P(e.a), [x1, y1] = P(e.b), dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy), b = Math.min(60, l * .18), mx = (x0 + x1) / 2 - dy / l * b, my = (y0 + y1) / 2 + dx / l * b, hw = (sm ? .9 : 1.5) * Math.sqrt(e.n) + .5, nx = -dy / l * hw, ny = dx / l * hw, c = Object.entries(e.c).sort((p, q) => q[1] - p[1])[0][0];
      const p = svg('path', {d: `M${x0 + nx},${y0 + ny}Q${mx + nx * .6},${my + ny * .6} ${x1},${y1}Q${mx - nx * .6},${my - ny * .6} ${x0 - nx},${y0 - ny}Z`, class: 'cog' + (e.a === cur || e.b === cur ? ' on' : ''), style: `fill:var(--${c})`});
      s.append(p);
    });
    Object.keys(AT).forEach(a => {
      const [x, y] = P(a), g = svg('g', {class: 'node' + (a === cur ? ' on' : '') + (a in n ? '' : ' off'), tabindex: 0, role: 'button', 'aria-label': a}), r = 2.5 + Math.sqrt(n[a] || 0) * (sm ? .7 : 1.15), show = !sm || (n[a] || 0) > 24 || a === cur || ['Citizens', 'High Court', 'Panchayat'].includes(a);
      g.append(svg('circle', {cx: x, cy: y, r: Math.max(r + 8, 14), class: 'grab'}), svg('circle', {cx: x, cy: y, r}));
      if (show) { const right = x > W * (sm ? .62 : .9), t = svg('text', {x: right ? x - r - 5 : x + r + 5, y: y + 4.5, 'text-anchor': right ? 'end' : 'start'}, a); g.append(t); }
      const go = h => { if (held && !h) return; held = h; cur = a; list(a); F.go(); };
      g.onpointerenter = e => { if (e.pointerType === 'mouse' && cur !== a) go(false); };
      g.onclick = () => go(true);
      g.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(true); } };
      s.append(g);
    });
  });
  $('mac').onclick = e => { if (!e.target.closest('.node')) held = false; };
  tabs($('mk'), KS.map(k => k[0]), i => { kinds = KS[i][1]; list(cur); F.go(); });
}

/* ---------------------------------------------------------------- how long words live */
export function lives(W, D) {
  const G = {}, Y = 365.25 * 864e5;
  W.th.forEach(q => { const k = q.act === 0 ? '0' : typeof q.act === 'number' ? String(q.act) : null; if (k == null) return; const g = G[k] ??= {b: q.b, n: 0, d: [], era: q.era, act: q.act}; g.n += q.n; if (q.d < Infinity) g.d.push([(q.d - q.b) / Y, q.n]); g.b = Math.min(g.b, q.b); });
  const L = Object.values(G).filter(g => g.n > 600).sort((a, b) => b.n - a.n);
  L.forEach(g => { g.d.sort((a, b) => a[0] - b[0]); g.left = 1 - g.d.reduce((s, d) => s + d[1], 0) / g.n; g.end = (T1 - g.b) / Y; });
  const LAB = {0: 'The words of 1949', 42: '42nd, 1976', 39: '39th, 1975', 38: '38th, 1975', 59: '59th, 1988', 1: '1st, 1951', 44: '44th, the repair'};
  let cur = null;
  const tell = () => { const g = cur; if (!g) { $('lsay').textContent = ''; return; } const p = Math.round(g.left * 100), l = el('a', '', who(g.act, D.acts)), five = 1 - g.d.filter(d => d[0] <= 5).reduce((s, d) => s + d[1], 0) / g.n; l.href = g.act === 0 ? `${up}law/` : `${up}explore/${g.act}/`; $('lsay').replaceChildren(l, `: after five years ${Math.round(five * 100)}% of its words still stood. Today ${p === 0 ? 'almost none do' : p + '% do'}.`); };
  const F = fig($('life'), (s, w, h) => {
    const sm = w < 700, m = {l: sm ? 38 : 48, r: sm ? 4 : 10, t: 14, b: 30}, X = a => m.l + a / 77 * (w - m.l - m.r), P = v => m.t + (1 - v) * (h - m.t - m.b);
    [0, .25, .5, .75, 1].forEach(v => s.append(svg('line', {x1: m.l, x2: w, y1: P(v), y2: P(v), class: v ? 'hair' : 'axis'}), svg('text', {x: 0, y: P(v) + 5, class: 'tick'}, `${v * 100}%`)));
    for (let a = 0; a <= 75; a += sm ? 25 : 5) s.append(svg('text', {x: a === 75 ? w : X(a), y: h - 7, class: 'tick', 'text-anchor': a === 75 ? 'end' : a ? 'middle' : 'start'}, a === 0 ? 'when written' : a === 5 ? '' : a % 25 === 0 || !sm ? (a === 75 ? '75 years on' : a) : ''));
    const line = g => { let v = 1, d = `M${X(0)},${P(1)}`; g.d.forEach(([a, n]) => { d += `H${X(a).toFixed(1)}`; v -= n / g.n; d += `V${P(Math.max(0, v)).toFixed(1)}`; }); return d + (v > .004 ? `H${X(g.end).toFixed(1)}` : ''); };
    [...L].reverse().forEach(g => {
      const on = cur === g, loud = !!LAB[g.act] && g.act !== 1 && g.act !== 44, p = svg('path', {d: line(g), class: 'sv' + (on ? ' on' : cur ? ' off' : loud ? ' loud' : ''), style: `stroke:var(${ERAS[g.era][2]});stroke-width:${Math.max(1.3, Math.min(g.act === 0 ? 9 : 6, Math.sqrt(g.n) / 34)) * (sm ? .6 : 1) + (on ? 1.5 : 0)}`}), hit = svg('path', {d: line(g), class: 'grabs'});
      hit.onpointerenter = hit.onclick = () => { if (cur !== g) { cur = g; tell(); F.go(); } };
      s.append(p, hit);
    });
    const at = (g, a) => 1 - g.d.filter(d => d[0] <= a).reduce((t, d) => t + d[1], 0) / g.n, lab = (k, a, dx, dy, an = 'start') => { const g = G[k]; if (g) s.append(svg('text', {x: X(a) + dx, y: P(Math.max(0, at(g, a))) + dy, 'text-anchor': an, class: 'lab'}, LAB[k])); };
    if (!sm) { lab(0, 50, 0, -14); lab(42, 8, 8, 24); lab(39, 4.2, 12, -14); } else { lab(0, 40, 0, -12); lab(42, 8, 8, 22); lab(39, 4.2, 10, -10); }
  });
  $('life').onpointerleave = () => { cur = null; tell(); F.go(); };
  tell();
}

/* ---------------------------------------------------------------- follow a rule */
const SEATS = [80, 48, 42, 40, 39, 29, 28, 26, 25, 25, 21, 20, 17, 14, 14, 13, 11, 10, 7, 5, 5, 4, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1], PLN = ['Uttar Pradesh', 'Maharashtra', 'West Bengal', 'Bihar', 'Tamil Nadu', 'Madhya Pradesh', 'Karnataka', 'Gujarat', 'Andhra Pradesh', 'Rajasthan', 'Odisha', 'Kerala', 'Telangana', 'Assam', 'Jharkhand', 'Punjab', 'Chhattisgarh', 'Haryana', 'Delhi', 'Uttarakhand', 'Jammu and Kashmir', 'Himachal Pradesh', 'Arunachal Pradesh', 'Goa', 'Manipur', 'Meghalaya', 'Tripura', 'Dadra and Nagar Haveli and Daman and Diu', 'Chandigarh', 'Mizoram', 'Nagaland', 'Puducherry', 'Sikkim', 'Andaman and Nicobar Islands', 'Ladakh', 'Lakshadweep'];
export function follow() {
  let k = 0, v = 1235000, fall = 48, pl = 4;
  const say = (...x) => $('fsay').replaceChildren(...x), link = (t, u) => { const a = el('a', '', t); a.href = up + u; return a; };
  const D = [
    (s, W, H) => {
      const a = 1194000, b = 1284000, lo = 1193500, hi = 1208500, X = y => (y - a) / (b - a) * W, Y = q => 30 + (hi - q) / (hi - lo) * (H - 60), P = [];
      for (let y = a; y <= b; y += 200) P.push(`${X(y).toFixed(1)},${Y(tax(y).kept).toFixed(1)}`);
      s.append(svg('path', {d: `M${X(12e5)},${Y(12e5)}L${X(1270588)},${Y(tax(1270588).kept)}L${X(1273933)},${Y(12e5)}Z`, class: 'loss'}), svg('line', {x1: X(12e5), x2: W, y1: Y(12e5), y2: Y(12e5), class: 'dash'}), svg('polyline', {points: P.join(' '), class: 'ln2'}));
      s.append(svg('text', {x: X(12e5) + 6, y: H - 8, class: 'tick'}, 'earn ₹12,00,000'), svg('text', {x: X(1273933), y: H - 8, class: 'tick', 'text-anchor': 'end'}, '₹12,73,933'), svg('line', {x1: X(12e5), x2: X(12e5), y1: Y(12e5), y2: H - 24, class: 'hair'}), svg('line', {x1: X(1273933), x2: X(1273933), y1: Y(12e5), y2: H - 24, class: 'hair'}));
      const t = tax(v), d = t.kept - 12e5;
      s.append(svg('line', {x1: X(v), x2: X(v), y1: Y(12e5), y2: Y(t.kept), class: 'gapl'}), svg('circle', {cx: X(v), cy: Y(t.kept), r: 7, class: 'dot'}));
      say(`Income tax, 2026-27. Someone who earns ${inr(v)} takes home ${inr(Math.round(t.kept))}. `, v <= 12e5 ? 'Up to ₹12,00,000 there is no tax. ' : d < 0 ? `That is ${inr(Math.round(-d))} less than someone who earns ₹12,00,000. ` : `That is ${inr(Math.round(d))} more than someone who earns ₹12,00,000. `, link('Why this happens', 'docs/cases/the-raise/'));
      s.onpointermove = e => { v = Math.round((a + (e.clientX - s.getBoundingClientRect().left) / W * (b - a)) / 100) * 100; F.go(); };
    },
    (s, W, H) => {
      const c = W < 600 ? 6 : 12, r = Math.ceil(36 / c), g = Math.min(W / c, (H - 6) / r), R = g * .4;
      SEATS.forEach((n, i) => { const x = (i % c) * g + g / 2, y = Math.floor(i / c) * g + g / 2, odd = n % 2, G = svg('g', {class: 'seat' + (i === pl ? ' on' : '')}); G.append(svg('circle', {cx: x, cy: y, r: R, class: odd ? 'hol' : 'sol'})); if (odd) G.append(svg('path', {d: `M${x},${y - R}a${R},${R} 0 0 1 0,${2 * R}z`, class: 'hot'})); G.append(svg('text', {x, y: y + 6, 'text-anchor': 'middle', class: odd ? 'num' : 'num in'}, odd ? '' : n * 1.5)); G.onpointerenter = G.onclick = () => { if (pl !== i) { pl = i; F.go(); } }; s.append(G); });
      const n = SEATS[pl];
      say(`A bill passed this month gives every State 50% more seats. ${PLN[pl]} has ${n}, so it would get ${n * 1.5}${n % 2 ? '. There is no such thing as half a seat. ' : '. '}`, link('Why nobody can follow this rule', 'docs/cases/half-a-seat/'));
      s.onpointermove = null;
    },
    (s, W, H) => {
      const X = m => m / 300 * W, bar = (T, y, f) => { let x = 0; T.forEach((t, i) => { if (x >= 300) return; const e = Math.min(300, x + t); s.append(svg('rect', {x: X(x), y, width: Math.max(0, X(e) - X(x) - 2), height: H * .24, class: f(i, t)})); if (X(t) > 34) s.append(svg('text', {x: X(x) + 8, y: y + H * .12 + 5, class: 'num in'}, t % 12 ? `${(t / 12).toFixed(1)}y` : `${t / 12}y`)); x += t; }); }, w = [fall], m = [fall, 60 - fall];
      for (let i = 0; i < 14; i++) w.push(60 - w[w.length - 1]);
      for (let i = 0; i < 6; i++) m.push(60);
      s.append(svg('text', {x: 0, y: 20}, 'What the bill says'), svg('text', {x: 0, y: H * .5 + 14}, 'What it must mean'));
      bar(w, 32, i => i ? 'hot' : 'sol'); bar(m, H * .5 + 26, (i, t) => i === 0 ? 'sol' : t === 60 ? 'ok' : 'dim');
      say(`Under the “one nation, one election” bill, suppose one Lok Sabha is dissolved after ${fall % 12 ? (fall / 12).toFixed(1) : fall / 12} years. Read literally, the bill never lets any later one have a full five years. `, link('Why this happens', 'docs/cases/five-years/'));
      s.onpointermove = e => { fall = Math.max(6, Math.min(54, Math.round((e.clientX - s.getBoundingClientRect().left) / W * 60))); F.go(); };
    },
  ];
  const F = fig($('ffig'), (s, W, H) => D[k](s, W, H));
  tabs($('ftry'), ['A pay rise that leaves you poorer', 'Half a seat in Parliament', 'A Parliament that never gets its five years'], i => { k = i; F.go(); });
}

/* ---------------------------------------------------------------- how long it has been broken */
export async function broken() {
  const G = await get('broken.json'), Y0 = 1947, Y1 = 2027, yr = d => +d.slice(0, 4) + (+d.slice(5, 7) - 1) / 12;
  let cur = null;
  const tell = (g, r) => { const s = $('bsay'), b = el('b', '', r.t); s.replaceChildren(b, `. ${r.w}${r.w.endsWith('.') ? '' : '.'} `); if (r.u) { const a = el('a', '', 'See it'); a.href = up + r.u; s.append(a); } };
  const box = $('brk'), SP = 4.6, DOT = 11, per = w => Math.floor(w / DOT), old = r => r.s && r.s < '2025', need = w => G.reduce((h, g) => { const a = g.r.filter(old).length, b = g.r.length - a; return h + 26 + a * SP + (b ? 6 + Math.ceil(b / per(w)) * DOT : 0) + 18; }, 26);
  const fit = () => { const w = box.clientWidth, v = w < 760 ? Math.ceil(need(w)) + 'px' : ''; if (box.style.height !== v) box.style.height = v; };
  fit();
  addEventListener('resize', fit);
  const phone = (s, w, h) => {
    const X = y => (y - Y0) / (Y1 - Y0) * w, pick = (g, r) => { if (cur === r) return; cur = r; tell(g, r); F.go(); };
    let y = 24;
    for (let t = 1950; t <= 2010; t += 20) s.append(svg('line', {x1: X(t), x2: X(t), y1: 20, y2: h, class: 'hair'}), svg('text', {x: X(t), y: 13, class: 'tick', 'text-anchor': t === 1950 ? 'start' : 'middle'}, t));
    G.forEach(g => {
      s.append(svg('text', {x: 0, y: y + 16, class: 'gh'}, g.k), svg('text', {x: w, y: y + 16, class: 'gh', 'text-anchor': 'end'}, num(g.n)));
      y += 26;
      const a = g.r.filter(old), b = g.r.filter(r => !old(r)), c = `fill:var(--${g.c})`, top = y;
      a.forEach((r, i) => { const th = Math.min(SP - .9, Math.max(1.5, Math.log2(r.n + 1) * .8)); s.append(svg('rect', {x: X(yr(r.s)), y: y + i * SP, width: Math.max(2, w - X(yr(r.s))), height: th, class: 'bk' + (cur === r ? ' on' : ''), style: c})); });
      y += a.length * SP;
      if (a.length) { const e = svg('rect', {x: 0, y: top, width: w, height: a.length * SP, class: 'grab'}); e.onclick = v => pick(g, a[Math.max(0, Math.min(a.length - 1, Math.floor((v.clientY - s.getBoundingClientRect().top - top) / SP)))]); s.append(e); }
      if (b.length) {
        y += 6;
        const t2 = y, n = per(w);
        b.forEach((r, i) => s.append(svg('circle', {cx: (i % n) * DOT + 5, cy: y + Math.floor(i / n) * DOT + 4, r: 3.8, class: 'bk' + (cur === r ? ' on' : ''), style: c})));
        y += Math.ceil(b.length / n) * DOT;
        const e = svg('rect', {x: 0, y: t2 - 4, width: w, height: y - t2 + 6, class: 'grab'});
        e.onclick = v => { const q = s.getBoundingClientRect(), i = Math.max(0, Math.min(Math.ceil(b.length / n) - 1, Math.floor((v.clientY - q.top - t2) / DOT))) * n + Math.floor((v.clientX - q.left) / DOT); pick(g, b[Math.max(0, Math.min(b.length - 1, i))]); };
        s.append(e);
      }
      y += 18;
      s.append(svg('line', {x1: 0, x2: w, y1: y - 9, y2: y - 9, class: 'hair'}));
    });
  };
  const F = fig($('brk'), (s, w, h) => {
    if (w < 760) return phone(s, w, h);
    const sm = w < 760, l = sm ? 0 : 250, rr = sm ? 46 : 70, X = y => l + (y - Y0) / (Y1 - Y0) * (w - l - rr);
    let y = 30;
    const total = G.reduce((n, g) => n + g.r.length, 0), room = h - 30 - G.length * (sm ? 50 : 34), step = room / total;
    for (let t = 1950; t <= 2020; t += sm ? 20 : 10) s.append(svg('line', {x1: X(t), x2: X(t), y1: 22, y2: h, class: 'hair'}), svg('text', {x: X(t), y: 14, class: 'tick', 'text-anchor': t === 1950 && sm ? 'start' : 'middle'}, t));
    G.forEach(g => {
      const top = y + (sm ? 24 : 8);
      s.append(svg('text', {x: 0, y: sm ? y + 14 : top + 11, class: 'gh'}, g.k), svg('text', {x: w, y: sm ? y + 14 : top + 11, class: 'gh', 'text-anchor': 'end'}, num(g.n)));
      if (!sm) { const words = g.d.split(' '); let ln = '', ly = top + 30; words.forEach(q => { if ((ln + q).length > 32) { s.append(svg('text', {x: 0, y: ly, class: 'tick'}, ln)); ln = ''; ly += 16; } ln += q + ' '; }); s.append(svg('text', {x: 0, y: ly, class: 'tick'}, ln)); }
      g.r.forEach((r, i) => {
        const yy = top + (i + .5) * step, x = r.s ? X(yr(r.s)) : X(2026), th = Math.min(step - .8, Math.max(1.4, Math.log2(r.n + 1) * .9)), on = cur === r;
        const e = r.s ? svg('rect', {x, y: yy - th / 2, width: Math.max(2, X(2026.9) - x), height: th, class: 'bk' + (on ? ' on' : ''), style: `fill:var(--${g.c})`}) : svg('circle', {cx: X(2026.4), cy: yy, r: Math.min(3.2, step / 2), class: 'bk' + (on ? ' on' : ''), style: `fill:var(--${g.c})`}), hit = svg('rect', {x: r.s ? Math.max(l, x - 12) : X(2016), y: yy - step / 2, width: w - rr - (r.s ? Math.max(l, x - 12) : X(2016)) + 8, height: step, class: 'grab'});
        hit.onpointerenter = hit.onclick = () => { if (cur === r) return; cur = r; tell(g, r); F.go(); };
        s.append(e, hit);
      });
      y = top + Math.max(g.r.length * step, sm ? 4 : 44) + (sm ? 22 : 22);
      s.append(svg('line', {x1: 0, x2: w, y1: y - 8, y2: y - 8, class: 'hair'}));
    });
  });
  cur = G[0].r[0];
  tell(G[0], cur);
  F.go();
}

/* ---------------------------------------------------------------- big laws and small */
let ST = null;
const stat = async () => ST ??= await get('statutes.json');
export async function size() {
  const D = await stat(), A = D.acts.filter(a => a.w > 60), Q = 5, S = [...A].sort((a, b) => a.w - b.w), q = Array.from({length: Q}, (_, i) => S.slice(Math.floor(i * S.length / Q), Math.floor((i + 1) * S.length / Q))).map(g => ({lo: g[0].w, hi: g[g.length - 1].w, any: g.filter(a => a.e).length / g.length, per: 1000 * g.reduce((s, a) => s + a.e, 0) / g.reduce((s, a) => s + a.w, 0)}));
  let cur = A.find(a => /Companies Act, 2013/.test(a.t)) || A[0];
  const tell = () => { $('zsay').replaceChildren(el('b', '', cur.t), `: ${num(cur.w)} words, ${cur.e ? `${cur.e} section${cur.e > 1 ? 's' : ''} out of date or broken` : 'nothing found'}.`); };
  const F = fig($('size'), (s, w, h) => {
    const sm = w < 700, m = {l: sm ? 24 : 34, r: 8, t: 92, b: 40}, lx = Math.log10, X = v => m.l + (lx(v) - lx(60)) / (lx(210000) - lx(60)) * (w - m.l - m.r), Y = e => h - m.b - Math.log2(e + 1) / Math.log2(180) * (h - m.t - m.b);
    [0, 1, 3, 10, 30, 100].forEach(e => s.append(svg('line', {x1: m.l, x2: w, y1: Y(e), y2: Y(e), class: 'hair'}), svg('text', {x: 0, y: Y(e) + 4, class: 'tick'}, e)));
    [100, 1000, 10000, 100000].forEach(v => s.append(svg('text', {x: X(v), y: h - 20, class: 'tick', 'text-anchor': 'middle'}, num(v))));
    s.append(svg('text', {x: w, y: h - 3, class: 'tick', 'text-anchor': 'end'}, 'words in the Act'), svg('text', {x: 0, y: m.t - 12, class: 'tick'}, 'sections with a problem'));
    q.forEach((b, i) => { const x0 = X(Math.max(60, b.lo)), x1 = X(b.hi), c = (x0 + x1) / 2; if (i) s.append(svg('line', {x1: x0, x2: x0, y1: 0, y2: h - m.b, class: 'hair'})); if (sm && i > 0 && i < 4) return; const t = (y, v, cl) => s.append(svg('text', {x: c, y, 'text-anchor': 'middle', class: cl}, v)); t(sm ? 18 : 22, `${Math.round(b.any * 100)}%`, sm ? 'bn sm' : 'bn'); t(sm ? 52 : 56, b.per.toFixed(2), sm ? 'bn sm r' : 'bn r'); });
    if (!sm) s.append(svg('text', {x: 0, y: 20, class: 'tick'}, 'have a problem'), svg('text', {x: 0, y: 54, class: 'tick'}, 'problems per 1,000 words'));
    A.forEach(a => { const j = ((a.w * 7919) % 100) / 100 - .5, c = svg('circle', {cx: X(a.w), cy: Y(a.e) + (a.e ? 0 : j * 9), r: a === cur ? 6 : sm ? 2.2 : 3, class: 'act7' + (a.e ? ' bad' : '') + (a === cur ? ' on' : '')}); s.append(c); });
    s.onpointermove = s.onclick = e => { const r = s.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let b = null, d = 400; A.forEach(a => { const k = (X(a.w) - x) ** 2 + (Y(a.e) - y) ** 2; if (k < d) { d = k; b = a; } }); if (b && b !== cur) { cur = b; tell(); F.go(); } };
  });
  tell();
}

/* ---------------------------------------------------------------- the price of a crime */
export async function fines() {
  const D = await stat(), A = D.acts, R = D.fines.map(([i, sec, v, q]) => ({a: A[i], sec, v, q})), short = v => v >= 1e7 ? `₹${v / 1e7} crore` : v >= 1e5 ? `₹${v / 1e5} lakh` : `₹${num(v)}`;
  let cur = R.find(r => /Cruelty to Animals/.test(r.a.t) && r.v === 50) || R[0];
  const tell = () => { $('nsay').replaceChildren(el('b', '', short(cur.v)), ` in section ${cur.sec.toUpperCase()} of ${cur.a.t.replace(/^The /, 'the ')}${cur.q ? `, for ${cur.q}` : ''}.`); };
  const F = fig($('fines'), (s, w, h) => {
    const sm = w < 700, m = {l: sm ? 58 : 84, r: 10, t: 10, b: 26}, X = y => m.l + (y - 1838) / 187 * (w - m.l - m.r), Y = v => h - m.b - (Math.log10(v) - .5) / 8.7 * (h - m.t - m.b);
    [10, 100, 1000, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9].forEach(v => s.append(svg('line', {x1: m.l, x2: w, y1: Y(v), y2: Y(v), class: 'hair'}), svg('text', {x: 0, y: Y(v) + 4, class: 'tick'}, short(v))));
    for (let y = 1850; y <= 2000; y += 50) s.append(svg('text', {x: X(y), y: h - 5, class: 'tick', 'text-anchor': 'middle'}, y));
    R.forEach((r, i) => { const j = ((i * 7919) % 100) / 100 - .5; s.append(svg('circle', {cx: X(r.a.y + j * .9), cy: Y(r.v) + (((i * 104729) % 89) / 89 - .5) * 8, r: r === cur ? 7 : sm ? 2.2 : 3.2, class: 'fn7' + (r.v <= 100 ? ' low' : '') + (r === cur ? ' on' : '')})); });
    if (!sm) [['Cruelty to Animals', 50, 'beating an animal'], ['Hindu Marriage Act', 25, 'not registering a Hindu marriage']].forEach(([n, v, t]) => { const r = R.find(x => x.a.t.includes(n) && x.v === v); if (r) s.append(svg('text', {x: X(r.a.y) + 12, y: Y(v) + (v === 25 ? 24 : -6), class: 'lab'}, t)); });
    s.onpointermove = s.onclick = e => { const r = s.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let b = null, d = 400; R.forEach(a => { const k = (X(a.a.y) - x) ** 2 + (Y(a.v) - y) ** 2; if (k < d) { d = k; b = a; } }); if (b && b !== cur) { cur = b; tell(); F.go(); } };
  });
  tell();
}

/* ---------------------------------------------------------------- the voice of the law */
export async function voice() {
  const D = await stat(), A = D.acts.filter(a => a.w > 300), V = D.voice, ix = k => V.indexOf(k), box = $('voice');
  const at = (y, f) => { const g = A.filter(a => Math.abs(a.y - y) <= 12); const w = g.reduce((s, a) => s + a.w, 0); return g.length < 6 ? null : f(g, w); }, rate = k => (g, w) => 1000 * g.reduce((s, a) => s + a.v[ix(k)], 0) / w;
  const P = [['More is left for officials to decide', 'How often laws say “as may be prescribed”, which means an official will fill in the details later. Per 1,000 words', [[rate('prescribed'), 'e1', '']]], ['More rules override other rules', 'How often laws say “notwithstanding”, which means “this rule wins”. Per 1,000 words', [[rate('notwith'), 'e2', '']]], ['Laws still say “he”, hardly ever “she”', 'How often each word is used. Per 1,000 words', [[rate('he'), 'k', 'he'], [rate('she'), 'e5', 'she']]], ['Sections are almost twice as long', 'Average number of words in a section', [[(g, w) => w / g.reduce((s, a) => s + a.s, 0), 'k', '']]]];
  P.forEach(([t, d, L]) => {
    const f = el('figure'), b = el('div', 'fig vo');
    f.append(el('h3', '', t), el('p', 'k', d), b);
    box.append(f);
    const S = L.map(([fn, c, n]) => [Array.from({length: 33}, (_, i) => 1860 + i * 5).map(y => [y, at(y, fn)]).filter(p => p[1] != null), c, n]), top = Math.max(...S.flatMap(s => s[0].map(p => p[1])));
    let hy = null;
    const F = fig(b, (s, w, h) => {
      const X = y => (y - 1860) / 160 * (w - 44), Y = v => h - 24 - v / top * (h - 50), fm = v => top > 20 ? Math.round(v) : v.toFixed(1);
      s.append(svg('line', {x1: 0, x2: w, y1: h - 24, y2: h - 24, class: 'hair'}));
      [1860, 1947, 2020].forEach(y => s.append(svg('text', {x: X(y), y: h - 6, class: 'tick', 'text-anchor': y === 1860 ? 'start' : 'middle'}, y)));
      s.append(svg('line', {x1: X(1947), x2: X(1947), y1: 10, y2: h - 24, class: 'hair'}));
      S.forEach(([p, c, n]) => { s.append(svg('polyline', {points: p.map(q => `${X(q[0]).toFixed(1)},${Y(q[1]).toFixed(1)}`).join(' '), class: 'vl', style: `stroke:var(--${c})`})); const e = p[p.length - 1], o = p[0]; s.append(svg('circle', {cx: X(e[0]), cy: Y(e[1]), r: 4, style: `fill:var(--${c})`}), svg('text', {x: X(e[0]) + 9, y: Y(e[1]) + 5, class: 'vn'}, fm(e[1])), svg('text', {x: X(o[0]), y: Math.min(...p.slice(0, n ? 5 : 4).map(q => Y(q[1]))) - 9, class: 'vn'}, `${n ? n + ' ' : ''}${fm(o[1])}`)); if (hy) { const q = p.reduce((a, b) => Math.abs(b[0] - hy) < Math.abs(a[0] - hy) ? b : a); if (q !== e && q !== o) s.append(svg('circle', {cx: X(q[0]), cy: Y(q[1]), r: 4, style: `fill:var(--${c})`}), svg('text', {x: X(q[0]), y: Y(q[1]) - 11, class: 'vn', 'text-anchor': 'middle'}, fm(q[1]))); } });
      s.onpointermove = e => { hy = 1860 + (e.clientX - s.getBoundingClientRect().left) / (w - 44) * 160; F.go(); };
      s.onpointerleave = () => { hy = null; F.go(); };
    });
  });
}
