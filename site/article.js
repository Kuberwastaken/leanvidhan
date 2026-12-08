/* a rule and the words it rests on light up together */
const on = (i, v) => document.querySelectorAll(`[data-r="${i}"]`).forEach(e => e.classList.toggle('hot', v));
document.querySelectorAll('[data-r]').forEach(e => { e.onmouseenter = () => on(e.dataset.r, true); e.onmouseleave = () => on(e.dataset.r, false); });
