/* The workbench can hand a bill to Lean as one file. Writes such files for a few bills, so that Lean can be run on them.
   node tools/standalone.mjs <outdir>          (after python site/build.py) */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath, pathToFileURL} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), out = process.argv[2], tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'lv-'));
const load = async f => { fs.copyFileSync(path.join(root, 'site', f + '.js'), path.join(tmp, f + '.mjs')); return import(pathToFileURL(path.join(tmp, f + '.mjs'))); };
const E = await load('engine'), {leanFile} = await load('leanfile'), rd = f => fs.readFileSync(path.join(root, 'site/dist', f), 'utf8'), L = JSON.parse(rd('law.json')), K = rd('kernel.lean');
const bills = {
  Sixteen: 'bill Sixteen "x" at 20270101 where\n  clause "2" in a326 replace "eighteen years" with "sixteen years"',
  Commission: 'bill Commission "x" at 20270101 where\n  clause "2" strike a324',
  Hindi: 'bill Hindi "भारत" at 20270101 where\n  clause "2" in a1 replace "India, that is Bharat," with "भारत, that is India,"\n  clause "3" in a1 replace "Union of States" with "union of States"\n  clause "4" create a21B "Health" "The State shall provide “health care”.\n"',
  B132: rd('src/B132.lean').replace(/^[\s\S]*?(?=^bill )/m, '').replace(/\n#lint[\s\S]*$/, '')};
fs.mkdirSync(out, {recursive: true});
for (const k in bills) {
  const bill = E.parse(bills[k]), run = E.enact(bill, L.law, L.since);
  if (!run.ok) throw Error(k + ': ' + run.steps.find(s => !s.ok).error);
  fs.writeFileSync(path.join(out, k + '.lean'), leanFile({bill, run, t: E.test(L.tests, run, L.law)}, K, L));
}
fs.rmSync(tmp, {recursive: true});
