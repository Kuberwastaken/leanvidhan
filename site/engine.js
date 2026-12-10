/* The bill language, in the browser. The same grammar, errors, linter and tests as Leanvidhan/Lang, written again.
   tools/agree.mjs runs both on the real bills and fails if they differ. Lean is the one to trust. */

export const CELL = 1;

/* ---------- parsing ---------- */
class Bad extends Error { constructor(msg, at) { super(msg); this.at = at; } }

function tokens(src) {
  const out = [];
  let i = 0;
  while (i < src.length) {
    const c = src[i];
    if (/\s/.test(c)) { i++; continue; }
    if (src.startsWith('--', i)) { while (i < src.length && src[i] !== '\n') i++; continue; }
    if (src.startsWith('/-', i)) { const j = src.indexOf('-/', i); if (j < 0) throw new Bad('comment never closed', i); i = j + 2; continue; }
    if (c === '"') {
      let s = '', j = i + 1;
      for (;;) {
        if (j >= src.length) throw new Bad('a quotation is never closed', i);
        if (src[j] === '\\') {
          /* Lean's escapes: \n \t \r \\ \" \', \xHH and \uHHHH. A backslash at the end of a line skips the line break and
             the spaces after it. Lean refuses any other escape, so the engine does too. */
          const e = src[j + 1], hex = {x: 2, u: 4}[e];
          if (hex) {
            const h = src.slice(j + 2, j + 2 + hex);
            if (!new RegExp(`^[0-9a-fA-F]{${hex}}$`).test(h)) throw new Bad(`\\${e} needs ${hex} hexadecimal digits`, j);
            s += String.fromCharCode(parseInt(h, 16)); j += 2 + hex;
          } else if (e === '\n' || (e === '\r' && src[j + 2] === '\n')) {
            j += e === '\n' ? 2 : 3;
            while (j < src.length && ' \t\r\n'.includes(src[j])) j++;
          } else if (e != null && 'ntr\\"\''.includes(e)) { s += {n: '\n', t: '\t', r: '\r'}[e] ?? e; j += 2; }
          else throw new Bad(e == null ? 'a quotation is never closed' : `\\${e} is not an escape Lean knows. Write \\\\ for a backslash`, j);
        } else if (src[j] === '"') break; else s += src[j++];
      }
      out.push({k: 'str', v: s, at: i, end: j + 1});
      i = j + 1;
      continue;
    }
    const m = /^[^\s"]+/.exec(src.slice(i));
    out.push({k: 'word', v: m[0], at: i, end: i + m[0].length});
    i += m[0].length;
  }
  return out;
}

/* bill B1 "Title" at 20270101 where clause "2" in a21 replace "..." with "..." ... */
export function parse(src) {
  const b = src.search(/^[ \t]*bill[ \t]+\w+[ \t]+"/m);
  if (b < 0) throw new Bad('A bill begins:  bill MyBill "Title" at 20270101 where', 0);
  let body = src.slice(b);
  const cut = body.search(/\n\s*(#lint|#test|end\s)/);
  if (cut >= 0) body = body.slice(0, cut);
  const T = tokens(body).map(t => ({...t, at: t.at + b, end: t.end + b}));
  let i = 0;
  const peek = v => T[i] && T[i].k === 'word' && T[i].v === v;
  const end = src.length;
  const word = v => { if (!peek(v)) throw new Bad(`expected \`${v}\`${T[i] ? `, found \`${String(T[i].v).slice(0, 24)}\`` : ''}`, T[i]?.at ?? end); i++; };
  const str = what => { const t = T[i]; if (!t || t.k !== 'str') throw new Bad(`expected ${what} in "quotes"`, t?.at ?? end); i++; return t; };
  const ident = () => { const t = T[i]; if (!t || t.k !== 'word') throw new Bad('expected an article, such as a21', t?.at ?? end); i++; return t; };
  word('bill');
  const name = ident().v, title = str('the title').v;
  word('at');
  const day = ident();
  if (!/^\d{8}$/.test(day.v)) throw new Bad('the day is written yyyymmdd', day.at);
  word('where');
  const clauses = [];
  while (i < T.length) {
    word('clause');
    const sec = str('the clause number').v, at = T[i]?.at;
    const c = {sec, at};
    if (peek('create')) { i++; const a = ident(); c.op = 'create'; c.art = a.v; c.title = str('a title').v; const y = str('its words'); c.new = y.v; c.atOld = a.at; }
    else if (peek('strike')) { i++; const a = ident(); c.op = 'omit'; c.art = a.v; c.atOld = a.at; }
    else {
      word('in');
      const a = ident();
      c.art = a.v;
      c.atArt = a.at;
      if (peek('within')) { i++; const w = str('the words to look after'); c.within = w.v; c.atWithin = w.at; }
      if (peek('replace')) { i++; const x = str('the words to replace'); word('with'); c.op = 'replace'; c.old = x.v; c.atOld = x.at; c.new = str('the new words').v; }
      else if (peek('after')) { i++; const x = str('the words to insert after'); word('insert'); c.op = 'insert'; c.old = x.v; c.atOld = x.at; c.new = str('the new words').v; }
      else if (peek('strike')) { i++; const x = str('the words to strike'); c.op = 'strike'; c.old = x.v; c.atOld = x.at; c.new = ''; }
      else if (peek('add')) { i++; c.op = 'add'; c.new = str('the new words').v; }
      else if (peek('substitute')) { i++; c.op = 'substitute'; c.new = str('the new words').v; }
      else throw new Bad('expected one of: replace, after ... insert, strike, add, substitute', T[i]?.at ?? end);
    }
    clauses.push(c);
  }
  if (!clauses.length) throw new Bad('a bill needs at least one clause', end);
  return {name, title, day: day.v, clauses};
}

/* ---------- applying ---------- */
const all = (t, q, from = 0) => { const r = []; if (!q) return r; for (let i = t.indexOf(q, from); i >= 0; i = t.indexOf(q, i + 1)) r.push(i); return r; };

export function nearest(t, q) {
  let best = 0, at = 0;
  for (let i = 0; i < t.length; i++) { let k = 0; while (k < q.length && t[i + k] === q[k]) k++; if (k > best) { best = k; at = i; } }
  return best < 4 ? null : t.slice(at, at + best + 50).replace(/\n/g, ' ').replace(/\s+\S*$/, '');
}

/** law: {"21": "text" | null, ...} as it stands. since: {"21": yyyymmdd}, the day each article's present words began.
    Lean reads an article as it was on the bill's day; the browser holds only today's words, so a bill dated before an
    article last changed is refused here rather than run on the wrong words.
    Returns the law as amended, and what happened at each clause. */
export function enact(bill, law, since = {}) {
  const after = {}, steps = [], titles = {}, day = +bill.day || 0;
  const get = id => id in after ? after[id] : id in law ? law[id] : undefined;
  for (const c of bill.clauses) {
    const id = c.art.replace(/^a/, '').replace(/^preamble$/, 'PREAMBLE');
    const s = {sec: c.sec, id, op: c.op, old: c.op === 'insert' ? '' : c.old || '', new: c.new || '', ok: false, at: c.atOld ?? c.atArt ?? c.at};
    steps.push(s);
    const fail = (m, at) => { s.error = m; if (at != null) s.at = at; };
    if (!/^(a\d{1,3}[A-Z]{0,2}|preamble)$/.test(c.art)) { fail(`${c.art} is not the name of an article. Article 21 is a21.`); continue; }
    if (!(id in after) && since[id] && day < since[id]) { const d = String(since[id]); fail(`on ${bill.day} article ${id} read differently. The site holds its words as they have been since ${d.slice(6)}-${d.slice(4, 6)}-${d.slice(0, 4)}; date the bill on or after that day, or run it in Lean`, c.atArt ?? c.atOld); continue; }
    const t = get(id);
    if (c.op === 'create') { if (t != null || id in law) { fail(`article ${id} already exists`); continue; } after[id] = c.new; titles[id] = c.title; s.ok = true; s.pos = 0; continue; }
    if (t == null) { fail(`there is no article ${id} on that day`, c.atArt ?? c.atOld); continue; }
    if (c.op === 'omit') { s.old = t; after[id] = null; s.ok = true; continue; }
    if (c.op === 'add') { s.pos = t.length; after[id] = t + c.new; s.ok = true; continue; }
    if (c.op === 'substitute') { s.old = t; s.pos = 0; after[id] = c.new; s.ok = true; continue; }
    let lo = 0;
    if (c.within != null) {
      const w = all(t, c.within);
      if (w.length !== 1) { const n = nearest(t, c.within); fail(w.length ? `these words are in article ${id} ${w.length} times` : `article ${id} has no such words.${n ? ` Nearest: “${n}”` : ''}`, c.atWithin); continue; }
      lo = w[0];
    }
    const h = all(t, c.old, lo);
    if (!h.length) { const n = nearest(t, c.old); fail(`article ${id} has no such words.${n ? ` Nearest: “${n}”` : ''}`); continue; }
    if (h.length > 1 && c.within == null) { fail(`these words are in article ${id} ${h.length} times. Put within "..." before replace to say which`); continue; }
    const p = c.op === 'insert' ? h[0] + c.old.length : h[0], cut = c.op === 'insert' ? 0 : c.old.length;
    s.pos = p;
    after[id] = t.slice(0, p) + c.new + t.slice(p + cut);
    s.ok = true;
  }
  return {ok: steps.every(s => s.ok), after, steps, titles};
}

/* ---------- linting ---------- */
const lead = w => /^[0-9A-Z]*/.exec(w)[0];
export function named(t) {
  const w = t.replace(/\n/g, ' ').split(' '), out = [];
  for (let i = 0; i < w.length;) {
    if (w[i] !== 'article' && w[i] !== 'articles') { i++; continue; }
    let j = i + 1;
    while (j < w.length) {
      const n = lead(w[j]);
      if (n && /\d/.test(n[0])) { out.push(n); j++; } else if (['and', 'or', 'to', 'article'].includes(w[j])) j++; else break;
    }
    i = j;
  }
  return out;
}
/** The clauses a text names as "clause (2) of article 118", as [article, "(2)"]. */
export function clausesNamed(t) {
  const w = t.replace(/\n/g, ' ').split(' '), out = [];
  for (let i = 0; i + 4 < w.length; i++) {
    if (w[i] !== 'clause' || w[i + 2] !== 'of' || w[i + 3] !== 'article') continue;
    const x = w[i + 1], n = lead(w[i + 4]);
    if (x.startsWith('(') && x.endsWith(')') && [...x].length <= 6 && n && /\d/.test(n[0])) out.push([n, x]);
  }
  return out;
}
/** Whether an article's words have a clause numbered x, a line beginning "(x)". */
const hasClause = (t, x) => t.startsWith(x) || t.includes('\n' + x);
export function entrenched(id) {
  const n = parseInt(id) || 0;
  if (['54', '55', '73', '162', '241', '279A'].includes(id)) return 'clause (a) names it';
  if (n >= 124 && n <= 147) return 'the Union judiciary, Chapter IV of Part V';
  if (n >= 214 && n <= 231) return 'the High Courts, Chapter V of Part VI';
  if (n >= 245 && n <= 255) return 'legislative relations, Chapter I of Part XI';
  if (['80', '81', '82'].includes(id)) return 'the representation of States in Parliament';
  if (id === '368') return 'the amending article itself';
  return null;
}
export function lint(run, law) {
  const now = id => id in run.after ? run.after[id] : law[id], alive = id => now(id) != null;
  const ids = [...new Set([...Object.keys(law), ...Object.keys(run.after)])], out = [], seen = new Set();
  const add = (kind, art, text) => { const k = kind + art + text; if (!seen.has(k)) { seen.add(k); out.push({kind, art, text}); } };
  const dangle = (id, what) => add('dangling', id, `article ${id} points at ${what}, which will not be there`);
  for (const s of run.steps) {
    for (const n of named(s.new)) if (!alive(n) && !named(s.old).includes(n)) dangle(s.id, `article ${n}`);
    const was = clausesNamed(s.old).map(String);
    for (const [n, x] of clausesNamed(s.new)) if (alive(n) && !hasClause(now(n), x) && !was.includes(String([n, x]))) dangle(s.id, `clause ${x} of article ${n}`);
  }
  for (const id of ids) {
    const t = now(id);
    if (t == null) continue;
    for (const n of named(t)) if (law[n] != null && !alive(n)) dangle(id, `article ${n}`);
    for (const [n, x] of clausesNamed(t)) if (alive(n) && law[n] != null && hasClause(law[n], x) && !hasClause(now(n), x)) dangle(id, `clause ${x} of article ${n}`);
  }
  for (const s of run.steps) if (s.old.split(' ').length >= 9 && s.new) for (const id of ids) { const t = now(id); if (t != null && t.includes(s.old)) add('left behind', id, `clause ${s.sec} replaces “${s.old.length > 90 ? s.old.slice(0, 87) + '...' : s.old}”, but article ${id} still says it`); }
  for (const s of run.steps) {
    const w = s.new.trimStart(), num = w.split(')')[0] + ')', t = run.after[s.id];
    if (w.startsWith('(') && num.length <= 5 && t != null && t.split('\n' + num).length - 1 + (t.startsWith(num) ? 1 : 0) > 1) add('duplicate', s.id, `article ${s.id} will have two clauses numbered ${num}`);
  }
  for (const id of Object.keys(run.after)) { const w = entrenched(id); if (w) add('ratify', id, `article ${id} is on the proviso to 368(2): ${w}`); }
  return out;
}

/* ---------- testing: an expression is ["has", id, q] | ["part", id, from, to, q] | ["not", e] | ["and"|"or", ...] ---------- */
export function ask(e, now) {
  switch (e[0]) {
    case 'has': return (now(e[1]) ?? '').includes(e[2]);
    case 'part': {
      const t = now(e[1]) ?? '', i = t.indexOf(e[2]);
      if (i < 0) return false;
      const j = t.indexOf(e[3], i + e[2].length);
      return (j < 0 ? t.slice(i) : t.slice(i, j)).includes(e[4]);
    }
    case 'not': return !ask(e[1], now);
    case 'and': return e.slice(1).every(x => ask(x, now));
    case 'or': return e.slice(1).some(x => ask(x, now));
  }
  throw new Error('unknown test ' + e[0]);
}
export const test = (tests, run, law) => tests.map(t => ({...t, ok: ask(t.e, id => id in run.after ? run.after[id] : law[id])}));

/* words in common, for showing a change: [[text, "same"|"old"|"new"], ...] */
export function diff(a, b) {
  const x = a.split(/(\s+)/), y = b.split(/(\s+)/);
  let p = 0, s = 0;
  while (p < x.length && p < y.length && x[p] === y[p]) p++;
  while (s < x.length - p && s < y.length - p && x[x.length - 1 - s] === y[y.length - 1 - s]) s++;
  const X = x.slice(p, x.length - s), Y = y.slice(p, y.length - s), out = [], put = (w, k) => { const z = out[out.length - 1]; if (z && z[1] === k) z[0] += w; else if (w) out.push([w, k]); };
  put(x.slice(0, p).join(''), 'same');
  if (X.length * Y.length < 4e6) {
    const m = Array.from({length: X.length + 1}, () => new Uint16Array(Y.length + 1));
    for (let i = X.length - 1; i >= 0; i--) for (let j = Y.length - 1; j >= 0; j--) m[i][j] = X[i] === Y[j] ? m[i + 1][j + 1] + 1 : Math.max(m[i + 1][j], m[i][j + 1]);
    let i = 0, j = 0;
    while (i < X.length || j < Y.length) {
      if (i < X.length && j < Y.length && X[i] === Y[j]) { put(X[i], 'same'); i++; j++; }
      else if (j >= Y.length || i < X.length && m[i + 1][j] >= m[i][j + 1]) put(X[i++], 'old');
      else put(Y[j++], 'new');
    }
  } else { put(X.join(''), 'old'); put(Y.join(''), 'new'); }
  put(x.slice(x.length - s).join(''), 'same');
  return out;
}
