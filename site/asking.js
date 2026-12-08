/* Which articles have said some words, and on which days. No page code here, so tools/asked.mjs can test it against Lean. */
export const START = '1950-01-26', END = '2026-05-01';
const num = d => +d.replaceAll('-', '');

/** Every text an article has had: [first day, text or null, the edits made that day]. */
export function versions(a) {
  let t = a.a || null;
  const out = [[START, t, []]];
  for (const o of a.o) {
    const [, , day, op, pos, len, nw] = o;
    t = op === 'omit' ? null : op === 'create' ? nw : (t || '').slice(0, pos) + nw + (t || '').slice(pos + len);
    const last = out[out.length - 1];
    if (day <= last[0]) { last[1] = t; last[2].push(o); } else out.push([day, t, [o]]);
  }
  return out;
}
export const prepare = arts => arts.map(a => ({id: a.id, title: a.title || a.t || '', v: versions(a)}));

/** For each article that ever said `q`: the days the answer turned, and who turned it. */
export function ask(P, q) {
  const out = [];
  if (!q) return out;
  for (const a of P) {
    let on = false;
    const ends = [];
    let seen = null;
    for (const [day, t, ops] of a.v) {
      const now = !!t && t.includes(q);
      if (now && !seen) seen = [day, t];
      if (now !== on) { ends.push({day, on: now, by: day === START && !ops.length ? null : ops.length ? ops[ops.length - 1][0] : null}); on = now; }
    }
    if (ends.length) out.push({id: a.id, title: a.title, ends, now: on, seen});
  }
  return out;
}
export const days = r => r.ends.reduce((s, e, i) => s + (e.on ? (new Date(r.ends[i + 1]?.day || END) - new Date(e.day)) / 864e5 : 0), 0);

const lq = s => '"' + s.replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/\n/g, '\\n') + '"';
export const name = id => id === 'PREAMBLE' ? 'preamble' : 'a' + id;
/** The same claim for Lean: about every day since the commencement. */
export const theorem = (r, q, nm = 'asked') => `theorem ${nm} {d : Nat} (h : ${num(START)} ≤ d) :
    ${name(r.id)}.speaks d law!${lq(q)} = lit [${r.ends.map(e => num(e.day)).join(', ')}] d :=
  Article.follows_sound (P := fun t => hears t law!${lq(q)}) (by decide +kernel) h`;
