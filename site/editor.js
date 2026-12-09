/* A textarea with colours behind it. */
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
export function painter(ta, hl, min = innerWidth < 760 ? 112 : 280) {
  return marks => {
    const s = ta.value, bad = new Set(marks), re = /"(?:[^"\\]|\\.)*"?|--[^\n]*|\b(?:bill|at|where|clause|in|within|replace|with|after|insert|strike|add|substitute|create)\b|\ba\d{1,3}[A-Z]{0,2}\b/g;
    let out = '', i = 0;
    for (let m; (m = re.exec(s));) {
      const c = m[0][0] === '"' ? 's' : m[0].startsWith('--') ? 'c' : /^a\d/.test(m[0]) ? 'a' : 'k';
      out += esc(s.slice(i, m.index)) + `<span class="${c}${bad.has(m.index) ? ' bad' : ''}">${esc(m[0])}</span>`;
      i = m.index + m[0].length;
    }
    hl.innerHTML = out + esc(s.slice(i)) + '\n';
    ta.style.height = 'auto';
    ta.style.height = Math.max(min, ta.scrollHeight) + 'px';
  };
}
