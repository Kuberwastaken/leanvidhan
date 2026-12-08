/* One article: pick a version, and how to see it. */
import {el, up, splice} from './viz.js';
const $ = i => document.getElementById(i), D = JSON.parse($('art').textContent), V = D.v, long = d => new Date(d).toLocaleDateString('en-GB', {day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'}), eraOf = s => typeof s !== 'number' ? 6 : s <= 36 ? 1 : s <= 42 ? 2 : s <= 44 ? 3 : s <= 79 ? 4 : 5;
const real = V.map((v, i) => i).filter(i => V[i][2] !== null);
let cur = real[real.length - 1] ?? -1, mode = D.t ? 'Rules' : 'Words';
const runs = k => { let r = D.a ? [[0, D.a]] : null; D.o.slice(0, k + 1).forEach((o, i) => { r = o[3] === 'omit' ? null : o[3] === 'create' ? [[i + 1, o[6]]] : splice(r || [], o[4], o[5], i + 1, o[6]); }); return r || []; };
/** text with what edits from..to took out and put in */
const changed = (from, to) => {
  let S = runs(from).map(r => [r[1], 0]);
  if (S.length) S = [[S.map(x => x[0]).join(''), 0]];
  for (let i = from + 1; i <= to; i++) {
    const o = D.o[i];
    if (o[3] === 'omit') { S = S.filter(x => x[1] !== 1).map(x => [x[0], -1]); continue; }
    if (o[3] === 'create') { S = [...S.filter(x => x[1] !== 1).map(x => [x[0], -1]), [o[6], 1]]; continue; }
    const p = o[4], q = p + o[5], out = [];
    let c = 0, put = false;
    for (const [t, s] of S) { if (s === -1) { out.push([t, s]); continue; } const a = c, b = c + t.length; c = b; if (b <= p) { out.push([t, s]); continue; } if (a < p) out.push([t.slice(0, p - a), s]); if (a < q && s === 0) out.push([t.slice(Math.max(0, p - a), q - a), -1]); if (!put) { out.push([o[6], 1]); put = true; } if (b > q) out.push([t.slice(Math.max(0, q - a)), s]); }
    if (!put) out.push([o[6], 1]);
    S = out.filter(x => x[0]);
  }
  return S;
};
function show() {
  const last = cur === real[real.length - 1] && D.t, v = V[cur], T = $('then');
  document.querySelectorAll('#vt button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.i === cur));
  const M = ['Rules', 'Words', 'Changes', 'Lean'].filter(m => (m !== 'Rules' || last) && (m !== 'Changes' || (cur > 0 && v[4] >= 0)));
  if (!M.includes(mode)) mode = M.includes('Changes') ? 'Changes' : 'Words';
  $('vm').replaceChildren(...M.map(m => { const b = el('button', '', {Rules: 'What it does', Words: 'Who wrote it', Changes: 'What changed', Lean: 'Code'}[m]); b.setAttribute('aria-pressed', m === mode); b.onclick = () => { mode = m; show(); }; return b; }));
  if (v) {
    const k = real.indexOf(cur) + 1, s = $('vsay');
    s.replaceChildren(el('b', '', real.length > 1 ? `Version ${k} of ${real.length}` : 'One version'), el('span', '', ` ${long(v[0])} to ${v[1] === '2026-05-01' ? 'today' : long(v[1])}. `));
    if (v[2] === 0) s.append('As adopted.'); else { const a = el('a', '', v[2]); a.href = `${up}explore/${v[3]}/`; s.append(a, '.'); }
    const nx = V[cur + 1];
    if (nx && nx[2] === null) s.append(` Then removed.`);
  }
  $('today').hidden = mode !== 'Rules' && !(mode === 'Words' && !V.length);
  $('leanv').hidden = mode !== 'Lean';
  T.hidden = mode !== 'Words' && mode !== 'Changes';
  if (T.hidden || !v) return;
  const p = el('p', 'law');
  if (mode === 'Words') {
    const R = runs(v[4]), seen = new Map();
    R.forEach(([s, w]) => { const e = s ? eraOf(D.o[s - 1][0]) : 0, u = el('u', 'e' + e, w), n = s ? (typeof D.o[s - 1][0] === 'number' ? `${D.o[s - 1][0]}` : 'other') : '1949'; u.title = s ? `${typeof D.o[s - 1][0] === 'number' ? 'Amendment ' : ''}${D.o[s - 1][0]}, ${long(D.o[s - 1][2])}` : 'As adopted'; seen.set(n, [e, (seen.get(n)?.[1] || 0) + w.trim().split(/\s+/).length]); p.append(u); });
    const K = el('p', 'keys');
    [...seen].forEach(([n, [e, c]]) => { const q = el('span'); q.append(el('i', 'e' + e), n === '1949' ? `1949, ${c} words` : n === 'other' ? `other laws, ${c}` : `${n}${/1[123]$/.test(n) ? 'th' : {1: 'st', 2: 'nd', 3: 'rd'}[n % 10] || 'th'}, ${c}`); K.append(q); });
    T.replaceChildren(K, p);
  } else { p.classList.add('df'); changed(V[cur - 1][4], v[4]).forEach(([t, s]) => p.append(s ? el(s > 0 ? 'ins' : 'del', '', t) : t)); T.replaceChildren(p); }
}
document.querySelectorAll('#vt button').forEach(b => { b.onclick = () => { cur = +b.dataset.i; if (mode === 'Rules' && cur !== real[real.length - 1]) mode = 'Changes'; history.replaceState(null, '', '#' + b.dataset.d); show(); }; });
document.addEventListener('keydown', e => { if (/INPUT|TEXTAREA/.test(e.target.tagName) || e.target.closest('dialog') || !['ArrowLeft', 'ArrowRight'].includes(e.key) || e.altKey || e.metaKey || e.ctrlKey) return; const i = real.indexOf(cur) + (e.key === 'ArrowRight' ? 1 : -1); if (real[i] != null) document.querySelector(`#vt button[data-i="${real[i]}"]`).click(); });
const from = () => { const d = location.hash.slice(1); if (/^\d{4}-\d\d-\d\d$/.test(d)) { const i = V.findLastIndex(v => v[0] <= d && v[2] !== null); if (i >= 0) { cur = i; mode = cur > 0 ? 'Changes' : 'Words'; } } show(); };
addEventListener('hashchange', from);
from();
document.querySelector('.idx [aria-current]')?.scrollIntoView({block: 'center'});
scrollTo({top: 0, behavior: 'instant'});
document.querySelectorAll('[data-r]').forEach(m => { const on = v => () => document.querySelectorAll(`[data-r="${m.dataset.r}"]`).forEach(x => x.classList.toggle('hot', v)); m.onmouseenter = on(true); m.onmouseleave = on(false); });
