/* The charts that are not on the home page. */
import {get} from './viz.js';
import * as G from './graphs.js';
import * as F from './figures.js';
import {beside} from './float.js';
const $ = i => document.getElementById(i), [D, law] = await Promise.all(['data.json', 'law.json'].map(get));
[['size', 'zsay'], ['cit', 'cits', {keep: true}], ['heat', 'hts']].forEach(([a, b, o]) => beside($(a), $(b), o));
for (const f of [() => F.heat(D), () => F.cites(), () => G.size(), () => G.voice(), () => F.count(D, law)]) (async () => f())().catch(e => console.error(e));
const ptrs = [...document.querySelectorAll('.ptr')], place = () => ptrs.forEach(p => { const n = p.nextElementSibling, i = p.firstElementChild; i.style.left = p.dataset.x * 100 + '%'; i.style.top = p.dataset.y * n.offsetHeight + 'px'; });
ptrs.forEach(p => ['pointerenter', 'pointerdown'].forEach(e => p.nextElementSibling.addEventListener(e, () => p.classList.add('gone'), {once: true})));
place();
addEventListener('resize', place);
if (location.hash.length > 1) document.getElementById(location.hash.slice(1))?.scrollIntoView();
