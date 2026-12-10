// Shared palette, type and helpers for every README visual.
// Each page calls setup(width, height, stages, draw): it exposes window.FRAMES,
// window.DURATIONS (ms per frame) and window.show(i), which redraws frame i from scratch.

const C = {
  bg: '#FBF8F3', card: '#FFFFFF', ink: '#1F2328', muted: '#5B6370', line: '#D9D3C7', faint: '#EDE8DE',
  orange: '#E5692E', orangeSoft: '#FCE3D5', blue: '#2F6FDB', blueSoft: '#DCE8FB',
  green: '#1F9158', greenSoft: '#D8F0E3', red: '#D33A2C', redSoft: '#FADBD7',
  purple: '#7357D1', purpleSoft: '#E6E0F8', yellow: '#F2B33D', yellowSoft: '#FDF0D2',
  sky: '#A8E3F5', grass: '#86C766', grassDark: '#5FA544', hill: '#A9D98C', wood: '#9A6B45',
};
const FONT = "Inter, 'DejaVu Sans', sans-serif";
const NS = 'http://www.w3.org/2000/svg';

let SVG;

function el(tag, attrs = {}, parent = SVG) {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) if (v !== undefined && v !== null) n.setAttribute(k, v);
  parent.appendChild(n);
  return n;
}

// Text: size in px, weight, fill, anchor; '\n' splits lines (line height 1.3).
function txt(x, y, s, o = {}, parent = SVG) {
  const size = o.size || 14;
  const t = el('text', {
    x, y, 'font-size': size, 'font-weight': o.weight || 400, fill: o.fill || C.ink,
    'text-anchor': o.anchor || 'start', 'font-family': FONT, opacity: o.opacity,
    'letter-spacing': o.ls, 'font-style': o.italic ? 'italic' : undefined,
  }, parent);
  String(s).split('\n').forEach((line, i) => {
    const sp = el('tspan', { x, dy: i === 0 ? 0 : size * 1.3 }, t);
    sp.textContent = line;
  });
  return t;
}

function box(x, y, w, h, o = {}, parent = SVG) {
  return el('rect', {
    x, y, width: w, height: h, rx: o.r ?? 10, fill: o.fill || C.card, stroke: o.stroke || C.line,
    'stroke-width': o.sw ?? 1.5, opacity: o.opacity, 'stroke-dasharray': o.dash,
  }, parent);
}

function g(attrs = {}, parent = SVG) { return el('g', attrs, parent); }

// Arrow from (x1,y1) to (x2,y2), optional curve control point.
function arrow(x1, y1, x2, y2, o = {}, parent = SVG) {
  const col = o.color || C.muted, sw = o.sw || 2;
  const grp = g({ opacity: o.opacity }, parent);
  const ang = o.cx !== undefined ? Math.atan2(y2 - o.cy, x2 - o.cx) : Math.atan2(y2 - y1, x2 - x1);
  const L = o.head || 9;
  const bx = x2 - Math.cos(ang) * L * 0.8, by = y2 - Math.sin(ang) * L * 0.8;
  const d = o.cx !== undefined ? `M${x1},${y1} Q${o.cx},${o.cy} ${bx},${by}` : `M${x1},${y1} L${bx},${by}`;
  el('path', { d, fill: 'none', stroke: col, 'stroke-width': sw, 'stroke-dasharray': o.dash, 'stroke-linecap': 'round' }, grp);
  const p = (a) => `${x2 - Math.cos(ang + a) * L},${y2 - Math.sin(ang + a) * L}`;
  el('path', { d: `M${x2},${y2} L${p(0.45)} L${p(-0.45)} Z`, fill: col }, grp);
  return grp;
}

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);

// Pill tag with text centred.
function pill(cx, cy, s, o = {}, parent = SVG) {
  const size = o.size || 13;
  const w = o.w || (s.length * size * 0.58 + 22);
  const grp = g({ opacity: o.opacity }, parent);
  el('rect', { x: cx - w / 2, y: cy - size, width: w, height: size * 2, rx: size, fill: o.fill || C.faint, stroke: o.stroke || 'none', 'stroke-width': 1.5 }, grp);
  txt(cx, cy + size * 0.36, s, { size, weight: o.weight || 600, fill: o.color || C.ink, anchor: 'middle' }, grp);
  return grp;
}

function check(cx, cy, r = 11, col = C.green, parent = SVG) {
  const grp = g({}, parent);
  el('circle', { cx, cy, r, fill: col }, grp);
  el('path', { d: `M${cx - r * 0.45},${cy + r * 0.02} L${cx - r * 0.1},${cy + r * 0.38} L${cx + r * 0.5},${cy - r * 0.35}`, fill: 'none', stroke: '#fff', 'stroke-width': r * 0.24, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, grp);
  return grp;
}

function cross(cx, cy, r = 11, col = C.red, parent = SVG) {
  const grp = g({}, parent);
  el('circle', { cx, cy, r, fill: col }, grp);
  const k = r * 0.38;
  el('path', { d: `M${cx - k},${cy - k} L${cx + k},${cy + k} M${cx + k},${cy - k} L${cx - k},${cy + k}`, stroke: '#fff', 'stroke-width': r * 0.24, 'stroke-linecap': 'round' }, grp);
  return grp;
}

// Title block shared by every visual.
function header(title, sub) {
  txt(32, 46, title, { size: 22, weight: 700 });
  if (sub) txt(32, 72, sub, { size: 14, fill: C.muted });
}

// stages: [{tween, hold}] ; a stage with tween n gives n frames (progress 1/n .. 1), the last held `hold` ms.
// poster: index of a stage whose finished state is shown first (2.5 s): GitHub shows frame 0 when motion is reduced.
function setup(W, H, stages, draw, tweenMs = 110, poster = null) {
  const frames = [];
  stages.forEach((st, si) => {
    const n = Math.max(1, st.tween || 1);
    for (let k = 1; k <= n; k++) frames.push({ s: si, p: k / n, ms: k === n ? (st.hold || 900) : tweenMs });
  });
  if (poster !== null) frames.unshift({ s: poster, p: 1, ms: 2500 });
  const root = document.getElementById('stage');
  window.FRAMES = frames.length;
  window.DURATIONS = frames.map((f) => f.ms);
  window.show = (i) => {
    root.replaceChildren();
    SVG = document.createElementNS(NS, 'svg');
    SVG.setAttribute('width', W); SVG.setAttribute('height', H); SVG.setAttribute('viewBox', `0 0 ${W} ${H}`);
    root.appendChild(SVG);
    el('rect', { x: 0, y: 0, width: W, height: H, fill: C.bg });
    el('rect', { x: 0.75, y: 0.75, width: W - 1.5, height: H - 1.5, rx: 0, fill: 'none', stroke: C.line, 'stroke-width': 1.5 });
    const f = frames[i];
    // P(k): progress of stage k in this frame (0 before, 1 after).
    const P = (k) => (f.s > k ? 1 : f.s < k ? 0 : f.p);
    draw(P, f.s, f);
  };
  window.show(0);
}

// ---- A small storybook page, shared by the page visuals ----
let CLIP_N = 0;
function clipTo(x, y, w, h, r = 6, parent = SVG) {
  const id = 'c' + (++CLIP_N);
  const cp = el('clipPath', { id }, parent);
  el('rect', { x, y, width: w, height: h, rx: r }, cp);
  return g({ 'clip-path': `url(#${id})` }, parent);
}

function cloudShape(cx, cy, s, kind = 0, o = {}, parent = SVG) {
  const grp = g({ opacity: o.opacity, transform: o.mirror ? `translate(${2 * cx},0) scale(-1,1)` : undefined }, parent);
  const parts = [
    [[0, 0, 1], [-0.9, 0.25, 0.7], [0.9, 0.25, 0.75]],
    [[0, 0, 0.8], [-0.7, 0.2, 0.75], [0.75, 0.1, 0.9], [1.5, 0.35, 0.55]],
    [[-0.4, 0, 0.9], [0.5, -0.1, 0.8], [0, 0.35, 0.7]],
  ][kind % 3];
  const st = o.stroke || C.ink;
  parts.forEach(([dx, dy, r]) => el('circle', { cx: cx + dx * s, cy: cy + dy * s, r: r * s, fill: '#fff', stroke: st, 'stroke-width': o.sw || 1.2 }, grp));
  parts.forEach(([dx, dy, r]) => el('circle', { cx: cx + dx * s, cy: cy + dy * s, r: r * s - (o.sw || 1.2) / 2 - 0.2, fill: '#fff' }, grp));
  return grp;
}

function mascot(cx, by, s, o = {}, parent = SVG) {
  // round bear-like mascot standing on by, s = height
  const grp = g({ opacity: o.opacity, transform: o.t }, parent);
  const r = s * 0.42, cy = by - r;
  const sw = Math.max(1, s * 0.035);
  el('circle', { cx: cx - r * 0.7, cy: cy - r * 0.8, r: r * 0.32, fill: '#E9B97E', stroke: C.ink, 'stroke-width': sw }, grp);
  el('circle', { cx: cx + r * 0.7, cy: cy - r * 0.8, r: r * 0.32, fill: '#E9B97E', stroke: C.ink, 'stroke-width': sw }, grp);
  el('ellipse', { cx, cy, rx: r * 1.05, ry: r, fill: '#E9B97E', stroke: C.ink, 'stroke-width': sw }, grp);
  el('circle', { cx: cx - r * 0.35, cy: cy - r * 0.1, r: r * 0.09, fill: C.ink }, grp);
  el('circle', { cx: cx + r * 0.35, cy: cy - r * 0.1, r: r * 0.09, fill: C.ink }, grp);
  el('ellipse', { cx, cy: cy + r * 0.25, rx: r * 0.28, ry: r * 0.18, fill: '#F6DDBB' }, grp);
  el('circle', { cx: cx - r * 0.6, cy: cy + r * 0.2, r: r * 0.12, fill: '#F29C9C', opacity: 0.8 }, grp);
  el('circle', { cx: cx + r * 0.6, cy: cy + r * 0.2, r: r * 0.12, fill: '#F29C9C', opacity: 0.8 }, grp);
  return grp;
}

function tree(cx, by, s, o = {}, parent = SVG) {
  const grp = g({ opacity: o.opacity, transform: o.t }, parent);
  const sw = Math.max(1, s * 0.03);
  el('rect', { x: cx - s * 0.07, y: by - s * 0.45, width: s * 0.14, height: s * 0.45, fill: C.wood, stroke: C.ink, 'stroke-width': sw }, grp);
  el('circle', { cx, cy: by - s * 0.68, r: s * 0.32, fill: C.grassDark, stroke: C.ink, 'stroke-width': sw }, grp);
  el('circle', { cx: cx - s * 0.1, cy: by - s * 0.76, r: s * 0.08, fill: '#7FC45E' }, grp);
  return grp;
}

function bush(cx, by, s, o = {}, parent = SVG) {
  const grp = g({ opacity: o.opacity }, parent);
  const sw = Math.max(1, s * 0.05);
  [[-0.35, 0.35], [0.35, 0.35], [0, 0.45]].forEach(([dx, r]) => el('circle', { cx: cx + dx * s, cy: by - r * s, r: r * s, fill: '#6DB350', stroke: C.ink, 'stroke-width': sw }, grp));
  [[-0.35, 0.35], [0.35, 0.35], [0, 0.45]].forEach(([dx, r]) => el('circle', { cx: cx + dx * s, cy: by - r * s, r: r * s - sw / 2, fill: '#6DB350' }, grp));
  return grp;
}

// Title on a painted shape stretched to its text: left cap, repeated loop, right cap.
function titleShape(cx, cy, w, h, label, o = {}, parent = SVG) {
  const grp = g({ opacity: o.opacity }, parent);
  const sw = o.sw || 1.2;
  el('rect', { x: cx - w / 2, y: cy - h / 2, width: w, height: h, rx: h / 2, fill: '#FFF7E8', stroke: C.ink, 'stroke-width': sw }, grp);
  if (o.slices) {
    const cap = h * 0.6;
    el('line', { x1: cx - w / 2 + cap, y1: cy - h / 2, x2: cx - w / 2 + cap, y2: cy + h / 2, stroke: C.orange, 'stroke-width': 1.4, 'stroke-dasharray': '3 2' }, grp);
    el('line', { x1: cx + w / 2 - cap, y1: cy - h / 2, x2: cx + w / 2 - cap, y2: cy + h / 2, stroke: C.orange, 'stroke-width': 1.4, 'stroke-dasharray': '3 2' }, grp);
  }
  if (label === true) {
    // text drawn as a bar: miniature pages carry no text under 13 px
    el('rect', { x: cx - w * 0.28, y: cy - h * 0.13, width: w * 0.56, height: h * 0.26, rx: h * 0.13, fill: '#C2552A' }, grp);
  } else if (label) {
    txt(cx, cy + h * 0.17, label, { size: o.size || h * 0.5, weight: 800, anchor: 'middle', fill: '#C2552A' }, grp);
  }
  return grp;
}

// The page itself. st: opacity 0..1 per layer (sky, clouds, ground, decor, title, chars, ui), wob: animation phase.
function storyPage(x, y, w, h, st, o = {}, parent = SVG) {
  const root = clipTo(x, y, w, h, o.r ?? 6, parent);
  const u = Math.min(w, h * 1.4);
  const ground = y + h * 0.74;
  el('rect', { x, y, width: w, height: h, fill: st.sky ? C.sky : '#fff', 'fill-opacity': st.sky ? 1 : 1 }, root);
  if (!st.sky) {
    // empty canvas grid
    for (let i = 1; i < 6; i++) el('line', { x1: x + (w * i) / 6, y1: y, x2: x + (w * i) / 6, y2: y + h, stroke: C.faint, 'stroke-width': 1 }, root);
  } else el('rect', { x, y, width: w, height: h, fill: C.sky, opacity: st.sky }, root);
  const ph = o.wob || 0;
  const port = w / h < 0.8; // mobile: a narrow page
  if (st.clouds) {
    if (port) {
      cloudShape(x + w * 0.18, y + h * 0.08, w * 0.07, 0, { opacity: st.clouds }, root);
      cloudShape(x + w * 0.84, y + h * 0.12, w * 0.06, 1, { opacity: st.clouds, mirror: true }, root);
      cloudShape(x + w * 0.8, y + h * 0.47, w * 0.06, 2, { opacity: st.clouds }, root);
    } else {
      cloudShape(x + w * 0.1, y + h * 0.13, u * 0.045, 0, { opacity: st.clouds }, root);
      cloudShape(x + w * 0.9, y + h * 0.13, u * 0.035, 1, { opacity: st.clouds, mirror: true }, root);
      cloudShape(x + w * 0.88, y + h * 0.47, u * 0.03, 2, { opacity: st.clouds }, root);
    }
  }
  if (st.ground) {
    const gg = g({ opacity: st.ground }, root);
    el('path', { d: `M${x},${ground} Q${x + w * 0.3},${ground - h * 0.12} ${x + w * 0.62},${ground - h * 0.02} T${x + w},${ground - h * 0.06} L${x + w},${y + h} L${x},${y + h} Z`, fill: C.hill, stroke: C.ink, 'stroke-width': 1.2 }, gg);
    el('rect', { x, y: ground + h * 0.06, width: w, height: h, fill: C.grass }, gg);
  }
  const L = port
    ? { tx: 0.2, ts: 0.3, bx: 0.85, bs: 0.06, ty: 0.24, tw: w * 0.78, uy: 0.36, uw: w * 0.56, mx: 0.58, ms: 0.2 }
    : { tx: 0.13, ts: 0.46, bx: 0.88, bs: 0.1, ty: 0.28, tw: Math.min(w * 0.5, h * 0.8), uy: 0.43, uw: Math.min(w * 0.3, h * 0.5), mx: 0.7, ms: 0.3 };
  if (st.decor) {
    const sway = Math.sin(ph * Math.PI * 2) * 4;
    tree(x + w * L.tx, ground + h * 0.04, h * L.ts, { opacity: st.decor, t: `rotate(${sway} ${x + w * L.tx} ${ground + h * 0.04})` }, root);
    bush(x + w * L.bx, ground + h * 0.06, h * L.bs, { opacity: st.decor }, root);
  }
  if (st.title) titleShape(x + w / 2, y + h * L.ty, L.tw, h * (port ? 0.1 : 0.17), true, { opacity: st.title, slices: o.slices }, root);
  if (st.chars) {
    const hop = Math.abs(Math.sin(ph * Math.PI * 2)) * h * 0.05;
    mascot(x + w * L.mx, ground + h * 0.1 - hop, h * L.ms, { opacity: st.chars }, root);
  }
  if (st.ui) {
    const bw = L.uw, bh = h * (port ? 0.06 : 0.1);
    const bg = g({ opacity: st.ui }, root);
    el('rect', { x: x + w / 2 - bw / 2, y: y + h * L.uy, width: bw, height: bh, rx: bh / 2, fill: C.orange }, bg);
    el('rect', { x: x + w / 2 - bw * 0.25, y: y + h * L.uy + bh * 0.38, width: bw * 0.5, height: bh * 0.24, rx: bh * 0.12, fill: '#fff' }, bg);
  }
  el('rect', { x, y, width: w, height: h, rx: o.r ?? 6, fill: 'none', stroke: o.frame || C.ink, 'stroke-width': o.fsw || 1.5 }, parent);
}

const ALL_LAYERS = { sky: 1, clouds: 1, ground: 1, decor: 1, title: 1, chars: 1, ui: 1 };

function checker(x, y, w, h, s = 8, parent = SVG) {
  const grp = clipTo(x, y, w, h, 6, parent);
  el('rect', { x, y, width: w, height: h, fill: '#fff' }, grp);
  for (let i = 0; i * s < w; i++) for (let j = 0; j * s < h; j++) if ((i + j) % 2) el('rect', { x: x + i * s, y: y + j * s, width: s, height: s, fill: '#ECE8E1' }, grp);
  el('rect', { x, y, width: w, height: h, rx: 6, fill: 'none', stroke: C.line, 'stroke-width': 1.2 }, parent);
  return grp;
}
