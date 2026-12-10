/* Change the words of an article, and the bill that would do it is written for you. Or write the bill, and the words follow. */
import * as E from './engine.js';
import {el} from './viz.js';
import {q} from './leanfile.js';

const nm = i => i === 'PREAMBLE' ? 'preamble' : 'a' + i, times = (t, w) => { let n = 0; for (let i = t.indexOf(w); i >= 0; i = t.indexOf(w, i + 1)) n++; return n; };

/** The clauses that turn one text into another, each quoting words that occur only once. */
export function clauses(id, was, now, title = '') {
  if (was === now || (was == null && !now?.trim())) return [];
  if (was == null) return [`create ${nm(id)} ${q(title || 'A new article')} ${q(now)}`];
  if (!now?.trim()) return [`strike ${nm(id)}`];
  if (now.startsWith(was)) return [`in ${nm(id)} add ${q(now.slice(was.length))}`];
  const whole = [`in ${nm(id)} substitute ${q(now)}`], H = [], out = [];
  let pos = 0, h = null;
  for (const [w, k] of E.diff(was, now)) {
    if (k === 'same') { if (h && w.trim().length < 4) { h.old += w; h.new += w; h.gap = w; } else h = null; pos += w.length; } else { if (!h) H.push(h = {at: pos, old: '', new: ''}); if (k === 'old') { h.old += w; pos += w.length; } else h.new += w; }
  }
  if (H.length > 12) return whole;
  let cur = was, move = 0;
  for (const c of H) {
    const at = c.at + move, end = at + c.old.length;
    let a = at, b = end, left = true;
    /* take in neighbouring words until the quotation is the only one of its kind */
    while (!cur.slice(a, b).trim() || times(cur, cur.slice(a, b)) !== 1) {
      if (a === 0 && b === cur.length) return whole;
      if ((left && a > 0) || b === cur.length) { const m = /\S*\s*$/.exec(cur.slice(0, a)); a -= Math.max(1, m[0].length); } else { const m = /^\s*\S*/.exec(cur.slice(b)); b += Math.max(1, m[0].length); }
      left = !left;
    }
    const o = cur.slice(a, b), n = cur.slice(a, at) + c.new + cur.slice(end, b);
    out.push(n ? `in ${nm(id)} replace ${q(o)} with ${q(n)}` : `in ${nm(id)} strike ${q(o)}`);
    cur = cur.slice(0, a) + n + cur.slice(b);
    move += c.new.length - c.old.length;
  }
  return cur === now ? out : whole;
}

/** Ties a box of plain words to a box of code. `changed` is called when the words have rewritten the code. */
export function pane(L, {tx, art, list, name, ta, changed}) {
  let cur = '326', edits = {}, titles = {};
  const has = i => i in L.law || i in edits, label = i => i === 'PREAMBLE' ? 'The Preamble' : `Article ${i}. ${titles[i] || L.titles[i] || 'New'}`;
  for (const i in L.law) if (L.law[i]) { const o = el('option'); o.value = i === 'PREAMBLE' ? 'Preamble' : i; o.label = L.titles[i] || ''; list.append(o); }
  const fill = () => { tx.value = (cur in edits ? edits[cur] : L.law[cur]) ?? ''; name.textContent = label(cur); };
  /* words typed in the last moment are written into the bill before another article takes the box */
  const go = i => { if (tm) { clearTimeout(tm); write(); } cur = i; art.value = ''; fill(); tx.scrollTop = 0; };
  art.onchange = art.onsearch = () => {
    const s = art.value.trim().replace(/^(article|art\.?)\s*/i, ''), i = s.toUpperCase();
    if (!s) return;
    const hit = has(i) ? i : Object.keys(L.titles).find(k => L.law[k] && L.titles[k].toLowerCase().includes(s.toLowerCase())) || Object.keys(L.law).find(k => L.law[k]?.toLowerCase().includes(s.toLowerCase()));
    if (hit) go(hit); else name.textContent = `No article about “${s}”`;
  };
  let tm = 0;
  const write = () => {
    tm = 0;
    let v = tx.value;
    const was = L.law[cur];
    if (v.trim() && (was == null || was.endsWith('\n')) && !v.endsWith('\n')) v += '\n';
    edits[cur] = v;
    const head = /^[ \t]*bill\s+\w+\s+"(?:[^"\\]|\\.)*"\s+at\s+\d{8}\s+where/m.exec(ta.value)?.[0].trim() || 'bill MyBill "My bill" at 20270101 where', C = Object.keys(edits).flatMap(i => clauses(i, L.law[i] ?? null, edits[i] ?? '', titles[i]));
    ta.value = head + C.map((c, k) => `\n  clause "${k + 2}" ${c}`).join('');
    changed(!C.length);
  };
  tx.oninput = () => { clearTimeout(tm); tm = setTimeout(write, 180); };
  fill();
  return {
    go,
    get at() { return cur; },
    /** after the code has been run */
    sync(run) { edits = {...run.after}; titles = {...run.titles}; if (document.activeElement !== tx) { const ids = Object.keys(edits); if (ids.length && !ids.includes(cur)) cur = ids[0]; fill(); } },
  };
}
