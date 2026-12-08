import {el} from './viz.js';
const $ = i => document.getElementById(i), R = [...document.querySelectorAll('#ll .lr')], H = [...document.querySelectorAll('.lp8')], txt = R.map(r => r.textContent.toLowerCase());
const F = [['All', ''], ['Never changed', 'same'], ['Changed most', 'many'], ['Added later', 'new'], ['Gone', 'gone'], ['With a fault', 'fault']];
let f = '';
const run = () => {
  const s = $('lq').value.trim().toLowerCase();
  let n = 0;
  R.forEach((r, i) => { const on = (!f || r.dataset.f.split(' ').includes(f)) && (!s || (/^\d/.test(s) ? r.firstChild.textContent.toLowerCase().startsWith(s) : txt[i].includes(s))); r.hidden = !on; n += on; });
  H.forEach(h => { let e = h.nextElementSibling, any = false; while (e && !e.classList.contains('lp8')) { any ||= !e.hidden; e = e.nextElementSibling; } h.hidden = !any; });
  $('lcount').textContent = n === R.length ? '' : `${n} of ${R.length}`;
};
const B = F.map(([t, k]) => { const b = el('button', '', t); b.onclick = () => { f = k; B.forEach(x => x.setAttribute('aria-pressed', x === b)); run(); }; $('lf').append(b); return b; });
B[0].setAttribute('aria-pressed', true);
$('lq').oninput = run;
/* a line down the page at the day you point to */
const L = $('lv'), T0 = Date.UTC(1950, 0, 26), T1 = Date.UTC(2026, 4, 1);
$('ll').onpointermove = e => { const t = document.querySelector('.lhd .tk').getBoundingClientRect(), x = e.clientX - t.left, on = x >= 0 && x <= t.width && e.pointerType === 'mouse'; L.hidden = !on; if (!on) return; const p = $('ll').parentElement.getBoundingClientRect(); L.style.left = e.clientX - p.left + 'px'; L.firstChild.style.top = e.clientY - p.top - 26 + 'px'; L.firstChild.textContent = new Date(T0 + x / t.width * (T1 - T0)).toLocaleDateString('en-GB', {month: 'short', year: 'numeric'}); };
$('ll').onpointerleave = () => { L.hidden = true; };
