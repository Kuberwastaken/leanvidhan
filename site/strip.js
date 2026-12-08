/* The strip of amendments under the cloth: a bar for each day the text changed, and a handle to drag. */
import {svg, eraOf, ERAS} from './viz.js';
import {ms, T0, T1} from './weave.js';
export const long = t => new Date(t).toLocaleDateString('en-GB', {day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'});
const nth = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
export const who = (a, acts) => a === 0 || a == null ? 'As adopted, 1949' : typeof a === 'number' ? `${nth(a)} Amendment${acts?.[a] ? `, ${acts[a]}` : ''}` : a === 'PRINT' ? 'The 2026 print' : a === 'COURT' ? 'A court order' : a;

export function strip(box, D, move) {
  const s = box.querySelector('svg'), r = box.querySelector('input'), h = box.querySelector('#hand'), lab = box.querySelector('#hday'), day = 864e5, by = {};
  D.arts.forEach(a => a.o.forEach(o => { const k = o[2] + '|' + eraOf(o[0]); by[k] = (by[k] || 0) + (o[6] || '').length + (o[5] || 0); }));
  const bars = Object.entries(by).map(([k, n]) => [ms(k.slice(0, 10)), +k.slice(11), n]);
  r.min = Math.round(T0 / day); r.max = Math.round(T1 / day); r.value = r.max;
  const X = t => (t - T0) / (T1 - T0) * 100;
  const draw = () => {
    const W = box.clientWidth, H = s.clientHeight, base = H - 20, m = Math.sqrt(Math.max(...bars.map(b => b[2])));
    s.setAttribute('viewBox', `0 0 ${W} ${H}`);
    s.textContent = '';
    for (let y = 1950; y <= 2020; y += W < 700 ? 20 : 10) { const x = X(y === 1950 ? T0 : Date.UTC(y, 0, 1)) / 100 * W; s.append(svg('text', {x, y: H - 3, class: 'tick', 'text-anchor': y === 1950 ? 'start' : 'middle'}, y)); }
    s.append(svg('line', {x1: 0, x2: W, y1: base, y2: base, class: 'hair'}));
    bars.forEach(([t, e, n]) => { const k = Math.sqrt(n) / m * (base - 4); s.append(svg('rect', {x: X(t) / 100 * W - 1.25, y: base - k, width: 2.5, height: k, style: `fill:var(${ERAS[e][2]})`})); });
  };
  r.oninput = () => move(r.value * day >= T1 - day ? T1 : r.value * day);
  return {draw, set: t => { r.value = Math.round(t / day); h.style.left = X(t) + '%'; lab.textContent = long(t); lab.style.transform = `translateX(${X(t) < 8 ? 0 : X(t) > 92 ? -100 : -50}%)`; r.setAttribute('aria-valuetext', long(t)); }};
}
