/* Search from any page: the button, or the / key. Titles first, then the words of every article. */
import {el, get, up} from './viz.js';
const b = document.getElementById('sb');
let D, X, L, sel = 0;
const score = (x, s) => { const n = x[1].toLowerCase(), d = x[2].toLowerCase(); if (n === s) return 0; const k = n.startsWith(s) ? 1 : n.includes(s) ? 2 : d.includes(s) ? 3 : 9; return k === 9 ? 9 : k + ({Theorem: 5, Fault: 3}[x[0]] || 0); };
async function open() {
  if (!D) {
    D = el('dialog', 'sd');
    D.setAttribute('aria-label', 'Search');
    D.append(Object.assign(el('input'), {type: 'search', placeholder: '21, speech, ordinance, Rajpramukh', autocomplete: 'off', ariaLabel: 'Search'}), el('div', 'sr'));
    document.body.append(D);
    D.onclick = e => { if (e.target === D) D.close(); };
    D.firstChild.oninput = show;
    D.onkeydown = e => {
      const A = [...D.querySelectorAll('.sr a')];
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(0, Math.min(A.length - 1, sel + (e.key === 'ArrowDown' ? 1 : -1))); mark(A); } else if (e.key === 'Enter' && e.target === D.firstChild && A[sel]) { e.preventDefault(); A[sel].click(); }
    };
  }
  if (!D.open) D.showModal();
  D.firstChild.select();
  if (!X) { [X, L] = await Promise.all([get('search.json'), get('law.json')]); show(); }
}
const mark = A => { A.forEach((a, i) => a.classList.toggle('on', i === sel)); A[sel]?.scrollIntoView({block: 'nearest'}); };
function show() {
  const R = D.lastChild, s = D.firstChild.value.trim().toLowerCase().replace(/^(article|art\.?) (?=\d)/, '');
  R.textContent = '';
  sel = 0;
  if (!X) { R.append(el('p', 'k', 'Loading')); return; }
  if (!s) { R.append(el('p', 'k', 'Articles, cases, faults, bills, theorems, and the words of the Constitution.')); return; }
  const add = (kind, name, what, url, snip) => { const a = el('a'); a.href = up + url; a.append(el('span', 'k', kind), el('b', '', name), what ? el('span', 'sw', what) : ''); if (snip) a.append(snip); a.onclick = () => D.close(); R.append(a); };
  const T = X.map(x => [score(x, s), x]).filter(r => r[0] !== 9).sort((a, b) => a[0] - b[0]).slice(0, 14), had = new Set(T.map(r => r[1][3]));
  T.forEach(([, x]) => add(...x));
  if (s.length > 2) {
    const raw = D.firstChild.value.trim();
    let n = 0;
    for (const i in L.law) {
      const t = L.law[i] || '', k = t.toLowerCase().indexOf(s);
      if (k < 0 || had.has(`law/${i}/`) || ++n > 12) continue;
      const p = el('span', 'sn');
      p.append('… ' + t.slice(Math.max(0, k - 40), k).replace(/\n/g, ' '), el('mark', '', t.slice(k, k + s.length)), t.slice(k + s.length, k + s.length + 60).replace(/\n/g, ' ') + ' …');
      add('In the text', i, L.titles[i], `law/${i}/`, p);
    }
    add('Ask', `“${raw}”`, 'on every day since 1950', 'docs/ask/#q=' + encodeURIComponent(raw));
  }
  if (!R.children.length) R.append(el('p', 'k', 'Nothing found'));
  mark([...R.querySelectorAll('a')]);
}
b.onclick = open;
/* dark unless you choose light */
const th = document.getElementById('th');
th.onclick = () => { const d = document.documentElement.dataset.theme !== 'dark'; if (d) document.documentElement.dataset.theme = 'dark'; else delete document.documentElement.dataset.theme; try { localStorage.look = d ? 'dark' : 'light'; } catch { /* private window */ } dispatchEvent(new Event('theme')); };
if (innerWidth < 1080) document.querySelector('.dn')?.removeAttribute('open');
addEventListener('keydown', e => { if ((e.key === '/' && !e.ctrlKey && !e.metaKey && !/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) || (e.key.toLowerCase() === 'k' && (e.ctrlKey || e.metaKey))) { e.preventDefault(); open(); } });

/* the menu, on phones */
{
  const m = document.getElementById('mb'), t = m?.closest('.top');
  if (m) {
    const set = o => { t.classList.toggle('open', o); m.setAttribute('aria-expanded', o); m.setAttribute('aria-label', o ? 'Close the menu' : 'Menu'); };
    m.onclick = () => set(!t.classList.contains('open'));
    t.querySelectorAll('nav a').forEach(a => a.addEventListener('click', () => set(false)));
    addEventListener('keydown', e => { if (e.key === 'Escape') set(false); });
  }
}

/* the star count, live: the page is built with the count of that day, and the browser asks GitHub for today's, at most once an hour */
{
  const g = document.querySelector('.gh');
  if (g) {
    const show = n => { if (!n) return; let b = g.querySelector('b'); if (!b) { b = document.createElement('b'); g.append(b); } b.textContent = n >= 1000 ? (n / 1000).toFixed(1).replace('.0', '') + 'k' : n; };
    let c = null;
    try { c = JSON.parse(localStorage.stars8 || 'null'); } catch { /* private window */ }
    if (c) show(c.n);
    if (!c || Date.now() - c.t > 36e5)
      fetch('https://api.github.com/repos/Kuberwastaken/leanvidhan').then(r => r.ok ? r.json() : null).then(j => {
        if (!j) return; show(j.stargazers_count);
        try { localStorage.stars8 = JSON.stringify({n: j.stargazers_count, t: Date.now()}); } catch { /* private window */ }
      }).catch(() => {});
  }
}
