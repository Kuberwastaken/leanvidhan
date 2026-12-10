import * as X from './engine.js';
import {el, get, up} from './viz.js';
const box = document.getElementById('after'), [L, src] = await Promise.all([get('law.json'), fetch(`${up}src/${box.dataset.bill}.lean`).then(r => r.text())]);
const r = X.enact(X.parse(src), L.law, L.since);
for (const [id, now] of Object.entries(r.after)) {
  const d = el('details'), s = el('summary'), p = el('p', 'law df'), was = L.law[id];
  s.append(el('h3', '', `Article ${id}`), el('span', 'k', r.titles[id] || L.titles[id] || ''));
  if (was == null) p.append(el('ins', '', now)); else X.diff(was, now).forEach(([w, k]) => p.append(k === 'same' ? w : el(k === 'old' ? 'del' : 'ins', '', w)));
  d.append(s, p);
  box.append(d);
}
box.querySelector('details').open = true;
