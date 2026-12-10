import * as E from './engine.js';
import {el, get} from './viz.js';
import {painter} from './editor.js';
const $ = i => document.getElementById(i), L = await get('law.json'), H = s => `bill MyBill "My bill" at 20270101 where\n  ${s}`;
const count = (t, q) => (t || '').split(q).length - 1;
const S = [
  {t: 'Change a word', x: ['Article 326 gives the vote to every citizen who is “not less than eighteen years of age”. Make it sixteen.', 'A bill is a list of clauses. This one says which article, which words to take out, and which to put in.'],
    s: H('clause "2" in a326 replace "eighteen years" with ""'), a: H('clause "2" in a326 replace "eighteen years" with "sixteen years"'), g: r => /not less than sixteen years/.test(r.after['326']), no: 'It should read “not less than sixteen years of age”.', yes: 'That is an amendment. On the right is the article as it would read, and the one test that noticed.'},
  {t: 'Quote it exactly', x: ['This clause tries to add health to the right to life in article 21. It does not fit, because those words are not in the article.', 'Real bills have this bug. Here it cannot get past the first reading. Fix the quotation.'],
    s: H('clause "2" in a21 replace "life and personal liberty" with "life, health or personal liberty"'), a: H('clause "2" in a21 replace "life or personal liberty" with "life, health or personal liberty"'), g: r => /life, health or personal liberty/.test(r.after['21']), no: 'It should end up reading “life, health or personal liberty”.', yes: 'One small word: “or”, not “and”. The message told you what the article does say.'},
  {t: 'Say which one', x: ['Article 19 says “reasonable restrictions” five times, once for each kind of freedom. You want to change only the one about speech, in clause (2).', 'Put within and some nearby words before replace. The search starts there. Clause (2) begins “(2) Nothing”.'],
    s: H('clause "2" in a19 replace "reasonable restrictions" with "necessary restrictions"'), a: H('clause "2" in a19 within "(2) Nothing" replace "reasonable restrictions" with "necessary restrictions"'), g: r => { const t = r.after['19'] || ''; return count(t, 'necessary restrictions') === 1 && count(t, 'reasonable restrictions') === count(L.law['19'], 'reasonable restrictions') - 1 && t.indexOf('necessary restrictions') < t.indexOf('(3) Nothing'); }, no: 'Only the words in clause (2) should change.', yes: 'A test fell. Since 1951 a restriction on speech has had to be reasonable, and a court can ask whether it was. That one word is what you removed.'},
  {t: 'Add an article', x: ['India has no article 21B. Private members have asked for one 48 times. Write yours.', 'It needs a name, a title and its words. A paragraph ends with \\n.'],
    s: H('clause "2" create a21B "" ""'), a: H('clause "2" create a21B "Right to health" "The State shall provide health care to every person.\\n"'), g: r => (r.after['21B'] || '').trim().length > 15 && r.titles['21B'], no: 'Give it a title and at least a sentence.', yes: 'It fits, no test falls, and nothing points at anything missing.'},
  {t: 'Tidy up after yourself', x: ['Suppose you want to end President\'s rule in the States, so you strike article 356. Look at the loose ends on the right.', 'Another article still points at the one you removed. The official edition has nine references like that today. Deal with it too.'],
    s: H('clause "2" strike a356'), a: H('clause "2" strike a356\n  clause "3" strike a357'), g: (r, f) => r.after['356'] === null && !f.some(x => x.kind === 'dangling'), no: 'Article 356 should be gone, with nothing left pointing at it.', yes: 'No loose ends. This is the kind of slip that stayed in the printed Constitution for decades.'},
  {t: 'Bring in the States', x: ['Most amendments need only Parliament. Some also need half the State legislatures: those that touch the federal bargain. The list is in article 368(2).', 'Write a bill that needs the States and makes no test fall. Any small addition to the right article will do. Article 73, on how far the Union\'s power reaches, is on the list.'],
    s: H('clause "2" in a'), a: H('clause "2" in a73 add "(3) The Union shall publish each year a list of the powers it has used under this article.\\n"'), g: (r, f, t) => f.some(x => x.kind === 'ratify') && t.every(x => x.ok), no: 'It should need half the States, with all the tests holding.', yes: 'You have now used most of the language that the bills before Parliament are written in here.'},
];
let i = 0, done = new Set();
try { done = new Set(JSON.parse(localStorage.getItem('learn') || '[]')); } catch { /* private window */ }
const ta = $('code'), paint = painter(ta, $('hl'), 150), B = S.map((s, k) => { const b = el('button', '', `${k + 1}. ${s.t}`); b.onclick = () => go(k); $('steps6').append(b); return b; });
const tabs = () => B.forEach((b, k) => { b.setAttribute('aria-pressed', k === i); b.classList.toggle('done', done.has(k)); });
function check() {
  const V = $('verdict'), O = $('out'), st = S[i];
  V.textContent = O.textContent = '';
  let bill, won = false;
  try { bill = E.parse(ta.value); } catch (e) { V.className = 'no'; V.append(el('b', '', 'Not a bill yet'), el('p', '', e.message)); $('lnext').disabled = true; return paint(e.at != null && e.at < ta.value.length ? [e.at] : []); }
  const r = E.enact(bill, L.law, L.since), bad = r.steps.filter(x => !x.ok);
  if (bad.length) { V.className = 'no'; V.append(el('b', '', 'It does not fit'), ...bad.map(x => el('p', '', `Clause ${x.sec}: ${x.error}`))); } else {
    const f = E.lint(r, L.law), t = E.test(L.tests, r, L.law), fell = t.filter(x => !x.ok);
    won = !!st.g(r, f, t);
    V.className = won ? 'ok' : 'mid';
    V.append(el('b', '', won ? 'Done' : 'It fits, but not yet'), el('p', '', won ? st.yes : st.no));
    const u = el('ul', 'plain');
    f.forEach(x => { const li = el('li'); li.append(el('b', '', x.kind === 'ratify' ? 'States ' : 'loose end '), x.text); u.append(li); });
    fell.forEach(x => { const li = el('li'); li.append(el('b', '', 'test falls '), x.d); u.append(li); });
    if (u.children.length) O.append(u);
  }
  for (const [id, now] of Object.entries(r.after)) {
    const p = el('p', 'law df'), was = L.law[id];
    if (now == null) p.append(el('del', '', was.length > 500 ? was.slice(0, 500) + ' …' : was)); else if (was == null) p.append(el('ins', '', now)); else E.diff(was, now).forEach(([w, k]) => p.append(k === 'same' ? (w.length > 300 ? w.slice(0, 120).replace(/\S*$/, '') + '… ' + w.slice(-150).replace(/^\S*\s/, '') : w) : el(k === 'old' ? 'del' : 'ins', '', w)));
    O.append(el('h3', '', `Article ${id}, ${r.titles[id] || L.titles[id] || ''}`), p);
  }
  if (won && !done.has(i)) { done.add(i); try { localStorage.setItem('learn', JSON.stringify([...done])); } catch { /* fine */ } tabs(); }
  $('lnext').disabled = !won && i < S.length - 1;
  paint(bad.map(x => x.at));
}
function go(k) {
  i = k;
  $('lt').textContent = S[k].t;
  $('lx').replaceChildren(...S[k].x.map(p => el('p', '', p)));
  $('lnext').textContent = k < S.length - 1 ? 'Next step' : 'Write your own';
  ta.value = S[k].s;
  tabs();
  check();
}
$('lnext').onclick = () => { if (i < S.length - 1) { go(i + 1); scrollTo({top: 0}); } else location.href = '../../write/'; };
$('lhint').onclick = () => { ta.value = S[i].a; check(); };
$('lreset').onclick = () => go(i);
ta.oninput = check;
go([...S.keys()].find(k => !done.has(k)) ?? 0);
