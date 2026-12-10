/* Small shared drawing kit. Colours come from the stylesheet, so both themes work. */
export const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
export const up = document.body.dataset.up;
export const get = f => fetch(up + f).then(r => r.json());
const NS = 'http://www.w3.org/2000/svg';
export const svg = (tag, at = {}, txt) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (txt != null) e.textContent = txt; return e; };
export const inr = n => { const [a, b] = Math.abs(n).toFixed(2).split('.'), h = a.slice(0, -3), t = a.slice(-3); return (n < 0 ? '−' : '') + '₹' + (h ? h.replace(/\B(?=(\d\d)+$)/g, ',') + ',' : '') + t + (b !== '00' ? '.' + b : ''); };
export const num = n => inr(n).replace('₹', '');

/** Redraw an svg at its real size whenever the box changes. */
export function fig(box, draw) {
  const s = svg('svg', {role: 'img'});
  box.append(s);
  const go = () => { const W = box.clientWidth, H = box.clientHeight; if (!W || !H) return; s.setAttribute('viewBox', `0 0 ${W} ${H}`); s.setAttribute('width', W); s.setAttribute('height', H); s.textContent = ''; draw(s, W, H); };
  new ResizeObserver(go).observe(box);
  go();
  return {s, go};
}
export const ERAS = [['1949', 'as adopted', '--k'], ['1951–74', 'Amendments 1 to 36', '--e1'], ['1975–77', 'the Emergency, 37 to 42', '--e2'], ['1977–79', 'the repair, 43 and 44', '--e3'], ['1980–99', '45 to 79', '--e4'], ['2000–23', '80 to 106', '--e5'], ['Other', 'orders, ordinary Acts, the print', '--e6']];
export const eraOf = s => typeof s !== 'number' ? 6 : s <= 36 ? 1 : s <= 42 ? 2 : s <= 44 ? 3 : s <= 79 ? 4 : 5;
export const colours = () => { const p = document.body.appendChild(el('span')), C = [...ERAS.map(e => e[2]), '--ink', '--line'].map(v => { p.style.color = `var(${v})`; return getComputedStyle(p).color; }); p.remove(); return C; };
export function legend(box) { ERAS.forEach(e => { const s = el('span'), i = el('i'); i.style.background = `var(${e[2]})`; s.append(i, `${e[0]}, ${e[1]}`); box.append(s); }); }

/* ---- tax year 2026-27, section 202(1): the same steps as Cases/TheRaise.lean, in rupees ---- */
const slab = y => [[4e5, 8e5, .05], [8e5, 12e5, .1], [12e5, 16e5, .15], [16e5, 20e5, .2], [20e5, 24e5, .25], [24e5, Infinity, .3]].reduce((s, [a, b, r]) => s + Math.max(0, Math.min(y, b) - a) * r, 0);
/* section 516: paise dropped, then to the nearest ten rupees, five going up */
export const round10 = n => { n = Math.floor(n + 1e-9); return n - n % 10 + (n % 10 >= 5 ? 10 : 0); };
/** The tax on a total income y: the income is rounded to ten rupees first and the tax after, as section 516 requires. */
export function tax(y) {
  const x = round10(y), table = slab(x), rebated = x <= 12e5 ? 0 : Math.min(table, x - 12e5), line = x > 2e7 ? [2e7, 6417000, .25] : x > 1e7 ? [1e7, 2838000, .15] : x > 5e6 ? [5e6, 1080000, .1] : null;
  const sur = line ? Math.min(rebated * (1 + line[2]), line[1] + x - line[0]) : rebated, cess = sur * .04, pay = round10(sur + cess);
  return {table, rebated, sur, cess, pay, kept: y - pay};
}

/* ---- small pictures for the case cards ---- */
const draw = {
  'the-raise': (s, W, H) => {
    const a = 1194500, b = 1280500, lo = 1194800, hi = 1205200, X = y => 8 + (y - a) / (b - a) * (W - 16), Y = k => H - 26 - (k - lo) / (hi - lo) * (H - 44);
    const P = [];
    for (let y = a; y <= b; y += 250) if (tax(y).kept > lo - 30000) P.push(`${X(y).toFixed(1)},${Math.min(H + 20, Y(tax(y).kept)).toFixed(1)}`);
    s.append(svg('rect', {x: X(12e5), y: 0, width: X(1273929) - X(12e5), height: H - 22, class: 'shade'}));
    s.append(svg('line', {x1: X(12e5), x2: X(1273929), y1: Y(12e5), y2: Y(12e5), class: 'dash'}), svg('polyline', {points: P.join(' '), class: 'ln2'}));
    s.append(svg('text', {x: Math.max(0, X(12e5) - 34), y: H - 5}, '₹12,00,000'), svg('text', {x: Math.min(W, X(1273929) + 34), y: H - 5, 'text-anchor': 'end'}, '₹12,73,929'), svg('text', {x: X(1237000), y: 20, 'text-anchor': 'middle'}, 'earn more, keep less'));
  },
  'half-a-seat': (s, W, H) => {
    const seats = [80, 48, 42, 40, 39, 29, 28, 26, 25, 25, 21, 20, 17, 14, 14, 13, 11, 10, 7, 5, 5, 4, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1], c = Math.ceil(Math.sqrt(36 * W / H)), g = Math.min(W / c, H / Math.ceil(36 / c));
    seats.forEach((n, i) => { const x = (i % c) * g + (W - c * g) / 2, y = Math.floor(i / c) * g + 2, odd = n % 2, r = g * .4; s.append(svg('circle', {cx: x + g / 2, cy: y + g / 2, r, class: odd ? 'hol' : 'sol'})); if (odd) s.append(svg('path', {d: `M${x + g / 2},${y + g / 2 - r}a${r},${r} 0 0 1 0,${2 * r}z`, class: 'hot'})); });
  },
  'five-years': (s, W, H) => {
    const T = [4, 1, 4, 1, 4, 1], u = (W - 10) / 15, h = (H - 46) / 2 - 8;
    let x = 0;
    T.forEach((t, i) => { s.append(svg('rect', {x: x * u + 5, y: 4, width: t * u - 3, height: h, class: i ? 'hot' : 'sol'})); x += t; });
    [4, 1, 5, 5].reduce((x, t, i) => (s.append(svg('rect', {x: x * u + 5, y: h + 34, width: Math.min(t, 15 - x) * u - 3, height: h, class: i < 2 ? 'sol' : 'ok'})), x + t), 0);
    s.append(svg('text', {x: 5, y: h + 20}, 'as written: 4, 1, 4, 1'), svg('text', {x: 5, y: H - 5}, 'as meant: 4, 1, 5, 5'));
  },
  'thirty-days': (s, W, H) => { const c = 15, g = Math.min(W / c, H / 6), x0 = (W - c * g) / 2; for (let i = 0; i < 90; i++) s.append(svg('rect', {x: x0 + (i % c) * g + 1, y: Math.floor(i / c) * g + 1, width: g - 3, height: g - 3, class: i % 30 === 29 ? 'hol' : 'hot'})); },
  'the-two-step': (s, W, H) => { const w = W / 3; [['', 5], ['', 4], ['', 0]].forEach(([, n], i) => { for (let k = 0; k < 5; k++) s.append(svg('rect', {x: i * w + 12, y: 8 + k * (H - 16) / 5, width: w - 30, height: (H - 16) / 5 - 5, class: k === 0 ? (i ? 'hol' : 'hot') : i < 2 ? 'sol' : 'hol'})); }); },
  'what-the-days-allowed': (s, W, H) => { const X = y => (y - 1950) / 76 * W, R = [[1950, 1979.5, 'hot'], [1975.6, 1979.5, 'hot'], [1977, 1979.5, 'hot'], [1950, 1979.5, 'sol'], [1951.5, 2026, 'ok'], [1979.5, 2026, 'ok']], h = H / R.length; R.forEach(([a, b, c], i) => s.append(svg('rect', {x: X(a), y: i * h + 3, width: X(b) - X(a), height: h - 7, class: c}))); },
  'who-holds-what': (s, W, H) => { const V = [345, 326, 199, 161, 130, 109, 74, 67, 62, 55], h = H / V.length; V.forEach((v, i) => s.append(svg('rect', {x: 0, y: i * h + 1, width: v / 345 * W, height: h - 3, class: i === 8 ? 'ok' : 'sol'}))); },
  '1129-tries': (s, W, H) => { const n = 1129, c = Math.ceil(Math.sqrt(n * W / H)), g = W / c; for (let i = 0; i < n; i++) s.append(svg('circle', {cx: (i % c) * g + g / 2, cy: Math.floor(i / c) * g + g / 2, r: g * .3, class: 'dim'})); },
  'the-old-codes': (s, W, H) => { const V = [539, 514, 349, 118, 108, 44, 30], h = H / V.length; V.forEach((v, i) => s.append(svg('rect', {x: 0, y: i * h + 1, width: v / 539 * W, height: h - 4, class: i < 2 || i === 3 ? 'hot' : 'sol'}))); },
  'verb': null,
};
export function minis() {
  document.querySelectorAll('[data-mini]').forEach(b => {
    const k = b.dataset.mini;
    if (k === 'verb') { b.classList.add('verb'); b.append('or the State Public Service ', el('b', '', 'Commission, as the case may be, shall be consulted'), ' (a) on all matters'); return; }
    if (draw[k]) fig(b, draw[k]);
  });
}

/* ---- the cloth: one continuous line of text, wrapped, each article in its place ---- */
export function splice(runs, pos, len, src, txt) {
  const out = [];
  let p = 0, put = false;
  const add = () => { if (!put && txt) out.push([src, txt]); put = true; };
  for (const [s, w] of runs) {
    const a = p, b = p + w.length;
    p = b;
    if (b <= pos) { out.push([s, w]); continue; }
    if (a < pos) out.push([s, w.slice(0, pos - a)]);
    add();
    if (b > pos + len) out.push([s, w.slice(Math.max(0, pos + len - a))]);
  }
  add();
  return out;
}
export const ms = d => Date.UTC(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10));
export function textOn(a, t) {
  let r = a.a ? [[0, a.a]] : null;
  a.o.forEach((o, k) => { if (a.d[k] <= t) r = o[3] === 'omit' ? null : o[3] === 'create' ? [[k + 1, o[6]]] : splice(r || [], o[4], o[5], k + 1, o[6]); });
  return r;
}
export function prepare(A) { const T0 = ms('1950-01-26'); A.forEach(a => { a.d = a.o.map(o => ms(o[2])); a.max = Math.max(60, ...[T0, ...a.d].map(t => (textOn(a, t) || []).reduce((s, x) => s + x[1].length, 0))); }); return A; }
export async function cloth(c, leg, date) {
  const A = prepare((await get('data.json')).arts), t = ms(date);
  if (leg) legend(leg);
  const go = () => {
    const W = c.clientWidth, dpr = Math.min(2, devicePixelRatio || 1), rh = W < 600 ? 5 : 7, rows = W < 600 ? 60 : 46, per = A.reduce((s, a) => s + a.max, 0) / (W * rows - A.length * 2.2), C = colours(), g = c.getContext('2d');
    if (!W) return;
    c.style.height = (rows + 1) * rh + 'px';
    c.width = W * dpr;
    c.height = (rows + 1) * rh * dpr;
    g.scale(dpr, dpr);
    let x = 0, y = 0;
    for (const a of A) {
      let px = x, py = y;
      for (const [s, w] of textOn(a, t) || []) {
        let n = w.length / per;
        g.fillStyle = C[s ? eraOf(a.o[s - 1][0]) : 0];
        while (n > 0) { const k = Math.min(n, W - px); g.fillRect(px, py * rh + 1, Math.max(k, .7), rh - 2); n -= k; px += k; if (px >= W - .01) { px = 0; py++; } }
      }
      x += Math.max(1, a.max / per) + 2;
      while (x >= W) { x -= W; y++; }
    }
  };
  go();
  new ResizeObserver(go).observe(c.parentElement);
  addEventListener('theme', go);
}
