import {el, get, up, num, eraOf, ERAS} from './viz.js';
import {prepare, ask, days, theorem, START, END} from './asking.js';

const T = d => +new Date(d), X = d => (T(d) - T(START)) / (T(END) - T(START)) * 100;
const long = d => new Date(d).toLocaleDateString('en-GB', {day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'});
const nth = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
const who = b => b == null ? 'the Constitution as adopted' : typeof b === 'number' ? `the ${nth(b)} Amendment` : b;
const colour = b => `var(${ERAS[b == null ? 0 : eraOf(b)][2]})`;
export const label = id => id === 'PREAMBLE' ? 'Preamble' : id;

/** One row for each article: a bar on the days it said the words, coloured by who put them there. */
export function ribbons(box, R, pick) {
  box.textContent = '';
  if (!R.length) return;
  const ax = el('div', 'rx');
  for (let y = 1950; y <= 2020; y += 10) { const s = el('span', '', y); s.style.left = X(y === 1950 ? START : `${y}-01-01`) + '%'; ax.append(s); }
  R.forEach(r => {
    const b = el(pick ? 'button' : 'div', 'rrow'), t = el('span', 'rt2'), n = el('span', 'rn');
    n.append(el('b', '', label(r.id)), ' ' + (r.id === 'PREAMBLE' ? '' : r.title));
    r.ends.forEach((e, i) => { if (!e.on) return; const s = el('i'); s.style.left = X(e.day) + '%'; s.style.width = Math.max(.35, X(r.ends[i + 1]?.day || END) - X(e.day)) + '%'; s.style.background = colour(e.by); s.title = `${long(e.day)} to ${r.ends[i + 1] ? long(r.ends[i + 1].day) : 'today'}`; t.append(s); });
    b.append(n, t);
    if (pick) b.onclick = () => { [...box.querySelectorAll('.rrow')].forEach(x => x.setAttribute('aria-pressed', x === b)); pick(r); };
    box.append(b);
  });
  box.append(ax);
}
export const sum = (R, s) => { const now = R.filter(r => r.now).length, gone = R.length - now; return !R.length ? `No article has ever said “${s}”.` : `${now ? `${num(now)} article${now > 1 ? 's say' : ' says'} it today` : 'No article says it today'}${gone ? `, and ${num(gone)} no longer ${gone > 1 ? 'do' : 'does'}` : ''}.`; };
let P = null;
export const load = async () => { if (!P) { const [D, L] = await Promise.all([get('data.json'), get('law.json')]); P = prepare(D.arts.map(a => ({...a, title: L.titles[a.id]}))); } return P; };
/** Gone first, then changed, then the rest. */
export const order = R => [...R].sort((a, b) => (a.now - b.now) || (b.ends.length - a.ends.length) || (a.ends[0].day < b.ends[0].day ? 1 : a.ends[0].day > b.ends[0].day ? -1 : 0));

const $ = i => document.getElementById(i);
if ($('af')) {
  const Q = ['internal disturbance', 'Rajpramukh', 'socialist', 'Anglo-Indian', 'secret ballot', 'shall not be questioned in any court', 'Hindi', 'co-operative societies', 'women'];
  await load();
  let q = '';
  const show = (r, jump) => {
    const [day, t] = r.seen, i = t.indexOf(q), W = $('ow'), a = Math.max(0, i - 130), z = Math.min(t.length, i + q.length + 170);
    $('one').hidden = false;
    $('ot').textContent = r.id === 'PREAMBLE' ? 'The Preamble' : `Article ${r.id}, ${r.title}`;
    W.textContent = '';
    W.append((a ? '… ' : '') + t.slice(a, i).replace(a ? /^\S*\s/ : /^$/, ''), el('mark', '', q), t.slice(i + q.length, z).replace(z < t.length ? /\s\S*$/ : /$^/, '') + (z < t.length ? ' …' : ''));
    $('oe').textContent = '';
    r.ends.forEach(e => { const li = el('li'); li.append(el('b', '', long(e.day)), e.on ? (e.by == null ? ': there from the start' : `: put in by ${who(e.by)}`) : `: gone, by ${who(e.by)}`); $('oe').append(li); });
    if (r.now) $('oe').append(el('li', 'k', 'Still there.'));
    $('og').href = `${up}law/${r.id}/#${day}`;
    $('op').href = `${up}law/${r.id}/`;
    $('oth').textContent = theorem(r, q);
    if (jump) $('one').scrollIntoView({block: 'nearest'});
  };
  const run = s => {
    q = s;
    $('aq').value = s;
    $('one').hidden = true;
    [...$('tryq').children].forEach(b => b.setAttribute('aria-pressed', b.textContent === s));
    if (!s.trim()) { $('rib').textContent = ''; $('sum').textContent = 'Type some words.'; return; }
    history.replaceState(null, '', '#q=' + encodeURIComponent(s));
    const R = order(ask(P, s)), now = R.filter(r => r.now).length, gone = R.length - now, born = R.filter(r => r.ends[0].day === START).length, cap = 60;
    $('sum').textContent = !R.length ? `No article has ever said “${s}”.` : `${now ? `${num(now)} article${now > 1 ? 's say' : ' says'} it today` : 'No article says it today'}${gone ? `, and ${num(gone)} no longer ${gone > 1 ? 'do' : 'does'}` : ''}. ${born ? `It was in ${num(born)} on the first day.` : `The first to say it was ${who([...R].sort((a, b) => a.ends[0].day < b.ends[0].day ? -1 : 1)[0].ends[0].by)}.`}${R.length > cap ? ` The first ${cap} are shown.` : ''}`;
    ribbons($('rib'), R.slice(0, cap), r => show(r, true));
    if (R.length) { $('rib').firstChild.setAttribute('aria-pressed', true); show(R[0]); }
  };
  Q.forEach(x => { const b = el('button', '', x); b.onclick = () => run(x); $('tryq').append(b); });
  $('af').onsubmit = e => { e.preventDefault(); run($('aq').value); };
  let tm;
  $('aq').oninput = () => { clearTimeout(tm); tm = setTimeout(() => run($('aq').value), 250); };
  $('oc').onclick = async () => { try { await navigator.clipboard.writeText(`import Leanvidhan.Model.Days\nimport Leanvidhan.Const\nnamespace Vidhan\n\n${$('oth').textContent}\n\nend Vidhan\n`); $('oc').textContent = 'Copied'; } catch { $('oc').textContent = 'Select and copy it'; } setTimeout(() => { $('oc').textContent = 'Copy it'; }, 1600); };
  const from = () => { const h = /^#q=(.+)/.exec(location.hash); try { return h ? decodeURIComponent(h[1]) : Q[0]; } catch { return Q[0]; } };
  addEventListener('hashchange', () => run(from()));
  run(from());
}
