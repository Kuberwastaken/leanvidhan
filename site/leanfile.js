/* ---- a file that needs nothing but Lean ---- */
export const q = s => '"' + s.replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/\n/g, '\\n') + '"';
export function leanFile({bill, run, t}, K, L) {
  const used = new Set(Object.keys(run.after)), ids = e => e[0] === 'has' || e[0] === 'part' ? [e[1]] : e.slice(1).flatMap(ids), tests = t.filter(x => ids(x.e).some(i => used.has(i)));
  tests.forEach(x => ids(x.e).forEach(i => used.add(i)));
  const nm = i => i === 'PREAMBLE' ? 'preamble' : 'a' + i;
  const ex = (e, f) => e[0] === 'has' ? `${f(e[1])}.contains law!${q(e[2])}` : e[0] === 'part' ? `((${f(e[1])}.between law!${q(e[2])} law!${q(e[3])}).contains law!${q(e[4])})` : e[0] === 'not' ? `!(${ex(e[1], f)})` : '(' + e.slice(1).map(x => ex(x, f)).join(e[0] === 'and' ? ' && ' : ' || ') + ')';
  let o = `${K}\n/-! ${bill.title}. Made at leanvidhan.kuber.studio/write\nEach article as printed on 1 May 2026, the clauses as edits, and the kernel's answer. -/\nnamespace Mine\nopen Vidhan\n\n`;
  for (const i of used) o += `def ${nm(i)} : Text := law!${q(L.law[i] ?? '')}\n`;
  o += '\n';
  const cur = {}, txt = {}, B = x => new TextEncoder().encode(x).length;
  run.steps.forEach((s, k) => {
    const from = cur[s.id] || (L.law[s.id] == null ? 'Text.empty' : nm(s.id)), to = `${nm(s.id)}_${k + 1}`;
    if (s.op === 'omit') { o += `/- clause ${s.sec}: article ${s.id} is struck -/\ndef ${to} : Text := Text.empty\n`; cur[s.id] = to; txt[s.id] = ''; return; }
    const was = txt[s.id] ?? L.law[s.id] ?? '', at = B(was.slice(0, s.pos));
    txt[s.id] = was.slice(0, s.pos) + s.new + was.slice(s.pos + s.old.length);
    o += `/-- clause ${s.sec}: the words it takes out are there -/\ntheorem clause_${k + 1} : ${from}.has ${at} law!${q(s.old)} = true := by decide +kernel\ndef ${to} : Text := ${from}.splice ${at} ${B(s.old)} law!${q(s.new)}\n\n`;
    cur[s.id] = to;
  });
  const f = i => cur[i] || nm(i);
  o += `\n#eval IO.println (${f(run.steps[0].id)}.words)\n\n`;
  tests.forEach(x => { o += `/-- ${x.d}${x.ok ? '' : ' No longer.'} -/\ntheorem ${x.n} : (${ex(x.e, f)}) = ${x.ok} := by decide +kernel\n`; });
  return o + '\nend Mine\n';
}
