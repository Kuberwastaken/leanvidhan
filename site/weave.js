/* Every word the Constitution has ever had, as threads. A thread knows its article, who wrote it, the day it came and the day it went.
   A layout gives each thread a place and a colour; the loom moves them from one layout to the next. */
import {eraOf} from './viz.js';
export const ms = d => Date.UTC(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10));
export const T0 = ms('1950-01-26'), T1 = ms('2026-05-01');
const CUT = 48;

/** data.json, and spans.json for what today's words are (kinds of rule, faults). */
export function thread(D, S = {}) {
  const A = D.arts, th = [];
  let off = 0;
  A.forEach((a, ai) => {
    let L = a.a ? [{s: 0, w: a.a, b: T0, d: Infinity}] : [];
    a.o.forEach((o, k) => {
      const t = ms(o[2]), nw = {s: k + 1, w: o[6] || '', b: t, d: Infinity};
      if (o[3] === 'omit') { L.forEach(x => { if (x.d === Infinity) x.d = t; }); return; }
      if (o[3] === 'create') { L.forEach(x => { if (x.d === Infinity) x.d = t; }); L.push(nw); return; }
      const p = o[4], q = o[4] + o[5], out = [];
      let c = 0, put = false;
      for (const x of L) {
        if (x.d !== Infinity) { out.push(x); continue; }
        const a0 = c, b0 = c + x.w.length;
        c = b0;
        if (b0 <= p && !(b0 === p && p === q && false)) { out.push(x); continue; }
        if (a0 < p) out.push({...x, w: x.w.slice(0, p - a0)});
        if (a0 < q) { const m = x.w.slice(Math.max(0, p - a0), Math.min(x.w.length, q - a0)); if (m) out.push({...x, w: m, d: t}); }
        if (!put) { out.push(nw); put = true; }
        if (b0 > q) out.push({...x, w: x.w.slice(Math.max(0, q - a0))});
      }
      if (!put) out.push(nw);
      L = out.filter(x => x.w);
    });
    // the most room it ever needs
    const days = [T0, ...a.o.map(o => ms(o[2]))];
    a.max = Math.max(60, ...days.map(t => L.reduce((n, x) => n + (x.b <= t && x.d > t ? x.w.length : 0), 0)));
    a.at = off;
    off += a.max;
    a.first = th.length;
    let pos = 0;
    const sp = S[a.id] || {}, K = sp.k || [], F = sp.f || [];
    for (const x of L) {
      const act = x.s ? a.o[x.s - 1][0] : 0, live = x.d === Infinity;
      for (let i = 0; i < x.w.length; i += CUT) {
        const w = x.w.slice(i, i + CUT), mid = pos + w.length / 2, r = live ? K.find(k => k[0] <= mid && mid < k[1]) : null, f = live ? F.find(f => f[0] < pos + w.length && f[1] > pos) : null;
        th.push({a: ai, act, era: x.s ? eraOf(act) : 0, b: x.b, d: x.d, n: w.length, w, p: live ? pos : -1, k: r ? r[2] : null, f: f ? f[2] : 0});
        if (live) pos += w.length;
      }
    }
    a.last = th.length;
  });
  return {A, th, total: off, ids: Object.fromEntries(A.map((a, i) => [a.id, i]))};
}

const rgb = s => { const m = s.match(/[\d.]+/g).map(Number); return s.startsWith('color(') ? m.slice(-3).map(v => v * 255) : m.slice(0, 3); };
export function ink() {
  const p = document.body.appendChild(document.createElement('span')), C = {};
  for (const v of ['k', 'e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'bg', 'faint']) { p.style.color = `var(--${v})`; C[v] = rgb(getComputedStyle(p).color); }
  p.remove();
  C.era = [C.k, C.e1, C.e2, C.e3, C.e4, C.e5, C.e6];
  return C;
}

const VS = `#version 300 es
in vec2 q;in vec4 pa;in vec4 pb;in vec4 ca;in vec4 cb;in float dl;uniform float t;uniform vec2 r;out vec4 c;
void main(){float k=clamp((t*1.5-dl*.5),0.,1.);k=k<.5?4.*k*k*k:1.-pow(-2.*k+2.,3.)/2.;vec4 p=mix(pa,pb,k);vec2 s=(p.xy+q*p.zw)/r*2.-1.;gl_Position=vec4(s.x,-s.y,0,1);c=mix(ca,cb,k);c.rgb*=c.a;}`;
const FS = `#version 300 es
precision mediump float;in vec4 c;out vec4 o;void main(){o=c;}`;

export class Loom {
  constructor(canvas, W) {
    this.c = canvas;
    this.W = W;
    const n = this.n = W.th.length;
    this.pa = new Float32Array(n * 4); this.pb = new Float32Array(n * 4);
    this.ca = new Uint8Array(n * 4); this.cb = new Uint8Array(n * 4);
    this.dl = new Float32Array(n);
    this.t = 1;
    this.calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
    const g = this.g = canvas.getContext('webgl2', {antialias: true, premultipliedAlpha: true, alpha: true});
    if (!g) { this.x = canvas.getContext('2d'); return; }
    const sh = (k, s) => { const o = g.createShader(k); g.shaderSource(o, s); g.compileShader(o); return o; }, P = this.P = g.createProgram();
    g.attachShader(P, sh(g.VERTEX_SHADER, VS)); g.attachShader(P, sh(g.FRAGMENT_SHADER, FS)); g.linkProgram(P); g.useProgram(P);
    this.ut = g.getUniformLocation(P, 't'); this.ur = g.getUniformLocation(P, 'r');
    const buf = (name, size, type, norm, div, data) => { const b = g.createBuffer(), l = g.getAttribLocation(P, name); g.bindBuffer(g.ARRAY_BUFFER, b); g.bufferData(g.ARRAY_BUFFER, data, g.DYNAMIC_DRAW); g.enableVertexAttribArray(l); g.vertexAttribPointer(l, size, type, norm, 0, 0); g.vertexAttribDivisor(l, div); return b; };
    buf('q', 2, g.FLOAT, false, 0, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]));
    this.B = {pa: buf('pa', 4, g.FLOAT, false, 1, this.pa), pb: buf('pb', 4, g.FLOAT, false, 1, this.pb), ca: buf('ca', 4, g.UNSIGNED_BYTE, true, 1, this.ca), cb: buf('cb', 4, g.UNSIGNED_BYTE, true, 1, this.cb), dl: buf('dl', 1, g.FLOAT, false, 1, this.dl)};
    g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
  }
  size() {
    const w = this.c.clientWidth, h = this.c.clientHeight, d = Math.min(2, devicePixelRatio || 1);
    if (this.c.width !== Math.round(w * d) || this.c.height !== Math.round(h * d)) { this.c.width = Math.round(w * d); this.c.height = Math.round(h * d); }
    this.w = w; this.h = h; this.d = d;
  }
  up(...k) { const g = this.g; if (g) for (const x of k) { g.bindBuffer(g.ARRAY_BUFFER, this.B[x]); g.bufferSubData(g.ARRAY_BUFFER, 0, this[x]); } }
  draw() {
    const {g, x} = this;
    if (g) { g.viewport(0, 0, this.c.width, this.c.height); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT); g.uniform1f(this.ut, this.t); g.uniform2f(this.ur, this.w, this.h); g.drawArraysInstanced(g.TRIANGLE_STRIP, 0, 4, this.n); return; }
    x.setTransform(this.d, 0, 0, this.d, 0, 0);
    x.clearRect(0, 0, this.w, this.h);
    for (let i = 0, j = 0; i < this.n; i++, j += 4) if (this.cb[j + 3] && this.pb[j + 2]) { x.fillStyle = `rgba(${this.cb[j]},${this.cb[j + 1]},${this.cb[j + 2]},${this.cb[j + 3] / 255})`; x.fillRect(this.pb[j], this.pb[j + 1], this.pb[j + 2], this.pb[j + 3]); }
  }
  /** Where things are at this instant becomes the starting point. */
  bake() {
    if (this.t >= 1) { this.pa.set(this.pb); this.ca.set(this.cb); } else for (let i = 0; i < this.n; i++) {
      let k = Math.min(1, Math.max(0, this.t * 1.5 - this.dl[i] * .5));
      k = k < .5 ? 4 * k * k * k : 1 - (-2 * k + 2) ** 3 / 2;
      for (let j = i * 4; j < i * 4 + 4; j++) { this.pa[j] += (this.pb[j] - this.pa[j]) * k; this.ca[j] += (this.cb[j] - this.ca[j]) * k; }
    }
  }
  /** layout(put): put(i, x, y, w, h, [r,g,b], alpha, delay). Move there over `time` ms, or be there at once. */
  to(layout, time = 1300) {
    this.size();
    if (!this.w) return;
    const now = time <= 0 || this.calm || !this.g;
    if (!now) this.bake();
    const {pb, cb, dl} = this;
    layout((i, x, y, w, h, c, a = 1, e = 0) => { const j = i * 4; pb[j] = x; pb[j + 1] = y; pb[j + 2] = w; pb[j + 3] = h; cb[j] = c[0]; cb[j + 1] = c[1]; cb[j + 2] = c[2]; cb[j + 3] = a * 255; dl[i] = e; });
    cancelAnimationFrame(this.raf);
    if (now) { this.t = 1; this.up('pb', 'cb'); if (this.g) { this.pa.set(pb); this.ca.set(cb); this.up('pa', 'ca'); } this.draw(); return; }
    this.up('pa', 'pb', 'ca', 'cb', 'dl');
    const s = performance.now(), step = n => { this.t = Math.min(1, (n - s) / time); this.draw(); if (this.t < 1) this.raf = requestAnimationFrame(step); };
    this.t = 0;
    this.raf = requestAnimationFrame(step);
  }
  /** The thread under a point, or near it. */
  hit(x, y, r = 4) {
    let best = -1, bd = r + 1;
    for (let i = 0, j = 0; i < this.n; i++, j += 4) {
      if (!this.cb[j + 3] || this.pb[j + 2] < .05) continue;
      const dx = Math.max(this.pb[j] - x, 0, x - this.pb[j] - this.pb[j + 2]), dy = Math.max(this.pb[j + 1] - y, 0, y - this.pb[j + 1] - this.pb[j + 3]), d = Math.max(dx, dy);
      if (d < bd) { bd = d; best = i; if (!d) break; }
    }
    return best;
  }
}

/* ------------------------------------------------------------------ layouts */
/** One line of text, wrapped. Each article keeps its place for ever, so what moves is the law and not the page. */
export function cloth(W, w, h, t, colour) {
  const rows = Math.max(24, Math.round(h / (w < 700 ? 6.2 : 8.4))), rh = h / rows, gap = w < 700 ? 1.2 : 2.5, per = W.total / (w * rows - W.A.length * (gap + .6)), th = rh * .68;
  return put => {
    let s = 0;
    W.A.forEach((a, ai) => {
      let x = s;
      for (let i = a.first; i < a.last; i++) {
        const q = W.th[i], on = q.b <= t && q.d > t, l = on ? q.n / per : 0, row = Math.floor(x / w), cx = x - row * w, [c, al = 1, e = 0] = colour(q, i, a, ai);
        put(i, cx, row * rh + (rh - th) / 2, on ? Math.min(w - cx, l + .25) : 0, th, c, on ? al : 0, e);
        x += l;
      }
      s += a.max / per + gap;
    });
  };
}
export const clothAt = (W, w, h, ai) => { const rows = Math.max(24, Math.round(h / (w < 700 ? 6.2 : 8.4))), gap = w < 700 ? 1.2 : 2.5, per = W.total / (w * rows - W.A.length * (gap + .6)), a = W.A[ai]; return a.at / per + ai * gap; };

/** A pile for 1949 and one for each year after. Above the line, words still there; below it, words since removed. */
export function piles(W, w, h, C) {
  const Y = {}, yr = q => q.act === 0 ? 1949 : new Date(q.b).getUTCFullYear();
  W.th.forEach((q, i) => { const y = yr(q), p = Y[y] ??= {up: [], dn: [], u: 0, d: 0}; if (q.d === Infinity) { p.up.push(i); p.u += q.n; } else { p.dn.push(i); p.d += q.n; } });
  const gap = w < 700 ? 10 : 34, share = w < 700 ? .3 : .2, bw = (w * (1 - share) - gap) / 77, cw = Math.max(2, bw * .78), others = Object.entries(Y).filter(([y]) => y !== '1949').map(e => e[1]), mu = Math.max(...others.map(p => p.u)), md = Math.max(...others.map(p => p.d));
  const room = h - 46, k = Math.min(room * .94 * cw / (mu + md), room * .94 * w * share / (Y[1949].u + Y[1949].d)), bu = Math.max(mu / cw, Y[1949].u / (w * share)) * k, base = 14 + bu + (room - 14 - bu - Math.max(md / cw, Y[1949].d / (w * share)) * k) * .4;
  const X = y => y === 1949 ? 0 : w * share + gap + (y - 1950) * bw;
  const layout = put => {
    for (const y in Y) {
      const x = X(+y), W1 = y === '1949' ? w * share : cw, n = y === '1949' ? (w < 700 ? 3 : 8) : 1, lane = W1 / n, side = (L, dir) => { const top = new Array(n).fill(0); L.forEach((i, j) => { const q = W.th[i], l = j % n, hh = q.n * k / lane; put(i, x + l * lane, dir > 0 ? base - 1.5 - top[l] - hh : base + 1.5 + top[l], lane - (n > 1 ? .6 : 0), Math.max(.4, hh - .12), C.era[q.era], dir > 0 ? 1 : .42, (+y - 1949) / 77); top[l] += hh; }); };
      side(Y[y].up, 1); side(Y[y].dn, -1);
    }
  };
  return {layout, X, base, cw, bw, k, Y, share: w * share};
}

/** All the articles in a line. */
export function line(W, w, y, th, colour) {
  const gap = w < 700 ? .12 : .6, live = W.A.map(a => W.th.slice(a.first, a.last).reduce((n, q) => n + (q.d === Infinity ? q.n : 0), 0)), tot = live.reduce((a, b) => a + b, 0), per = tot / (w - gap * W.A.length), X = [];
  let s = 0;
  W.A.forEach((a, i) => { X.push([s, s + live[i] / per]); s += live[i] / per + gap; });
  return {X, layout: put => W.A.forEach((a, ai) => { let x = X[ai][0]; for (let i = a.first; i < a.last; i++) { const q = W.th[i], on = q.d === Infinity, l = on ? q.n / per : 0; put(i, x, y, on ? l + .1 : 0, th, colour(q), on ? 1 : 0, ai / W.A.length * .6); x += l; } })};
}
