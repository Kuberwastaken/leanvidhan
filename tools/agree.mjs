/* Two implementations of the bill language, written separately, must agree.

   1. replay: the JavaScript replay of every article's history ends at today's text, as the kernel's does
   2. bills: on each real bill, the browser engine and Lean accept the same clauses, report the same findings, and fail the same tests
   3. spoiled bills: for each clause of each bill, change one letter of the words it looks for. Both must refuse. Here only the engine is asked;
      Lean's refusal is the `bill` command failing to compile, shown in docs.
   4. quoted words: the engine reads Lean's string escapes (\n \t \r \xHH \uHHHH) as Lean does

   node tools/agree.mjs   writes data/agree.json with the results, exits 1 on any disagreement */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const E = await import(pathToFileURL(path.join(ROOT, 'site', 'engine.js')));
const read = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const V = read('build/versions.json'), tests = read('data/charter.json'), lean = read('data/lean_runs.json');
let bad = 0;
const say = (ok, m) => { if (!ok) { bad++; console.log('DISAGREE', m); } };

let steps = 0;
for (const [id, v] of Object.entries(V)) {
  let t = v.adopted;
  v.ops.forEach((o, k) => {
    steps++;
    if (o.op === 'omit') t = null;
    else if (o.op === 'create') t = o.new;
    else { say(t.startsWith(o.old, o.pos), `${id} edit ${k}: words not where the history says`); t = t.slice(0, o.pos) + o.new + t.slice(o.pos + o.old.length); }
  });
  say(t === v.today, `${id}: JavaScript replay does not end at today's text`);
}
console.log(`replay: ${Object.keys(V).length} provisions, ${steps} edits, same end text in JavaScript as in Lean`);

const law = Object.fromEntries(Object.entries(V).map(([k, v]) => [k, v.today]));
const since = Object.fromEntries(Object.entries(V).map(([k, v]) => [k, +[...v.ops.map(o => o.e.date), '1950-01-26'].sort().pop().replaceAll('-', '')]));
say(tests.every(t => E.ask(t.e, id => law[id])), 'a test fails on the law as it stands');
const out = {replayed: steps, bills: {}, spoiled: 0, refused: 0, survivors: []};
for (const [name, L] of Object.entries(lean)) {
  const src = fs.readFileSync(path.join(ROOT, 'Leanvidhan', 'Bills', name + '.lean'), 'utf8');
  const b = E.parse(src), run = E.enact(b, law, since), f = E.lint(run, law), fell = E.test(tests, run, law).filter(t => !t.ok).map(t => t.n);
  say(run.ok, `${name}: ${run.steps.filter(s => !s.ok).map(s => s.sec + ' ' + s.error).join('; ')}`);
  say(run.steps.length === L.clauses, `${name}: ${run.steps.length} clauses against ${L.clauses}`);
  const A = f.map(x => x.text).sort(), B = L.findings.map(x => x[1]).sort();
  say(JSON.stringify(A) === JSON.stringify(B), `${name}: findings\n  js   ${A.join('\n       ')}\n  lean ${B.join('\n       ')}`);
  say(JSON.stringify(fell) === JSON.stringify(L.fell), `${name}: tests js ${fell} lean ${L.fell}`);
  out.bills[name] = {title: b.title, steps: run.steps.map(({at, ...s}) => s), findings: f, fell, tests: tests.length,
    before: Object.fromEntries(Object.keys(run.after).map(k => [k, law[k] ?? null])), after: run.after, titles: run.titles};
  b.clauses.forEach((c, k) => {
    if (!c.old) return;
    for (let p = 0; p < c.old.length; p += Math.max(1, Math.floor(c.old.length / 12))) {
      if (!/[a-z]/i.test(c.old[p])) continue;
      out.spoiled++;
      const m = structuredClone(b);
      m.clauses[k].old = c.old.slice(0, p) + (c.old[p] === 'q' ? 'z' : 'q') + c.old.slice(p + 1);
      if (E.enact(m, law, since).ok) { out.survivors.push(`${name} clause ${c.sec}`); say(false, `${name} clause ${c.sec}: a spoiled quotation was accepted`); } else out.refused++;
    }
  });
  console.log(`${name}: ${run.steps.length} clauses, ${f.length} findings, ${fell.length} tests fall: same as Lean`);
}
console.log(`spoiled bills: ${out.refused} of ${out.spoiled} refused`);

/* 4. quoted words: the engine reads Lean's string escapes as Lean does */
{
  const before = bad;
  const words = E.parse('bill B "T" at 20270101 where clause "1" in a1 replace "a\\tb\\rc\\nd" with "\\x41\\u2014\\"\\\\"').clauses[0];
  say(words.old === 'a\tb\rc\nd', `escapes: read ${JSON.stringify(words.old)}`);
  say(words.new === 'A—"\\', `escapes: read ${JSON.stringify(words.new)}`);
  let refused = false;
  try { E.parse('bill B "T" at 20270101 where clause "1" in a1 add "\\x4"'); } catch { refused = true; }
  say(refused, 'escapes: a short \\x escape is accepted, Lean refuses it');
  for (const q of ['\\q', '\\']) {
    let no = false;
    try { E.parse(`bill B "T" at 20270101 where clause "1" in a1 add "a${q}"`); } catch { no = true; }
    say(no, `escapes: "a${q}" is accepted, Lean refuses it`);
  }
  const gap = E.parse('bill B "T" at 20270101 where clause "1" in a1 add "a\\\n     b"').clauses[0].new;
  say(gap === 'ab', `escapes: a backslash at the end of a line reads ${JSON.stringify(gap)}, Lean reads "ab"`);
  if (bad === before) console.log('quoted words: escapes read as Lean reads them');
}
/* 5. dates: Lean reads an article as it was on the bill's day; the engine refuses a day before the article's present words */
{
  const run = d => E.enact(E.parse(`bill B "T" at ${d} where clause "1" in a21A add "x"`), law, since).ok;
  say(!run('20090101') && run('20100401') && run('20270101'), `dates: a bill on article 21A, which began on 1 April 2010, is refused before that day only`);
}
/* 6. clauses: the linter names a clause that is not there, as Lean's #lint does */
{
  const r = E.enact(E.parse('bill B "T" at 20270101 where clause "1" in a21 add "Subject to clause (99) of article 118." clause "2" in a118 replace "(1) Each House of Parliament" with "Each House of Parliament"'), law, since);
  const f = E.lint(r, law).map(x => x.text).sort().join(' | ');
  say(f === 'article 119 points at clause (1) of article 118, which will not be there | article 21 points at clause (99) of article 118, which will not be there', `clauses: the linter says ${f}`);
}
fs.writeFileSync(path.join(ROOT, 'data', 'agree.json'), JSON.stringify(out) + '\n');
process.exit(bad ? 1 : 0);
