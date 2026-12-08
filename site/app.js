{
const $ = i => document.getElementById(i), DAY = 864e5, T0 = Date.UTC(1950, 0, 26), T1 = Date.UTC(2026, 4, 1);
const ERAS = [['1949', 'as adopted', '--k'], ['1951–74', 'Amendments 1 to 36', '--e1'], ['1975–77', 'the Emergency, 37 to 42', '--e2'],
  ['1977–79', 'the repair, 43 and 44', '--e3'], ['1980–99', '45 to 79', '--e4'], ['2000–23', '80 to 106', '--e5'], ['Other', 'orders, ordinary Acts, the print', '--e6']];
const era = s => typeof s !== 'number' ? 6 : s <= 36 ? 1 : s <= 42 ? 2 : s <= 44 ? 3 : s <= 79 ? 4 : 5;
const ms = d => Date.UTC(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10));
const date = (t, month = 'long') => new Date(t).toLocaleDateString('en-GB', {day: 'numeric', month, year: 'numeric', timeZone: 'UTC'});
const ord = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
let D, A, now = T1, cur = 0, slots = [], geo = {}, C = [], raf = 0, timer = 0;
const who = s => typeof s === 'number' ? `${ord(s)} Amendment${D.acts[s] ? ', ' + D.acts[s] : ''}` : s === 'PRINT' ? 'Today’s print' : s === 'COURT' ? 'A court' : s;

/* ---- replay: a text is a list of [source, words]; source 0 is 1949, k+1 is edit k ---- */
function splice(runs, pos, len, src, txt) {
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
function textOn(a, t) {
  let r = a.a ? [[0, a.a]] : null;
  a.o.forEach((o, k) => {
    if (a.d[k] > t) return;
    r = o[3] === 'omit' ? null : o[3] === 'create' ? [[k + 1, o[6]]] : splice(r || [], o[4], o[5], k + 1, o[6]);
  });
  return r;
}
const srcEra = (a, s) => s ? era(a.o[s - 1][0]) : 0;

/* ---- the cloth: one continuous line of text, wrapped; each article keeps its place ---- */
function layout() {
  const c = $('cloth'), W = c.clientWidth, dpr = Math.min(2, devicePixelRatio || 1);
  const H = W < 600 ? 400 : Math.min(440, Math.max(280, innerHeight - 390)), rh = W < 600 ? 5 : 7, rows = Math.floor(H / rh);
  const per = A.reduce((s, a) => s + a.max, 0) / (W * rows - A.length * 2.2);
  let x = 0, y = 0;
  slots = A.map(a => {
    const w = Math.max(1, a.max / per), s = {x, y, w};
    x += w + 2;
    while (x >= W) { x -= W; y++; }
    return s;
  });
  geo = {...geo, W, rh, per, dpr, rows: y + 1};
  c.style.height = geo.rows * rh + 'px';
  c.width = W * dpr;
  c.height = geo.rows * rh * dpr;
}
function each(s, from, len, f) {
  let x = s.x + from, y = s.y;
  while (x >= geo.W) { x -= geo.W; y++; }
  while (len > 0) { const n = Math.min(len, geo.W - x); f(x, y * geo.rh, n); len -= n; x = 0; y++; }
}
function weave() {
  const g = $('cloth').getContext('2d');
  g.setTransform(geo.dpr, 0, 0, geo.dpr, 0, 0);
  g.clearRect(0, 0, geo.W, geo.rows * geo.rh);
  A.forEach((a, i) => {
    let p = 0;
    for (const [src, w] of textOn(a, now) || []) {
      g.fillStyle = C[srcEra(a, src)];
      each(slots[i], p / geo.per, w.length / geo.per, (x, y, n) => g.fillRect(x, y + 1, Math.max(n, .7), geo.rh - 2));
      p += w.length;
    }
  });
  g.strokeStyle = C[7];
  g.lineWidth = 2;
  each(slots[cur], 0, slots[cur].w, (x, y, n) => g.strokeRect(x - 1, y, n + 2, geo.rh));
}
function hit(e) {
  const b = $('cloth').getBoundingClientRect(), q = Math.floor((e.clientY - b.top) / geo.rh) * geo.W + e.clientX - b.left;
  let lo = 0, hi = slots.length - 1;
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (slots[m].y * geo.W + slots[m].x <= q) lo = m; else hi = m - 1; }
  return lo;
}

/* ---- the timeline: how much each day changed ---- */
function strip() {
  const c = $('strip'), W = c.clientWidth, H = 68, g = c.getContext('2d');
  c.width = W * geo.dpr;
  c.height = H * geo.dpr;
  g.scale(geo.dpr, geo.dpr);
  geo.X = t => (t - T0) / (T1 - T0) * (W - 16) + 8;
  const m = {};
  A.forEach(a => a.o.forEach((o, k) => { const q = a.d[k] + '|' + era(o[0]); m[q] = (m[q] || 0) + o[6].length + o[5]; }));
  const top = Math.sqrt(Math.max(...Object.values(m)));
  g.fillStyle = C[8];
  g.fillRect(0, H - 1, W, 1);
  for (const [q, n] of Object.entries(m).sort((a, b) => b[1] - a[1])) {
    const [t, e] = q.split('|'), h = Math.max(4, Math.sqrt(n) / top * (H - 4));
    g.fillStyle = C[e];
    g.fillRect(geo.X(+t) - 1.5, H - 1 - h, 3, h);
  }
  document.querySelectorAll('.yrs').forEach(n => n.remove());
  for (let y = 1950; y <= 2020; y += W < 600 ? 20 : 10) {
    const s = el('span', 'yrs', y);
    s.style.left = Math.max(16, geo.X(Date.UTC(y, 0, 1))) + 'px';
    $('time').append(s);
  }
}

/* ---- the reader ---- */
function read() {
  const a = A[cur], r = textOn(a, now), L = $('law'), H = $('hist'), N = $('notes');
  $('title').textContent = a.id === 'PREAMBLE' ? 'Preamble' : `${a.id}. ${a.t}`;
  $('art').value = a.id;
  L.textContent = H.textContent = N.textContent = '';
  if (!r) L.append(el('span', 'gone', !a.a && !a.o.length ? 'Enacted, but never brought into force.' : a.a || a.d.some(d => d <= now) ? 'Not in the Constitution on this day.' : `Not yet. It arrives on ${date(Math.min(...a.d))}.`));
  for (const [s, w] of r || []) {
    if (!s) { L.append(w); continue; }
    const u = el('u', '', w), o = a.o[s - 1];
    u.style.setProperty('--c', `var(${ERAS[era(o[0])][2]})`);
    u.title = `${who(o[0])}${o[1] ? ', s. ' + o[1] : ''}, in force ${date(a.d[s - 1])}`;
    L.append(u);
  }
  const last = a.d.filter(d => d <= now).reduce((x, y) => Math.max(x, y), 0);
  const row = (t, label, sub, e, cls) => {
    const li = el('li', cls), b = el('button'), s = el('span', 'src'), i = el('i');
    i.style.background = `var(${ERAS[e][2]})`;
    s.append(i, label);
    if (sub) s.append(el('small', '', sub));
    b.append(el('span', '', date(t, 'short')), s);
    b.onclick = () => { halt(); go(t); };
    li.append(b);
    H.append(li);
  };
  if (a.a) row(T0, 'As adopted', '', 0, last ? '' : 'on');
  const seen = new Set();
  a.o.forEach((o, k) => {
    const q = o[0] + '|' + a.d[k];
    if (seen.has(q)) return;
    seen.add(q);
    const all = a.o.filter((p, j) => p[0] === o[0] && a.d[j] === a.d[k]);
    const add = all.reduce((s, p) => s + p[6].trim().split(/\s+/).filter(Boolean).length, 0);
    const verb = all.some(p => p[3] === 'create') ? `inserts the article, ${add} words` : all.some(p => p[3] === 'omit') ? 'omits the article'
      : `${all.length} change${all.length > 1 ? 's' : ''}, ${add ? add + ' words in' : 'words taken out'}`;
    row(a.d[k], who(o[0]), verb + (o[7] ? `; deemed in force from ${date(ms(o[7]))}` : ''), era(o[0]), a.d[k] === last ? 'on' : a.d[k] > now ? 'off' : '');
  });
  if (!a.o.length) H.append(el('li', 'none', a.a ? 'Never amended.' : 'Never in force.'));
  if (a.n.length) { N.append(el('h3', '', 'Notes')); a.n.forEach(n => N.append(el('p', '', n))); }
}
function status() {
  let best = null;
  A.forEach(a => a.o.forEach((o, k) => {
    if (a.d[k] <= now && o[0] !== 'PRINT' && (!best || a.d[k] > best[1] || a.d[k] === best[1] && typeof o[0] === 'number')) best = [o[0], a.d[k]];
  }));
  $('when').textContent = date(now);
  $('what').textContent = now >= T1 ? 'the official edition' : best ? `last change: ${who(best[0])}` : 'as adopted';
}
/* #359 is an article today; #359@1975-06-26 is the article on that day */
const link = () => history.replaceState(null, '', '#' + A[cur].id + (now < T1 ? '@' + new Date(now).toISOString().slice(0, 10) : ''));
function go(t) {
  now = Math.max(T0, Math.min(T1, t));
  $('t').value = Math.round((now - T0) / DAY);
  $('hand').style.left = geo.X(now) - 1 + 'px';
  cancelAnimationFrame(raf);
  raf = requestAnimationFrame(() => { status(); weave(); read(); if (!timer) link(); });
}
function open(i, quiet) {
  cur = (i + A.length) % A.length;
  if (!quiet) link();
  weave();
  read();
}
const halt = () => { clearInterval(timer); timer = 0; $('play').textContent = 'Play'; };
function colours() {
  const p = document.body.appendChild(el('span'));
  C = [...ERAS.map(e => e[2]), '--ink', '--line'].map(v => { p.style.color = `var(${v})`; return getComputedStyle(p).color; });
  p.remove();
}

/* ---- findings, references ---- */
/* word-level longest common subsequence: [[words, isCommon], ...] for each side */
function diff(a, b) {
  const x = a.split(' '), y = b.split(' '), m = Array.from({length: x.length + 1}, () => new Uint16Array(y.length + 1));
  for (let i = x.length - 1; i >= 0; i--) for (let j = y.length - 1; j >= 0; j--) m[i][j] = x[i] === y[j] ? m[i + 1][j + 1] + 1 : Math.max(m[i + 1][j], m[i][j + 1]);
  const L = [], R = [], put = (o, w, same) => { const z = o[o.length - 1]; if (z && z[1] === same) z[0] += ' ' + w; else o.push([w, same]); };
  let i = 0, j = 0;
  while (i < x.length || j < y.length) {
    if (i < x.length && j < y.length && x[i] === y[j]) { put(L, x[i++], true); put(R, y[j++], true); }
    else if (j >= y.length || i < x.length && m[i + 1][j] >= m[i][j + 1]) put(L, x[i++], false);
    else put(R, y[j++], false);
  }
  return [L, R];
}
function quote(cls, parts, plain) {
  const q = el('q', cls);
  parts.forEach(([w, same], k) => { if (k) q.append(' '); q.append(same || plain ? w : el('b', '', w)); });
  return q;
}
function below() {
  for (const f of D.findings) {
    const d = el('div', 'f'), h = el('div'), b = el('button'), L = el('div'), P = el('div'), plain = f.art === '370', [l, p] = diff(f.law, f.print);
    b.append(el('h3', '', f.head));
    b.onclick = () => { open(A.findIndex(a => a.id === f.art)); go(T1); $('reader').scrollIntoView(); };
    h.append(b, el('div', 'k', `Article ${f.art}, PDF page ${f.page}`));
    L.append(el('div', 'k', 'The law'), quote('l', l, plain));
    P.append(el('div', 'k', 'The 2026 edition'), quote('', p, plain));
    d.append(h, L, P, el('p', '', f.why));
    $('find').append(d);
  }
  $('good').textContent = D.refs.good;
  for (const r of D.refs.broken) {
    const tr = el('tr'), act = r.act || '';
    [r.from, '“' + (r.words.length > 60 ? r.words.slice(0, 57) + '…' : r.words) + '”', r.to + (r.clause ? `(${r.clause})` : ''), date(ms(r.since)),
      r.until ? date(ms(r.until)) : 'still', /^\d+$/.test(act) ? who(+act) : act === 'PRINT' ? 'the print of 2026' : act].forEach(x => tr.append(el('td', '', x)));
    $('refs').append(tr);
  }
}

/* ---- the two-step ---- */
function game() {
  const FE = ['The limit on amendment itself', 'Fundamental rights', 'Democracy', 'Federalism', 'Judicial review'], set = [1, 1, 1, 1, 1];
  const CASES = [['Golak Nath, 1967', [0, 1, 0, 0, 0]], ['Kesavananda, 1973, without the limit', [0, 1, 1, 1, 1]], ['Minerva Mills, 1980', [1, 1, 1, 1, 1]]];
  const run = () => {
    const S = $('steps'), add = x => S.append(el('li', '', x)), V = $('verdict');
    S.textContent = '';
    if (!set.some(Boolean)) {
      add('One amendment removes everything. Nothing was protected.');
      V.textContent = 'Nothing stands, and nothing was promised.';
    } else if (!set[0]) {
      add('The first amendment removes only the limit on amendment. Every protected feature is still there, so the courts let it pass.');
      add('The second removes everything else. No limit is left to test it against.');
      V.textContent = 'It falls, lawfully, in two steps.';
    } else {
      const names = v => FE.filter((_, i) => !!set[i] === v).join(', ').toLowerCase();
      add('An amendment that removes the limit is struck down, because the limit is protected.');
      if (set.includes(0)) add(`Not protected, so it can go: ${names(false)}.`);
      add(`However many amendments follow, these remain: ${names(true)}.`);
      V.textContent = 'It stands.';
    }
  };
  FE.forEach((f, i) => {
    const l = el('label'), c = el('input');
    c.type = 'checkbox';
    c.checked = true;
    c.id = 'f' + i;
    c.onchange = () => { set[i] = +c.checked; run(); };
    l.append(c, f);
    $('feat').append(l);
  });
  CASES.forEach(([n, v]) => {
    const b = el('button', '', n);
    b.onclick = () => { v.forEach((x, i) => { set[i] = x; $('f' + i).checked = !!x; }); run(); };
    $('cases').append(b);
  });
  CASES[1][1].forEach((x, i) => { set[i] = x; $('f' + i).checked = !!x; });
  run();
}

/* ---- start ---- */
fetch('data.json').then(r => r.json()).then(d => {
  D = d;
  A = d.arts;
  A.forEach(a => {
    a.d = a.o.map(o => ms(o[2]));
    a.max = Math.max(60, ...[T0, ...a.d].map(t => (textOn(a, t) || []).reduce((s, x) => s + x[1].length, 0)));
    const o = el('option');
    o.value = a.id;
    o.label = a.t;
    $('arts').append(o);
  });
  ERAS.forEach(e => {
    const s = el('span'), i = el('i');
    i.style.background = `var(${e[2]})`;
    s.append(i, `${e[0]}, ${e[1]}`);
    $('legend').append(s);
  });
  const pick = () => {
    const [id, day] = decodeURIComponent(location.hash.slice(1)).split('@'), i = A.findIndex(a => a.id === id);
    now = /^\d{4}-\d\d-\d\d$/.test(day || '') ? Math.max(T0, Math.min(T1, ms(day))) : T1;
    return i < 0 ? A.findIndex(a => a.id === '359') : i;
  };
  cur = pick();
  const t = $('t'), full = () => { colours(); layout(); strip(); go(now); };
  t.min = 0;
  t.max = Math.round((T1 - T0) / DAY);
  t.oninput = () => { halt(); go(T0 + t.value * DAY); };
  full();
  new ResizeObserver(() => { if ($('cloth').clientWidth !== geo.W) full(); }).observe($('clothbox'));
  matchMedia('(prefers-color-scheme:dark)').addEventListener('change', full);

  const c = $('cloth'), tip = $('tip');
  c.onmousemove = e => {
    const a = A[hit(e)], b = c.getBoundingClientRect();
    tip.textContent = a.id === 'PREAMBLE' ? 'Preamble' : `${a.id}. ${a.t}`;
    tip.hidden = false;
    tip.style.left = Math.max(0, Math.min(e.clientX - b.left + 12, b.width - tip.offsetWidth - 2)) + 'px';
    tip.style.top = e.clientY - b.top + 16 + 'px';
  };
  c.onmouseleave = () => { tip.hidden = true; };
  c.onclick = e => open(hit(e));
  $('prev').onclick = () => open(cur - 1);
  $('next').onclick = () => open(cur + 1);
  $('art').onchange = e => { const i = A.findIndex(a => a.id === e.target.value.trim().toUpperCase()); if (i >= 0) open(i); else e.target.value = A[cur].id; };
  addEventListener('hashchange', () => { open(pick(), true); go(now); $('reader').scrollIntoView(); });
  const stops = [...new Set(A.flatMap(a => a.d))].sort((x, y) => x - y);
  $('play').onclick = () => {
    if (timer) return halt();
    if (now >= T1) go(T0);
    $('play').textContent = 'Pause';
    timer = setInterval(() => { const n = stops.find(s => s > now); if (n) go(n); else halt(); }, 180);
  };
  below();
  game();
}).catch(e => { $('what').textContent = 'The data did not load. Open this page through a web server.'; console.error(e); });
}
