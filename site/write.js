import * as E from './engine.js';
import {el, get, up} from './viz.js';
import {leanFile, q} from './leanfile.js';

const $ = i => document.getElementById(i);
const L = await get('law.json'), kernel = fetch(up + 'kernel.lean').then(r => r.text());
const EX = {
  sixteen: ['Votes at sixteen', `bill Sixteen "Votes at sixteen" at 20270101 where
  clause "2" in a326 replace "eighteen years" with "sixteen years"`],
  health: ['A right to health', `bill Health "The Constitution (Right to Health) Bill" at 20270101 where
  clause "2" create a21B "Right to health" "The State shall provide health care to every person in such manner as the State may, by law, determine.\\n"
  clause "3" in a47 add "The State shall report each year to the Legislature on what it has done under this article and article 21B.\\n"`],
  commission: ['Abolish the Election Commission', `-- One article goes. Look at what still points to it.
bill NoCommission "An end to the Election Commission" at 20270101 where
  clause "2" strike a324`],
  emergency: ['Undo the safeguards of 1979', `-- What the 44th Amendment repaired, put back as it was.
bill Emergency "The Emergency, again" at 20270101 where
  clause "2" in a352 within "(1) If the President" replace "whether by war or external aggression or armed rebellion" with "whether by war or external aggression or internal disturbance"
  clause "3" in a359 within "(1) Where a Proclamation" replace "conferred by Part III (except articles 20 and 21) as may be" with "conferred by Part III as may be"
  clause "4" in a359 replace "conferred by Part III (except articles 20 and 21) is in operation" with "conferred by Part III is in operation"`],
  godel: ['The first step of the two-step', `-- Nothing here takes away a right. It only says that no court may ask.
bill StepOne "Step one" at 20270101 where
  clause "2" in a368 substitute "(1) Parliament may by law amend any provision of this Constitution by a majority of the members present and voting.\\n(2) No such law shall be called in question in any court on any ground.\\n"`],
  wrong: ['A bill with mistakes in it', `bill Careless "A careless bill" at 20270101 where
  clause "2" in a21 replace "life and personal liberty" with "life, health or personal liberty"
  clause "3" in a19 replace "reasonable restrictions" with "necessary restrictions"
  clause "4" in a15 add "(7) Nothing in article 19B shall apply to this article.\\n"
  clause "5" in a31 replace "property" with "land"`],
  B132: ['132nd Amendment Bill'], B131: ['131st Amendment Bill'], B130: ['130th Amendment Bill'], B129: ['129th Amendment Bill'], blank: ['Nothing', 'bill MyBill "" at 20270101 where\n  clause "2" in a']};
const ta = $('code'), hl = $('hl'), esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
let last = null, marks = [];

function paint() {
  const s = ta.value, bad = new Set(marks);
  let out = '', i = 0;
  const re = /"(?:[^"\\]|\\.)*"?|--[^\n]*|\b(?:bill|at|where|clause|in|within|replace|with|after|insert|strike|add|substitute|create)\b|\ba\d{1,3}[A-Z]{0,2}\b/g;
  for (let m; (m = re.exec(s));) {
    out += esc(s.slice(i, m.index));
    const c = m[0][0] === '"' ? 's' : m[0].startsWith('--') ? 'c' : /^a\d/.test(m[0]) ? 'a' : 'k';
    out += `<span class="${c}${bad.has(m.index) ? ' bad' : ''}">${esc(m[0])}</span>`;
    i = m.index + m[0].length;
  }
  hl.innerHTML = out + esc(s.slice(i)) + '\n';
  ta.style.height = 'auto';
  ta.style.height = Math.max(280, ta.scrollHeight) + 'px';
}
const block = (title, kids, cls = '') => { const d = el('section', cls); d.append(el('h3', '', title), ...kids); return d; };

function check() {
  const V = $('verdict'), O = $('out'), s = ta.value;
  V.textContent = O.textContent = '';
  marks = [];
  last = null;
  let bill;
  try { bill = E.parse(s); } catch (e) {
    if (e.at != null && e.at < s.length) { marks = [e.at]; }
    V.className = 'no';
    V.append(el('b', '', 'Does not parse'), el('p', '', `Line ${s.slice(0, e.at ?? 0).split('\n').length}: ${e.message}`));
    return paint();
  }
  const run = E.enact(bill, L.law), bad = run.steps.filter(x => !x.ok);
  if (bad.length) {
    marks = bad.map(x => x.at);
    V.className = 'no';
    V.append(el('b', '', `${bad.length} of ${run.steps.length} clause${run.steps.length > 1 ? 's' : ''} do${bad.length > 1 ? '' : 'es'} not fit`));
    const u = el('ul', 'plain');
    bad.forEach(x => { const li = el('li'); li.append(el('b', '', `Clause ${x.sec}: `), x.error); u.append(li); });
    O.append(block('Why', [u]));
  } else {
    const f = E.lint(run, L.law), t = E.test(L.tests, run, L.law), fell = t.filter(x => !x.ok), rat = f.filter(x => x.kind === 'ratify'), other = f.filter(x => x.kind !== 'ratify');
    last = {bill, run, t};
    V.className = 'ok';
    V.append(el('b', '', run.steps.length > 1 ? `All ${run.steps.length} clauses fit` : 'The clause fits'), el('p', '', rat.length ? 'Needs two-thirds of each House, and half the States.' : 'Needs two-thirds of each House. On its words, no State.'));
    const dots = el('div', 'dots lg');
    t.forEach(x => { const i = el('i', x.ok ? 'ok' : 'x'); i.title = x.d; dots.append(i); });
    const u = el('ul', 'plain fell');
    fell.forEach(x => u.append(el('li', '', x.d)));
    O.append(block(fell.length ? `${fell.length} of ${t.length} tests would no longer hold` : `All ${t.length} tests still hold`, [dots, ...(fell.length ? [u] : [])]));
    if (other.length) { const l = el('ul', 'plain'); other.slice(0, 14).forEach(x => { const li = el('li'); li.append(el('b', '', x.kind + ' '), x.text); l.append(li); }); if (other.length > 14) l.append(el('li', 'k', `and ${other.length - 14} more`)); O.append(block('Loose ends', [l])); }
    if (rat.length) { const l = el('ul', 'plain'); rat.forEach(x => l.append(el('li', '', x.text))); O.append(block('Why the States', [l])); }
  }
  for (const [id, now] of Object.entries(run.after)) {
    const p = el('p', 'law df'), was = L.law[id];
    if (now == null) p.append(el('del', '', was)); else if (was == null) p.append(el('ins', '', now)); else E.diff(was, now).forEach(([w, k]) => p.append(k === 'same' ? (w.length > 420 ? w.slice(0, 200).replace(/\S*$/, '') + '… ' + w.slice(-200).replace(/^\S*\s/, '') : w) : el(k === 'old' ? 'del' : 'ins', '', w)));
    O.append(block(`Article ${id}, ${run.titles[id] || L.titles[id] || ''}`, [p], 'ar'));
  }
  paint();
}

/* ---- wiring ---- */
let tm = 0;
ta.oninput = () => { paint(); clearTimeout(tm); tm = setTimeout(check, 160); };
for (const k in EX) { const o = el('option', '', EX[k][0]); o.value = k; $('ex').append(o); }
async function load(k) { $('ex').value = k; ta.value = EX[k][1] || (await fetch(`${up}src/${k}.lean`).then(r => r.text())).replace(/^[\s\S]*?(?=^bill )/m, '').replace(/\n#lint[\s\S]*$/, ''); check(); }
$('ex').onchange = () => { history.replaceState(null, '', location.pathname); load($('ex').value); };
const said = m => { $('said').textContent = m; };
const need = () => { if (last) return true; said('The bill has to fit first.'); return false; };
$('copy').onclick = async () => { if (!need()) return; try { await navigator.clipboard.writeText(leanFile(last, await kernel, L)); said('Copied. Save it as bill.lean and run: lean bill.lean'); } catch { said('Your browser did not allow copying. Use Save.'); } };
$('save').onclick = async e => { if (e.isTrusted) { e.preventDefault(); if (!need()) return; const a = el('a'); a.href = URL.createObjectURL(new Blob([leanFile(last, await kernel, L)], {type: 'text/plain'})); a.download = last.bill.name + '.lean'; a.click(); } };
$('live').onclick = async e => { e.preventDefault(); if (!need()) return; const w = open('', '_blank'), url = 'https://live.lean-lang.org/#code=' + encodeURIComponent(leanFile(last, await kernel, L)); if (w) w.location = url; else location.href = url; };
$('share').onclick = async () => { const u = location.origin + location.pathname + '#b=' + btoa(String.fromCharCode(...new TextEncoder().encode(ta.value))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); history.replaceState(null, '', u); try { await navigator.clipboard.writeText(u); $('share').textContent = 'Copied'; } catch { $('share').textContent = 'It is in the address bar'; } setTimeout(() => { $('share').textContent = 'Copy a link to this bill'; }, 1800); };

const fa = $('fa'), ftx = $('ft');
for (const i in L.law) if (L.law[i]) { const o = el('option'); o.value = i; o.label = L.titles[i]; $('al').append(o); }
const show = i => { const t = L.law[i]; ftx.textContent = t || ''; ftx.dataset.id = t ? i : ''; };
fa.onchange = () => show(fa.value.trim().toUpperCase());
document.addEventListener('selectionchange', () => { const s = getSelection(); $('fb').hidden = !(s.rangeCount && !s.isCollapsed && ftx.contains(s.anchorNode) && ftx.contains(s.focusNode)); });
$('fb').onmousedown = e => {
  const op = e.target.dataset.op;
  if (!op) return;
  e.preventDefault();
  const w = q(getSelection().toString()), id = ftx.dataset.id, n = (ta.value.match(/clause "/g) || []).length + 2;
  ta.value = ta.value.replace(/\s*clause "\d+" in a\s*$/, '').trimEnd() + `\n  clause "${n}" in a${id} ` + (op === 'replace' ? `replace ${w} with ""` : op === 'strike' ? `strike ${w}` : `after ${w} insert ""`);
  check();
  ta.focus();
  if (op !== 'strike') ta.setSelectionRange(ta.value.length - 1, ta.value.length - 1);
};

const h = location.hash.slice(1);
if (h.startsWith('b=')) { try { ta.value = new TextDecoder().decode(Uint8Array.from(atob(h.slice(2).replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0))); check(); } catch { load('sixteen'); } }
else if (h.startsWith('amend-')) { const i = h.slice(6); ta.value = `bill MyBill "An amendment of article ${i}" at 20270101 where\n  clause "2" in a${i} `; fa.value = i; show(i); document.querySelector('.tool').open = true; check(); }
else load(EX[h] ? h : 'sixteen');
