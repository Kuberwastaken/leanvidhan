import {el, get, fig, svg, tax, inr, num, up, ERAS, legend} from './viz.js';
const $ = i => document.getElementById(i);
export const P = {};
const seg = (id, key, f, first) => { const b = [...$(id).children], on = x => { b.forEach(y => y.setAttribute('aria-pressed', y === x)); f(x.dataset[key]); }; b.forEach(x => { x.onclick = () => on(x); }); on(b.find(x => x.dataset[key] === first) || b[0]); };

/* ---------------------------------------------------------------- the raise */
P['the-raise'] = () => {
  const B = Object.fromEntries([[1200000, 1270588], [5000000, 5161194], [10000000, 10196946], [20000000, 20892800]].map(([l, e]) => [l, [l - Math.round((e - l) * .1), e + Math.round((e - l) * .22), e]]));
  const back = l => { let a = B[l][2], b = B[l][1] * 1.2, k = tax(l).kept; for (let i = 0; i < 60; i++) { const m = (a + b) / 2; if (tax(m).kept < k) a = m; else b = m; } return Math.floor(b); };
  let line = 1200000, f;
  const y = $('y'), draw = (s, W, H) => {
    const [a, b, e] = B[line], pts = [], N = 400;
    for (let i = 0; i <= N; i++) { const v = a + (b - a) * i / N; pts.push([v, tax(v).kept]); }
    [line, e].forEach(v => pts.push([v, tax(v).kept]));
    pts.sort((p, q) => p[0] - q[0]);
    const lo = Math.min(...pts.map(p => p[1])), hi = Math.max(...pts.map(p => p[1])), m = {l: W < 600 ? 8 : 96, r: 12, t: 26, b: 34}, X = v => m.l + (v - a) / (b - a) * (W - m.l - m.r), Y = k => H - m.b - (k - lo) / (hi - lo || 1) * (H - m.t - m.b), r = back(line);
    s.append(svg('rect', {x: X(line), y: m.t, width: X(r) - X(line), height: H - m.t - m.b, class: 'shade'}), svg('line', {x1: X(line), x2: X(r), y1: Y(tax(line).kept), y2: Y(tax(line).kept), class: 'dash'}));
    s.append(svg('text', {x: X(line), y: H - 10, 'text-anchor': 'middle'}, '₹' + num(line)), svg('text', {x: X(r), y: H - 10, 'text-anchor': W < 600 ? 'end' : 'middle'}, '₹' + num(r)));
    if (W >= 600) for (let i = 0; i <= 4; i++) { const k = lo + (hi - lo) * i / 4; s.append(svg('line', {x1: m.l, x2: W - m.r, y1: Y(k), y2: Y(k), class: 'grid'}), svg('text', {x: m.l - 8, y: Y(k) + 4, 'text-anchor': 'end'}, '₹' + num(Math.round(k / 100) * 100))); }
    s.append(svg('polyline', {points: pts.map(p => `${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(' '), class: 'ln2'}), svg('text', {x: m.l, y: 14}, 'What you keep, after tax and cess'), svg('text', {x: (X(line) + X(r)) / 2, y: m.t + 16, 'text-anchor': 'middle'}, W < 600 ? 'better to stop' : `better to stop at ₹${num(line)}`));
    const v = +y.value;
    s.append(svg('line', {x1: X(v), x2: X(v), y1: Y(tax(v).kept), y2: H - m.b, class: 'axis'}), svg('circle', {cx: X(v), cy: Y(tax(v).kept), r: 7, class: 'dot'}));
  };
  const say = () => {
    const v = +y.value, t = tax(v), k0 = tax(line).kept, d = t.kept - k0;
    $('yo').textContent = inr(v);
    $('b1').textContent = inr(Math.round(t.table)); $('b2').textContent = inr(Math.round(t.sur)); $('b3').textContent = inr(Math.round(t.pay)); $('b4').textContent = inr(Math.round(t.kept));
    $('say').textContent = v <= line ? `At or below ${inr(line)}. Every extra rupee up to the line is worth having.` : d < 0 ? `You earn ${inr(v - line)} more than ${inr(line)} and keep ${inr(Math.round(-d))} less.` : `You earn ${inr(v - line)} more than ${inr(line)} and keep ${inr(Math.round(d))} of it.`;
    f?.go();
  };
  f = fig($('curve'), draw);
  y.oninput = say;
  seg('lines', 'l', l => { line = +l; [y.min, y.max] = B[l]; y.step = Math.round((B[l][1] - B[l][0]) / 600); y.value = line + (B[l][2] - line) * .5; say(); }, '1200000');
};

/* ---------------------------------------------------------------- half a seat */
const PL = [['Uttar Pradesh', 80, 120], ['Maharashtra', 48, 72], ['West Bengal', 42, 63], ['Bihar', 40, 60], ['Tamil Nadu', 39, 59], ['Madhya Pradesh', 29, 43], ['Karnataka', 28, 42], ['Gujarat', 26, 39], ['Andhra Pradesh', 25, 38], ['Rajasthan', 25, 38], ['Odisha', 21, 31], ['Kerala', 20, 30], ['Telangana', 17, 26], ['Assam', 14, 21], ['Jharkhand', 14, 21], ['Punjab', 13, 20], ['Chhattisgarh', 11, 16], ['Haryana', 10, 15], ['Delhi', 7, 11], ['Uttarakhand', 5, 8], ['Jammu and Kashmir', 5, 7], ['Himachal Pradesh', 4, 6], ['Arunachal Pradesh', 2, 3], ['Goa', 2, 3], ['Manipur', 2, 3], ['Meghalaya', 2, 3], ['Tripura', 2, 3], ['Dadra and Nagar Haveli and Daman and Diu', 2, 2], ['Chandigarh', 1, 2], ['Mizoram', 1, 2], ['Nagaland', 1, 2], ['Puducherry', 1, 2], ['Sikkim', 1, 2], ['Andaman and Nicobar Islands', 1, 1], ['Ladakh', 1, 1], ['Lakshadweep', 1, 1]];
P['half-a-seat'] = () => {
  seg('rule', 'r', r => {
    const box = $('seats'), N = p => r === 'gov' ? p[2] : r === 'up' ? p[1] + Math.ceil(p[1] / 2) : p[1] + Math.floor(p[1] / 2);
    box.textContent = '';
    let t = 0;
    PL.forEach(p => {
      const n = N(p), d = el('div', p[1] % 2 ? 'odd' : ''), g = el('div', 'sqs'), h = p[1] * 1.5;
      t += n;
      for (let i = 0; i < Math.max(n, Math.ceil(h)); i++) g.append(el('i', i < p[1] ? '' : i < n ? (i + 1 > h ? 'n h' : 'n') : 'h'));
      d.append(el('b', '', p[0]), el('span', 'k', p[1] % 2 ? `${p[1]} needs ${h}, gets ${n}` : `${p[1]} to ${n}${n === h ? '' : `, not ${h}`}`), g);
      box.append(d);
    });
    $('tot').textContent = `${t} seats. ${PL.filter(p => 2 * N(p) === 3 * p[1]).length} of 36 obey the words.`;
  }, 'gov');
  const M = [['Andhra Pradesh', 38, 175], ['Bihar', 60, 243], ['Chhattisgarh', 16, 90], ['Jharkhand', 21, 81], ['Madhya Pradesh', 43, 230], ['Odisha', 31, 147], ['Punjab', 20, 117], ['Rajasthan', 38, 200], ['Tamil Nadu', 59, 234], ['Telangana', 26, 119], ['Uttar Pradesh', 120, 403], ['Uttarakhand', 8, 70]];
  M.forEach(([s, l, a]) => { const h = a * 1.5, d = el('div'), lo = Math.floor(h / l) * l, hi = lo + l; d.append(el('b', '', s), el('span', '', `Assembly ${a} becomes ${h % 1 ? `${Math.floor(h)} or ${Math.ceil(h)}` : h}`), el('span', 'k', `multiples of ${l}: ${lo}${hi <= 650 ? ` or ${hi}` : `, or ${hi}, above the new ceiling of 650`}`)); $('mult').append(d); });
  [['131st Bill, Lok Sabha, 17 April 2026', 298, 230, 543], ['132nd Bill, Lok Sabha, 1 December 2026', 363, 166, 543], ['132nd Bill, Rajya Sabha, 3 December 2026', 177, 65, 245]].forEach(([t, a, n, T]) => {
    const need = Math.ceil((a + n) * 2 / 3), d = el('div', a >= need ? 'ok' : 'no'), b = el('div', 'vb'), A = el('i', 'a'), X = el('i', 'x'), l = el('u');
    A.style.width = a / T * 100 + '%'; X.style.width = n / T * 100 + '%'; l.style.left = need / T * 100 + '%';
    b.append(A, X, l);
    d.append(el('b', '', t), b, el('span', '', `${a} for, ${n} against. ${need} needed. ${a >= need ? `Carried with ${a - need} to spare` : `Lost by ${need - a}`}.`));
    $('votes').append(d);
  });
};

/* ---------------------------------------------------------------- five years */
P['five-years'] = () => {
  const f = $('f'), go = () => {
    const m = +f.value, yr = x => { const a = Math.floor(x / 12), b = x % 12; return [a && `${a} year${a > 1 ? 's' : ''}`, b && `${b} month${b > 1 ? 's' : ''}`].filter(Boolean).join(' ') || '0'; };
    $('fo').textContent = yr(m);
    const lit = [m], mean = [m, 60 - m];
    while (lit.reduce((a, b) => a + b, 0) < 300) lit.push(60 - lit[lit.length - 1]);
    while (mean.reduce((a, b) => a + b, 0) < 300) mean.push(60);
    const box = $('terms');
    box.textContent = '';
    [['As written', lit, 'hot'], ['As meant', mean, 'ok']].forEach(([t, v, c]) => {
      const r = el('div', 'tr'), b = el('div', 'tb');
      let s = 0;
      v.forEach((x, i) => { const w = Math.min(x, 300 - s); if (w <= 0) return; const d = el('div', i === 0 ? 'first' : x === 60 ? 'ok' : c === 'hot' ? 'hot' : 'mid'); d.style.width = w / 3 + '%'; d.title = yr(x); if (w > 22) d.textContent = yr(x).replace(/ years?/, 'y').replace(/ months?/, 'm'); b.append(d); s += x; });
      r.append(el('b', '', t), b, el('span', 'k', c === 'hot' ? 'Twenty-five years, and no House with a full term' : 'Five years each from the next general election'));
      box.append(r);
    });
  };
  f.oninput = go;
  go();
};

/* ---------------------------------------------------------------- thirty days */
P['thirty-days'] = () => {
  const day = Array(90).fill(false), cal = $('cal'), B = day.map((_, i) => { const b = el('button', '', i + 1); b.onclick = () => { day[i] = !day[i]; draw(); }; cal.append(b); return b; });
  const draw = () => {
    let run = 0, hit = -1;
    day.forEach((d, i) => { run = d ? run + 1 : 0; if (run === 30 && hit < 0) hit = i; });
    B.forEach((b, i) => { b.className = day[i] ? 'in' : ''; b.setAttribute('aria-pressed', day[i]); if (i === hit + 1 && hit >= 0) b.classList.add('lost'); });
    const n = day.filter(Boolean).length;
    $('dv').textContent = hit >= 0 ? `${n} days in custody. Office is lost on day ${hit + 2}.` : `${n} of 90 days in custody. Still a Minister.`;
  };
  seg('pre', 'p', p => { day.forEach((_, i) => { day[i] = p === '29' ? i % 30 !== 29 : p === '30' ? i >= 20 && i < 50 : false; }); draw(); }, '29');
};

/* ---------------------------------------------------------------- the two-step */
P['the-two-step'] = () => {
  const FE = ['The limit on amendment itself', 'Fundamental rights', 'Democracy', 'Federalism', 'Judicial review'], set = [0, 1, 1, 1, 1], box = [];
  const run = () => {
    const S = $('steps'), add = x => S.append(el('li', '', x)), V = $('verdict2'), names = v => FE.filter((_, i) => !!set[i] === v).join(', ').toLowerCase();
    S.textContent = '';
    if (!set.some(Boolean)) { add('One amendment removes everything. Nothing was protected.'); V.textContent = 'Nothing stands, and nothing was promised.'; }
    else if (!set[0]) { add('The first amendment removes only the limit on amendment. Every protected feature is still there, so the courts let it pass.'); add('The second removes everything else. No limit is left to test it against.'); V.textContent = 'It falls, lawfully, in two steps.'; }
    else { add('An amendment that removes the limit is struck down, because the limit is protected.'); if (set.includes(0)) add(`Not protected, so it can go: ${names(false)}.`); add(`However many amendments follow, these remain: ${names(true)}.`); V.textContent = 'It stands.'; }
  };
  FE.forEach((f, i) => { const l = el('label'), c = el('input'); c.type = 'checkbox'; c.checked = !!set[i]; c.onchange = () => { set[i] = +c.checked; run(); }; box.push(c); l.append(c, f); $('feat').append(l); });
  [['Golak Nath, 1967', [0, 1, 0, 0, 0]], ['Kesavananda, 1973, without the limit', [0, 1, 1, 1, 1]], ['Minerva Mills, 1980', [1, 1, 1, 1, 1]]].forEach(([n, v]) => { const b = el('button', '', n); b.onclick = () => { v.forEach((x, i) => { set[i] = x; box[i].checked = !!x; }); run(); }; $('cases').append(b); });
  run();
};

/* ---------------------------------------------------------------- days */
P['what-the-days-allowed'] = () => {
  const R = [['The right to life could be suspended', [['1950-01-26', '1979-06-20']], '359', 'hot'], ['“Internal disturbance” was enough for an Emergency', [['1950-01-26', '1979-06-20'], ['1988-03-30', '1990-01-06']], '352', 'hot'], ['No court could question the declaration', [['1975-08-01', '1979-06-20']], '352', 'hot'],
    ['The Lok Sabha had a six-year term', [['1977-01-03', '1979-06-20']], '83', 'hot'], [innerWidth < 760 ? 'The Election Commission was only consulted' : 'The President need only consult the Election Commission', [['1977-01-03', '1979-06-20']], '103', 'hot'], ['Property was a fundamental right', [['1950-01-26', '1979-06-20']], '19', 'sol'],
    ['Restrictions on speech must be reasonable', [['1951-06-18', '2026-05-01']], '19', 'ok'], ['“Sovereignty and integrity” can limit speech', [['1963-10-05', '2026-05-01']], '19', 'sol'], ['Article 359 spares articles 20 and 21', [['1979-06-20', '2026-05-01']], '359', 'ok'], ['But in Punjab it spared only article 20', [['1988-03-30', '1990-01-06']], '359A', 'hot'], ['Punjab could be ruled from Delhi for five years', [['1991-03-12', '2026-05-01']], '356', 'sol']];
  const T = d => +d.slice(0, 4) + (+d.slice(5, 7) - 1) / 12 + +d.slice(8) / 365;
  fig($('gantt'), (s, W, H) => {
    const X = y => (y - 1950) / 76.4 * W, h = (H - 30) / R.length;
    for (let y = 1950; y <= 2020; y += W < 600 ? 20 : 10) s.append(svg('line', {x1: X(y), x2: X(y), y1: 0, y2: H - 24, class: 'grid'}), svg('text', {x: X(y), y: H - 6, 'text-anchor': y === 1950 ? 'start' : 'middle'}, y));
    R.forEach(([t, sp, a, c], i) => sp.forEach(([p, q]) => {
      const first = p === sp[0][0], g = svg('a', {href: `${up}law/${first ? a : '359A'}/#${p}`}), x = X(T(p)), w = Math.max(3, X(T(q)) - x), right = x > W * .55 && x + w < W - 10;
      g.append(svg('rect', {x, y: i * h + 18, width: w, height: h - 24, class: c}), svg('text', {x: Math.max(0, Math.min(x, W - t.length * 7.1)), y: i * h + 13}, first ? t : ''));
      g.append(svg('title', {}, `Article ${a}, ${p} to ${q}`));
      s.append(g);
    }));
  });
};

/* ---------------------------------------------------------------- who holds what */
P['who-holds-what'] = async () => {
  const D = await get('power.json'), box = $('pow'), list = $('plist');
  legend($('legend'));
  const W = {duty: 'must', ban: 'must not', power: 'may', right: 'rights', immunity: 'immunities'};
  seg('kind', 'k', k => {
    const rows = Object.entries(D).filter(([w]) => w !== 'Other' && w !== 'No one named').map(([w, r]) => [w, k ? r.filter(x => x[0] === k) : r]).filter(r => r[1].length).sort((a, b) => b[1].length - a[1].length).slice(0, 26), max = rows[0][1].length;
    box.textContent = list.textContent = '';
    rows.forEach(([w, r]) => {
      const d = el('button'), b = el('span', 'pb');
      ERAS.forEach((e, i) => { const n = r.filter(x => x[1] === i).length; if (n) { const s = el('i'); s.style.width = n / max * 100 + '%'; s.style.background = `var(${e[2]})`; s.title = `${n}: ${e[0]}`; b.append(s); } });
      d.append(el('span', 'pn', w), b, el('b', '', r.length));
      d.onclick = () => {
        [...box.children].forEach(x => x.setAttribute('aria-pressed', x === d));
        list.textContent = '';
        list.append(el('h2', '', /^(rights|imm)/.test(W[k]) ? `${w}: ${W[k]}` : `${w}${k ? ' ' + W[k] : ''}`));
        const u = el('ul');
        r.forEach(x => { const li = el('li'), i = el('i'), a = el('a', '', x[2]); i.style.background = `var(${ERAS[x[1]][2]})`; a.href = `${up}law/${x[2]}/`; li.append(i, a, ` ${x[3]}`); if (!k) li.append(el('span', 'k', ' ' + x[0])); u.append(li); });
        list.append(u);
      };
      box.append(d);
    });
  }, 'power');
};

/* ---------------------------------------------------------------- tries */
const barlist = (box, rows, f) => { const m = rows[0][1]; rows.forEach(([a, n, t]) => { const r = el('div'), b = el('i'); b.style.width = n / m * 100 + '%'; const w = el('span', 'bw'); w.append(b); r.append(f(a, t), w, el('b', '', n)); box.append(r); }); };
P['1129-tries'] = async () => {
  const [D, L] = await Promise.all([get('attempts.json'), get('law.json')]), B = D.bills, K = {law: 'ok', passed: 'ok', negatived: 'hot', pending: 'pend'};
  let side = 'p';
  const f = fig($('tries'), (s, W, H) => {
    const X = y => 14 + (y - 1952) / 75 * (W - 28), by = {};
    B.filter(b => b.g === (side === 'g')).sort((a, b) => (K[b.f] ? 1 : 0) - (K[a.f] ? 1 : 0)).forEach(b => (by[b.y] ??= []).push(b));
    const top = Math.max(...Object.values(by).map(v => v.length)), cw = Math.max(3, (W - 28) / 75 - 2), per = 1, g = cw / per, hh = Math.min(12, (H - 46) / Math.ceil(top / per));
    for (let y = 1960; y <= 2020; y += W < 600 ? 20 : 10) s.append(svg('text', {x: X(y), y: H - 4, 'text-anchor': 'middle'}, y));
    s.append(svg('line', {x1: 0, x2: W, y1: H - 22, y2: H - 22, class: 'axis'}));
    for (const y in by) by[y].forEach((b, i) => { const c = svg('rect', {x: X(+y) - cw / 2 + (i % per) * g, y: H - 25 - (Math.floor(i / per) + 1) * hh, width: g - 1, height: Math.max(1, hh - 1), class: K[b.f] || 'dim'}); c.append(svg('title', {}, `${b.t} (${b.f})`)); s.append(c); });
  });
  seg('side', 's', v => { side = v; const x = B.filter(b => b.g === (v === 'g')), n = x.filter(b => K[b.f] === 'ok').length; $('trysay').textContent = v === 'p' ? `${num(x.length)} bills. ${n ? n : 'None'} became law.` : `${x.length} bills. ${n} passed or became law.`; f.go(); }, 'p');
  const cnt = k => { const m = {}; B.filter(b => !b.g).forEach(b => b[k].forEach(a => { m[a] = (m[a] || 0) + 1; })); return Object.entries(m).sort((a, b) => b[1] - a[1]).slice(0, 14); };
  barlist($('most'), cnt('a'), a => { const l = el('a', '', `${a}. ${L.titles[a] || ''}`); l.href = `${up}law/${a}/`; return l; });
  barlist($('adds'), cnt('n'), a => el('span', '', `Article ${a}`));
};

/* ---------------------------------------------------------------- old codes */
P['the-old-codes'] = async () => {
  const D = await get('central.json'), A = D.acts, dead = new Set(), crim = new Set(), n = s => s.toLowerCase().replace(/[^a-z]+/g, ' ').replace(/\bthe /g, ' ').trim();
  for (const k in A) { const t = n(A[k][0].replace(/,?\s*\d{4}.*$/, '')); if (D.stale.some(s => s.act === t && s.year === A[k][1])) dead.add(k); if (/penal code|indian evidence|code of criminal procedure/.test(t) && !/amend|extension/.test(t) && A[k][1] < 1980) crim.add(k); }
  fig($('scatter'), (s, W, H) => {
    const m = {l: 44, r: 8, t: 22, b: 44}, X = y => m.l + (y - 1835) / 190 * (W - m.l - m.r), Y = y => H - m.b - (y - 1835) / 190 * (H - m.t - m.b);
    for (let y = 1850; y <= 2000; y += 50) s.append(svg('line', {x1: X(y), x2: X(y), y1: m.t, y2: H - m.b, class: 'grid'}), svg('line', {x1: m.l, x2: W - m.r, y1: Y(y), y2: Y(y), class: 'grid'}), svg('text', {x: X(y), y: H - 24, 'text-anchor': 'middle'}, y), svg('text', {x: m.l - 8, y: Y(y) + 4, 'text-anchor': 'end'}, y));
    s.append(svg('text', {x: 0, y: 13}, 'cites an Act of'), svg('text', {x: W, y: H - 4, 'text-anchor': 'end'}, 'an Act of this year'));
    const seed = (a, b) => { let h = 7; for (const c of a + b) h = h * 31 + c.charCodeAt(0) | 0; return ((h >>> 0) % 1000) / 1000 - .5; };
    const E = D.edges.map(([a, b, k]) => [a, b, k, crim.has(b) ? 2 : dead.has(b) ? 1 : 0]).filter(e => !crim.has(e[0])).sort((a, b) => a[3] - b[3]);
    E.forEach(([a, b, k, c]) => { const p = svg('circle', {cx: X(A[a][1] + seed(a, b) * 1.6), cy: Y(A[b][1] + seed(b, a) * 1.6), r: Math.min(7, 1.6 + Math.sqrt(k) * .9), class: 'sp ' + ['e', 'dk', 'hot'][c]}); p.append(svg('title', {}, `${A[a][0]} cites ${A[b][0]}`)); s.append(p); });
  });
  barlist($('dead'), D.stale.slice(0, 18).map(r => [r.act.replace(/\b\w/g, c => c.toUpperCase()).replace(/ (Of|And|In|To) /g, x => x.toLowerCase()) + `, ${r.year}`, r.sections, `${r.acts} Acts. Repealed by the ${r.by.replace(/^The /, '')}, s. ${r.by_sec}`]), (a, t) => { const d = el('span', '', a); d.append(el('small', 'k', t)); return d; });
};

if (document.body.classList.contains('case-page')) await P[location.pathname.replace(/\/(index\.html)?$/, '').split('/').pop()]?.();
