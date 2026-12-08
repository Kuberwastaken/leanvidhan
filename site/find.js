import {el, get} from './viz.js';
const L = await get('law.json'), q = document.getElementById('q'), H = document.getElementById('hits');
q.oninput = () => {
  const s = q.value.trim().toLowerCase();
  H.textContent = '';
  if (!s) return;
  const R = Object.keys(L.law).map(i => { const t = (L.titles[i] || '').toLowerCase(), w = (L.law[i] || '').toLowerCase(), k = w.indexOf(s); return [i, i.toLowerCase() === s ? 0 : i.toLowerCase().startsWith(s) ? 1 : t.includes(s) ? 2 : s.length > 2 && k >= 0 ? 3 : 9, k]; }).filter(r => r[1] < 9).sort((a, b) => a[1] - b[1]);
  R.slice(0, 40).forEach(([i, , k]) => {
    const a = el('a'), t = L.law[i] || '';
    a.href = i + '/';
    a.append(el('b', '', i), ' ', L.titles[i] || '');
    if (k >= 0 && s.length > 2) { const x = el('span', 'k'); x.append('… ' + t.slice(Math.max(0, k - 50), k).replace(/\n/g, ' '), el('mark', '', t.slice(k, k + s.length)), t.slice(k + s.length, k + s.length + 60).replace(/\n/g, ' ') + ' …'); a.append(x); }
    H.append(a);
  });
  H.append(el('p', 'k', R.length ? `${R.length} article${R.length > 1 ? 's' : ''}` : 'Nothing found'));
};
