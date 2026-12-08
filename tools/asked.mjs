/* The Ask page writes theorems. This writes many of them into one file, for Lean to check.
   node tools/asked.mjs <out.lean>          (after python site/build.py) */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath, pathToFileURL} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'lv-'));
fs.copyFileSync(path.join(root, 'site/asking.js'), path.join(tmp, 'asking.mjs'));
const {prepare, ask, theorem, versions} = await import(pathToFileURL(path.join(tmp, 'asking.mjs')));
const arts = JSON.parse(fs.readFileSync(path.join(root, 'site/dist/data.json'), 'utf8')).arts, law = JSON.parse(fs.readFileSync(path.join(root, 'site/dist/law.json'), 'utf8')).law;
for (const a of arts) { const v = versions(a); if ((v[v.length - 1][1] ?? null) !== (law[a.id] ?? null)) throw Error(`article ${a.id} does not end at today's text`); }
const P = prepare(arts), Q = ['internal disturbance', 'Rajpramukh', 'socialist', 'Anglo-Indian', 'six years', 'Hindi', 'armed rebellion', 'secret ballot', 'co-operative societies', 'reasonable restrictions', 'Ruler', 'shall not be questioned in any court', 'he or she'];
let o = 'import Leanvidhan.Model.Days\nimport Leanvidhan.Const\nnamespace Vidhan.Asked\n', n = 0;
for (const q of Q) for (const r of ask(P, q)) o += '\n' + theorem(r, q, 't' + ++n) + '\n';
fs.writeFileSync(process.argv[2], o + '\nend Vidhan.Asked\n');
fs.rmSync(tmp, {recursive: true});
console.log(`${n} theorems from ${Q.length} questions`);
