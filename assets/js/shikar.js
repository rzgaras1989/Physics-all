// تەختەی شیکار — handwriting board player + recorder (teacher only).
// Pages come from shikar-gen.js: { w, h, phase, dur, steps, marks, toks, val (time per pixel), ink (RGBA per pixel) }.
import { icon } from './icons.js';
import { $, $$, h, esc, toast, confirmBox } from './ui.js';
import { generate, MAX_PAGES } from './shikar-gen.js';
import { settings } from './store.js';
import { getFont, setFont, fontChips, BOARD } from './shikar-fonts.js';
import { drawAnim, animRest } from './anim.js';
import { mountSim, simIcon } from './shikar-sim.js';

const VW = 1080, VH = 1920;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const PEN_COLORS = ['#0b7a3b', '#e0262f', '#111827'];   // dark green, red, black
const SVG = {
  hand: '<svg viewBox="0 0 24 24"><path d="M18 11V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2"/><path d="M14 10V4a2 2 0 0 0-2-2 2 2 0 0 0-2 2v2"/><path d="M10 10.5V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></svg>',
  pen: '<svg viewBox="0 0 24 24"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/><path d="m15 5 4 4"/></svg>',
  undo: '<svg viewBox="0 0 24 24"><path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/></svg>',
  trash: '<svg viewBox="0 0 24 24"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></svg>',
  full: '<svg viewBox="0 0 24 24"><path d="M8 3H5a2 2 0 0 0-2 2v3"/><path d="M21 8V5a2 2 0 0 0-2-2h-3"/><path d="M3 16v3a2 2 0 0 0 2 2h3"/><path d="M16 21h3a2 2 0 0 0 2-2v-3"/></svg>',
  gauge: '<svg viewBox="0 0 24 24"><circle cx="12" cy="13.5" r="7.5"/><path d="M12 9.5v4l2.5 2M9.5 2.5h5"/></svg>',
  step: '<svg viewBox="0 0 24 24"><path d="M9 4v11M15 4v11"/><path d="M4 20h16"/></svg>',
  play: '<svg viewBox="0 0 24 24"><path d="M7 4.5v15l13-7.5z" fill="currentColor" stroke="none"/></svg>',
  tab: '<svg viewBox="0 0 24 24"><rect x="2.5" y="5" width="19" height="14" rx="2.2"/><path d="M16 5v14"/></svg>',
  phone: '<svg viewBox="0 0 24 24"><rect x="7" y="2.5" width="10" height="19" rx="2.2"/><path d="M7 16.5h10"/></svg>',
  more: '<svg viewBox="0 0 24 24"><circle cx="5" cy="12" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="19" cy="12" r="1.6"/></svg>',
};
const STAGES = { font: 'فۆنتەکان…', layout: 'دانانی بابەتەکە…', images: 'وێنەکان…', snap: 'دابەشکردن بە سەر پەڕەکاندا…', raster: 'کێشانی پەڕە', pen: 'دیاریکردنی جووڵەی قەڵەم' };
const TURN = 0;     // pages follow each other without a pause or a band: the board is one long sheet
const BREAK = '#343c52';   // what is behind the sheet (only seen when the sheet is narrower than the screen)

// ---------- hold-to-snap: a hand-drawn line / rectangle / circle / triangle becomes the neat shape when the finger rests
const HOLD_MS = 700;
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
function dpLine(pts, eps) {                       // Douglas–Peucker on an open polyline (returns the kept points)
  if (pts.length < 3) return pts.slice();
  const a = pts[0], b = pts[pts.length - 1], dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
  let k = -1, md = 0;
  for (let i = 1; i < pts.length - 1; i++) {
    const d = Math.abs((pts[i].x - a.x) * dy - (pts[i].y - a.y) * dx) / len;
    if (d > md) { md = d; k = i; }
  }
  if (md <= eps) return [a, b];
  return dpLine(pts.slice(0, k + 1), eps).slice(0, -1).concat(dpLine(pts.slice(k), eps));
}
function distSeg(p, a, b) {
  const dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy;
  const u = l2 ? clamp(((p.x - a.x) * dx + (p.y - a.y) * dy) / l2, 0, 1) : 0;
  return Math.hypot(p.x - a.x - u * dx, p.y - a.y - u * dy);
}
const meanDistPoly = (pts, V) => {
  let s = 0;
  for (const p of pts) { let m = 1e9; for (let i = 0; i < V.length; i++) m = Math.min(m, distSeg(p, V[i], V[(i + 1) % V.length])); s += m; }
  return s / pts.length;
};
export function recognizeShape(pts) {
  const n = pts.length;
  if (n < 8) return null;
  let L = 0, x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (let i = 0; i < n; i++) {
    if (i) L += dist(pts[i - 1], pts[i]);
    x0 = Math.min(x0, pts[i].x); x1 = Math.max(x1, pts[i].x); y0 = Math.min(y0, pts[i].y); y1 = Math.max(y1, pts[i].y);
  }
  const w = x1 - x0, h = y1 - y0, diag = Math.hypot(w, h);
  if (L < 110 || diag < 60) return null;                                   // dots and tiny ticks stay as they are
  const a = pts[0], b = pts[n - 1], dse = dist(a, b);
  if (dse >= 0.16 * L) {                                                   // open stroke: a straight line?
    let dev = 0;
    for (const p of pts) dev = Math.max(dev, distSeg(p, a, b));
    if (dse < 90 || dev > 0.07 * dse) return null;
    let e = { x: b.x, y: b.y };
    const ang = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI, m = ((ang % 90) + 90) % 90;
    if (m < 6 || m > 84) { if (Math.abs(b.x - a.x) > Math.abs(b.y - a.y)) e.y = a.y; else e.x = a.x; }   // horizontal / vertical
    return [{ x: a.x, y: a.y }, e];
  }
  // closed stroke: ellipse, rectangle or polygon — the one that fits the drawing best wins
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, rx = w / 2 || 1, ry = h / 2 || 1;
  let ee = 0;
  for (const p of pts) ee += Math.abs(Math.hypot((p.x - cx) / rx, (p.y - cy) / ry) - 1);
  ee = ee / n * (rx + ry) / 2 / diag;                                     // as a share of the size
  let er = 0;
  for (const p of pts) er += Math.min(Math.abs(p.x - x0), Math.abs(p.x - x1), Math.abs(p.y - y0), Math.abs(p.y - y1));
  er = er / n / diag;
  // corners: simplify the closed path
  let far = 0, fd = 0;
  for (let i = 1; i < n; i++) { const d = dist(pts[0], pts[i]); if (d > fd) { fd = d; far = i; } }
  const eps = 0.045 * diag;
  let V = dpLine(pts.slice(0, far + 1), eps).slice(0, -1).concat(dpLine(pts.slice(far).concat([pts[0]]), eps).slice(0, -1));
  for (let again = true; again && V.length > 3;) {                         // a vertex on a straight run or too close to the next one is no corner
    again = false;
    for (let i = 0; i < V.length; i++) {
      const p = V[(i + V.length - 1) % V.length], c = V[i], q = V[(i + 1) % V.length];
      const a1 = Math.atan2(c.y - p.y, c.x - p.x), a2 = Math.atan2(q.y - c.y, q.x - c.x);
      let turn = Math.abs(a2 - a1) * 180 / Math.PI; if (turn > 180) turn = 360 - turn;
      if (turn < 24 || dist(c, q) < 0.1 * diag) { V.splice(i, 1); again = true; break; }
    }
  }
  const ep = V.length >= 3 && V.length <= 6 ? meanDistPoly(pts, V) / diag : 9;
  const asRect = er < 0.03 && er < 0.7 * ee;                              // rounded corners are fine: it hugs the bounding box much closer than an ellipse
  const asCircle = !asRect && ee < 0.034 && (V.length > 4 || ee < ep);
  if (asCircle) {
    const out = [];
    if (Math.abs(rx - ry) / Math.max(rx, ry) < 0.14) { const r = (rx + ry) / 2; for (let k = 0; k <= 72; k++) out.push({ x: cx + r * Math.cos(k / 72 * 2 * Math.PI), y: cy + r * Math.sin(k / 72 * 2 * Math.PI) }); }
    else for (let k = 0; k <= 72; k++) out.push({ x: cx + rx * Math.cos(k / 72 * 2 * Math.PI), y: cy + ry * Math.sin(k / 72 * 2 * Math.PI) });
    return out;
  }
  if (asRect) {                                                           // sides along the page: an exact rectangle (square when nearly equal)
    let X0 = x0, X1 = x1, Y0 = y0, Y1 = y1;
    if (Math.abs(w - h) / Math.max(w, h) < 0.1) { const m = (w + h) / 2; X0 = cx - m / 2; X1 = cx + m / 2; Y0 = cy - m / 2; Y1 = cy + m / 2; }
    return [{ x: X0, y: Y0 }, { x: X1, y: Y0 }, { x: X1, y: Y1 }, { x: X0, y: Y1 }, { x: X0, y: Y0 }];
  }
  if (V.length >= 3 && V.length <= 6 && ep < 0.032) return V.concat([V[0]]).map((p) => ({ x: p.x, y: p.y }));
  return null;
}

let live = null;   // the one board that can be open
function css() {
  if (document.getElementById('sk-css')) return;
  document.head.appendChild(Object.assign(document.createElement('link'), { id: 'sk-css', rel: 'stylesheet', href: new URL('../css/shikar.css', import.meta.url).href }));
}

export async function openBoard(blocks, { title = 'شیکار' } = {}) {
  if (live) return;
  css();
  const root = h(`<div class="sk" dir="rtl"></div>`);
  document.body.appendChild(root);
  document.body.classList.add('sk-open');
  history.pushState({ sk: 1 }, '');
  let closed = false, player = null, gen = 0;
  const close = () => {
    if (closed) return;
    closed = true;
    player?.destroy();
    root.remove();
    document.body.classList.remove('sk-open');
    live = null;
    removeEventListener('popstate', onPop);
  };
  const onPop = () => { if (!closed) tryClose(true); };
  const tryClose = async (fromPop) => {
    if (player && !(await player.canLeave())) { if (fromPop) history.pushState({ sk: 1 }, ''); return; }
    if (!fromPop && history.state?.sk) { removeEventListener('popstate', onPop); history.back(); }
    close();
  };
  addEventListener('popstate', onPop);
  live = { close: tryClose };

  const build = async (font) => {
    const my = ++gen;
    root.innerHTML = `<div class="sk-wait"><div class="sk-spin"></div><b class="sk-ws">…</b><div class="sk-bar"><i></i></div><button class="sk-x2">${icon('close')} داخستن</button></div>`;
    $('.sk-x2', root).onclick = () => tryClose();
    const st = $('.sk-ws', root), bar = $('.sk-bar i', root);
    try {
      const P = await generate(blocks, {
        font,
        onStage: (s, v, info) => {
          if (my !== gen) return;
          st.textContent = (STAGES[s] || s) + (info && info.n > 1 ? ' ' + (info.i + 1) + '/' + info.n : '');
          bar.style.width = s === 'pen' ? Math.round(20 + 80 * (v || 0)) + '%' : s === 'raster' ? Math.round(14 + 6 * (v || 0)) + '%' : ({ font: 3, layout: 6, images: 9, snap: 12 }[s] || 0) + '%';
        },
      });
      if (closed || my !== gen) return;
      $('.sk-wait', root)?.remove();
      player = mountPlayer(root, P, title, () => tryClose(), async (k) => {
        if (!(await player.canLeave())) return;
        setFont(k);
        player.destroy(); player = null;
        build(k);
      });
    } catch (e) {
      if (closed || my !== gen) return;
      console.error(e);
      st.textContent = e.message === 'toolong' ? 'یەک بلۆکی ئەم بەشە زۆر گەورەیە و لە یەک پەڕەدا جێ نابێتەوە.'
        : e.message === 'toomany' ? 'ئەم بابەتە زۆر درێژە (' + e.pages + ' پەڕە). بەشێکی کەمتر هەڵبژێرە — زۆرترین ' + MAX_PAGES + ' پەڕە.'
        : e.message === 'empty' ? 'هیچ نووسراوێک نییە بۆ تەختەکە.'
        : 'دروستکردنی لاپەڕەکە سەرکەوتوو نەبوو.';
      $('.sk-spin', root)?.remove();
    }
  };
  build(getFont());
}

function mountPlayer(host, P, title, onClose, onFont) {
  const pg = P.pages, NP = pg.length;
  // The pages are pieces of one long sheet: piece i starts where piece i-1 ends (G[i]) and is written right after it.
  const off = [], G = [];
  let D = 0, TOT = 0;
  pg.forEach((p, i) => { off.push(D); D += p.dur; G.push(TOT); TOT += p.h; });
  // Pause points (optional auto-pause): the end of a text line (1), of a block = a step (2) and of a note (3).
  // The writing stops there and goes on when I tap; during a recording the recording carries on, so I can talk.
  const SP = [];
  pg.forEach((p, i) => p.steps.forEach((x, k) => {
    if (i === NP - 1 && x > p.dur - 0.5) return;                       // not at the very end
    SP.push({ t: +(off[i] + Math.max(0, x - 0.02)).toFixed(3), lv: (p.stepLv && p.stepLv[k]) || 2 });
  }));
  SP.sort((a, b) => a.t - b.t);
  const PLV = { off: 0, line: 1, block: 2, note: 3 };
  const PNAME = { off: 'ناچالاک', note: 'دوای هەر تێبینی', block: 'دوای هەر هەنگاو', line: 'دوای هەر دێڕ' };
  let pauseMode = 'off';                                   // auto-pause is not offered any more (only the engine support stays)
  function pausePoint(t0, t1) {
    const lv = PLV[pauseMode];
    if (!lv) return null;
    let a = 0, b = SP.length;
    while (a < b) { const m = (a + b) >> 1; if (SP[m].t <= t0 + 1e-4) a = m + 1; else b = m; }
    for (let k = a; k < SP.length && SP[k].t <= t1; k++) if (SP[k].lv >= lv) return SP[k].t;
    return null;
  }
  const wrap = h(`<div class="sk-app">
    <div class="sk-stage"><canvas class="sk-cv" width="${VW}" height="${VH}"></canvas>
      <div class="sk-toast"></div>
      <div class="sk-pg" hidden></div>
      <div class="sk-hold">${SVG.step}<span>وەستا · پەنجە لەسەر تەختە بنێ بۆ بەردەوامبوون</span></div>
      <button class="sk-start">${SVG.play}<span>دەستپێکردن</span></button>
      <div class="sk-ready"><span>ڤیدیۆکە ئامادەیە</span><button class="go" data-a="save">پاشەکەوت</button><button class="go2" data-a="share">${icon('share')} ناردن</button></div>
      <button class="sk-close" aria-label="داخستن">${icon('close')}</button>
      <button class="sk-simb" aria-label="ئەنیمەیشن">${simIcon}</button>
      <button class="sk-lay" aria-label="شێوازی شاشە (مۆبایل / تابلێت)" data-pref="auto"></button>
    </div>
    <div class="sk-fonts" hidden>${fontChips(P.font)}</div>
    <div class="sk-rp"><b class="sk-badge">● 00:00</b><button class="rpause" aria-label="وەستاندنی تۆمار"></button><button class="rstop" aria-label="کۆتایی تۆمار"></button><button class="rtb" aria-label="ئامرازەکان">${SVG.more}</button></div>
    <div class="sk-tb">
      <div class="r1">
        <div class="spd" title="خێرایی (٠ = وەستان)"><button class="spm" aria-label="خاوتر">−</button><b class="spv">1×</b><button class="spp" aria-label="خێراتر">+</button></div>
        <label class="skw"><span class="tm tm-a">00:00</span><input type="range" class="seek" min="0" max="1000" step="1" value="0" aria-label="شوێنی ڤیدیۆ"><span class="tm tm-b">00:00</span></label>
      </div>
      <div class="r2">
        <span class="clrs">${PEN_COLORS.map((c, i) => `<button class="clr${i === 1 ? ' on' : ''}" data-clr="${c}" style="--c:${c}" aria-label="ڕەنگ"></button>`).join('')}</span>
        <button class="tool" aria-label="دەست / قەڵەم"><span class="t-hand">${SVG.hand}</span><span class="t-pen">${SVG.pen}</span></button>
        <button class="fontb" aria-label="فۆنت"><b>Aa</b></button>
        <button class="undo" aria-label="گەڕانەوە">${SVG.undo}</button>
        <button class="clear" aria-label="سڕینەوەی نووسینەکانی خۆت">${SVG.trash}</button>
        <button class="fs" aria-label="پڕ شاشە">${SVG.full}</button>
        <span class="gap"></span><span class="sep"></span>
        <button class="rec" aria-label="تۆمار"></button>
      </div>
    </div>
  </div>`);
  host.appendChild(wrap);
  const q = (s) => $(s, wrap);
  const cv = q('.sk-cv'), ctx = cv.getContext('2d');
  const sim = mountSim(wrap, { cv, VW, VH });

  let t = 0, playing = false, started = false, speed = 1, prevSpeed = 1;
  let view = { x: 0, y: -96, z: 1 }, follow = true, dirty = true, tool = 'hand', penColor = PEN_COLORS[1];
  let raf = 0, dead = false, cur = 0, seeLo = 0, seeHi = 0;   // seeLo..seeHi: the pieces of the sheet in view
  const SB = [[]];                             // the teacher's own pen strokes (positions on the whole sheet)
  const cs = () => SB[0];

  // ---------- where is t: piece i of the sheet and the time inside it
  function loc(x) {
    let i = 0;
    for (let k = NP - 1; k >= 0; k--) if (x >= off[k] - 1e-6) { i = k; break; }
    return { i, tp: Math.min(Math.max(0, x - off[i]), pg[i].dur), u: -1 };
  }
  const tpOf = (i) => clamp(t - off[i], 0, pg[i].dur);

  // ---------- ink: every pixel appears at its own moment (pixels are kept sorted by time)
  class Rev {
    constructor(p) {
      this.p = p;
      this.col = p.col;
      this.cv = document.createElement('canvas');
      this.cv.width = p.w; this.cv.height = p.h;
      this.g = this.cv.getContext('2d');
      this.data = this.g.createImageData(p.w, p.h);
      this.r32 = new Uint32Array(this.data.data.buffer);
      this.shown = 0; this.at = -1;
    }
    update(tp) {
      if (tp === this.at) return;
      this.at = tp;
      const { p, r32 } = this, W = p.w, Dp = p.dur;
      const qv = tp >= Dp ? 65535 : tp <= 0 ? 0 : Math.floor(tp / Dp * 65533) + 1;
      const n = p.start[Math.min(qv + 1, 65536)];
      if (n === this.shown) return;
      const a = Math.min(n, this.shown), b = Math.max(n, this.shown), add = n > this.shown;
      let x0 = W, y0 = p.h, x1 = 0, y1 = 0;
      for (let k = a; k < b; k++) {
        const pp = p.order[k], x = pp % W, y = (pp / W) | 0;
        r32[pp] = add ? this.col[k] : 0;
        if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      }
      this.g.putImageData(this.data, 0, 0, x0, y0, x1 - x0 + 1, y1 - y0 + 1);
      this.shown = n;
    }
  }
  const revs = new Map();
  function rev(i) {
    let r = revs.get(i);
    if (!r) {
      r = new Rev(pg[i]);
      revs.set(i, r);
      for (const k of [...revs.keys()]) if (k < Math.min(seeLo, cur) - 1 || k > Math.max(seeHi, cur) + 1) revs.delete(k);    // only the pages in sight and their neighbours stay in memory
    }
    return r;
  }

  // ---------- pen
  // where the last word of the page ends (the camera stays there after the pen has left the page)
  function endPos() {
    const L = loc(t);
    const K = pg[L.i].toks;
    if (!K.length) return null;
    const p = K[K.length - 1][2], n = p.length / 2;
    return { x: p[2 * n - 2], y: p[2 * n - 1] + G[L.i] };
  }
  function penPos() {
    const L = loc(t), pp = penLocal(L);
    return pp && { x: pp.x, y: pp.y + G[L.i] };
  }
  function penLocal(L) {
    const K = pg[L.i].toks, tp = L.tp;
    if (!K.length) return null;
    let lo = 0, hi = K.length - 1, i = -1;
    while (lo <= hi) { const m = (lo + hi) >> 1; if (K[m][0] <= tp) { i = m; lo = m + 1; } else hi = m - 1; }
    if (i < 0) return { x: K[0][2][0], y: K[0][2][1] };
    const [s, e, p] = K[i], n = p.length / 2;
    if (tp <= e) {
      const u = (tp - s) / Math.max(1e-6, e - s) * (n - 1);
      const j = Math.min(n - 2, Math.floor(u)), f = u - j;
      if (n < 2) return { x: p[0], y: p[1] };
      return { x: p[2 * j] + (p[2 * j + 2] - p[2 * j]) * f, y: p[2 * j + 1] + (p[2 * j + 3] - p[2 * j + 1]) * f };
    }
    if (i + 1 >= K.length) return null;
    const next = K[i + 1];
    let u = clamp((tp - e) / Math.max(1e-6, next[0] - e), 0, 1);
    u = u * u * (3 - 2 * u);
    return { x: p[2 * n - 2] + (next[2][0] - p[2 * n - 2]) * u, y: p[2 * n - 1] + (next[2][1] - p[2 * n - 1]) * u };
  }
  function drawPen(x, y) {
    ctx.save();
    // nib on the writing point, the pen leans down and to the right like a hand writing on the board:
    // its body covers only the empty space below the line
    ctx.translate(x, y);
    ctx.rotate(64 * Math.PI / 180);
    ctx.scale(.23, .23);
    ctx.shadowColor = 'rgba(0,0,0,.28)';
    ctx.shadowBlur = 14;
    ctx.shadowOffsetX = 10;
    ctx.shadowOffsetY = 12;
    const poly = (pts, c) => { ctx.beginPath(); pts.forEach(([a, b], i) => i ? ctx.lineTo(a, b) : ctx.moveTo(a, b)); ctx.closePath(); ctx.fillStyle = c; ctx.fill(); };
    poly([[0, 0], [130, -46], [130, 46]], '#d6a846');
    poly([[0, 0], [45, -6], [45, 6]], '#282828');
    poly([[130, -52], [200, -62], [200, 62], [130, 52]], '#1e1e24');
    poly([[200, -66], [830, -60], [830, 60], [200, 66]], '#223e78');
    poly([[200, -42], [830, -38], [830, -18], [200, -20]], '#6082be');
    poly([[240, -68], [270, -68], [270, 68], [240, 68]], '#d6a846');
    poly([[830, -60], [900, -34], [900, 34], [830, 60]], '#d6a846');
    ctx.restore();
  }

  // ---------- camera
  // The sheet is one long column; the view moves over it.
  const TOP = -96;                              // a little paper above the first line
  const minZ = () => Math.min(1, VH / TOT);
  function clampView() {
    const W = pg[0].w;
    const vw = VW / view.z, vh = VH / view.z;
    view.x = vw >= W ? (W - vw) / 2 : clamp(view.x, 0, W - vw);
    view.y = vh >= TOT ? (TOT - vh) / 2 : clamp(view.y, TOP, TOT - vh);
  }
  // The camera keeps still while the pen writes. Only when the pen gets near the bottom edge (or the side edge
  // when zoomed in) the view moves by half a screen — smoothly, once — and stays still again.
  let cam = null, snapCam = true, outFor = 0;
  function wantCamera(pen) {
    const P = pg[0], z = view.z, vw = VW / z, vh = VH / z;
    const my = vh * .1, mx = vw * .06, stepY = vh / 2, stepX = vw / 2, top = TOP;
    let { x, y } = view;
    if (pen.y > y + vh - my) {                                  // below the view: smallest half-screen step that shows the pen
      const k = Math.ceil((pen.y - top - vh + my) / stepY);
      y = top + k * stepY;
    } else if (pen.y < y + my * .5) {                           // above (after going back): largest step that shows the pen
      const k = Math.max(0, Math.floor((pen.y - top - my) / stepY));
      y = top + k * stepY;
    }
    if (vw < P.w) {
      // Kurdish is written from the right: the first view sits on the right edge, steps go to the left
      if (pen.x < x + mx || pen.x > x + vw - mx) {
        const base = P.w - vw;
        let best = base, bd = 1e9;
        for (let k = 0; k <= Math.ceil(base / stepX) + 1; k++) {
          const xk = Math.max(0, base - k * stepX);
          const inside = pen.x >= xk + mx && pen.x <= xk + vw - mx;
          const d = inside ? Math.abs(xk - x) : 1e6 + Math.abs(pen.x - (xk + vw / 2));
          if (d < bd) { bd = d; best = xk; }
        }
        x = best;
      }
    }
    const keep = view;
    view = { x, y, z };
    clampView();
    const out = view;
    view = keep;
    return out;
  }
  function moveCamera(dt) {
    if (cam) {
      cam.t += dt;
      const u = clamp(cam.t / cam.dur, 0, 1), e = u * u * (3 - 2 * u);
      view.x = cam.x0 + (cam.x1 - cam.x0) * e;
      view.y = cam.y0 + (cam.y1 - cam.y0) * e;
      if (u >= 1) cam = null;
      return true;
    }
    if (!follow) {
      // I moved or zoomed the page myself: it stays where I put it. But as soon as the pen has been out of sight for a moment
      // while it writes, the page comes along again.
      const pn = playing && speed > 0 && tool !== 'pen' && !gesture ? penPos() : null;
      const vw = VW / view.z, vh = VH / view.z;
      const out = pn && (pn.y > view.y + vh - vh * .06 || pn.y < view.y || pn.x < view.x || pn.x > view.x + vw);
      if (!out) { outFor = 0; return false; }
      outFor += dt;
      if (outFor < .6) return false;
      follow = true; outFor = 0;
    }
    const pen = penPos() || endPos();
    if (!pen) return false;
    const g = wantCamera(pen);
    if (Math.abs(g.x - view.x) + Math.abs(g.y - view.y) < 1) { snapCam = false; return false; }
    if (snapCam || !playing) { view.x = g.x; view.y = g.y; snapCam = false; return true; }
    cam = { x0: view.x, y0: view.y, x1: g.x, y1: g.y, t: 0, dur: .9 };
    return true;
  }

  // ---------- drawing
  // piece i of the sheet as the camera v sees it (the ruled lines run on from piece to piece)
  // the ruled paper of piece i (the whole piece, or only what is inside the current clip)
  function paper(i, p) {
    const W = p.w, H = p.h;
    const y0 = i > 0 ? 0 : -128;                          // the first piece has some margin above its top line
    ctx.fillStyle = BOARD.bg;
    ctx.fillRect(0, y0, W, H - y0 + (i < NP - 1 ? 1 : 0));
    ctx.fillStyle = BOARD.ln;
    const ph = (((pg[0].phase - G[i]) % 64) + 64) % 64;
    for (let y = ph - 64 * 3; y < H; y += 64) if (y >= y0) ctx.fillRect(0, y - 1, W, 2);
    ctx.fillStyle = BOARD.mg;
    ctx.fillRect(W - 19, y0, 2, H - y0);
  }
  // live drawings: once the pen has finished one it is repainted every frame (moving while it is "on")
  const anims = new Map();                                // 'page:index' -> { on, tm }
  const animOf = (i, k) => { const key = i + ':' + k; let a = anims.get(key); if (!a) { a = { on: false, tm: animRest(pg[i].anims[k].k), ran: false }; anims.set(key, a); } return a; };
  const animLive = (i, a) => tpOf(i) >= a.t1 - 1e-3;
  function drawAnims(i, p) {
    (p.anims || []).forEach((a, k) => {
      if (!animLive(i, a)) return;
      const st = animOf(i, k), [x0, y0, x1, y1] = a.r;
      ctx.save();
      ctx.beginPath(); ctx.rect(x0, y0, x1 - x0, y1 - y0); ctx.clip();
      paper(i, p);
      drawAnim(a.k, ctx, x0, y0, x1 - x0, y1 - y0, st.tm, { ink: '#1c1e2c', paper: '#fff' });
      ctx.restore();
    });
  }
  const anyLive = () => { for (const [key, st] of anims) { if (!st.on) continue; const [i, k] = key.split(':').map(Number); const a = pg[i]?.anims?.[k]; if (a && animLive(i, a)) return true; } return false; };
  // a tap on a finished live drawing starts / stops it
  function tapAnim(pp) {
    for (let i = 0; i < NP; i++) {
      const L = pg[i].anims || [];
      for (let k = 0; k < L.length; k++) {
        const a = L[k], [x0, y0, x1, y1] = a.r;
        if (!animLive(i, a)) continue;
        if (pp.x >= x0 && pp.x <= x1 && pp.y >= G[i] + y0 && pp.y <= G[i] + y1) { const st = animOf(i, k); st.on = !st.on; if (st.on && !st.ran) { st.ran = true; st.tm = 0; } dirty = true; return true; }
      }
    }
    return false;
  }
  function drawPage(i, tp, v) {
    const p = pg[i], W = p.w, H = p.h, z = v.z;
    ctx.setTransform(z, 0, 0, z, -v.x * z, (G[i] - v.y) * z);
    paper(i, p);
    for (const m of p.marks) {
      const k = clamp((tp - m.s) / (m.e - m.s), 0, 1);
      if (k <= 0) continue;
      const [x0, y0, x1, y1] = m.r, bh = (y1 - y0) / m.bands;
      ctx.fillStyle = m.c;
      for (let b = 0; b < m.bands; b++) {
        const w = (x1 - x0) * clamp(k * m.bands - b, 0, 1);
        if (w > 0) ctx.fillRect(b % 2 ? x0 : x1 - w, y0 + b * bh, w, bh + .6);
      }
    }
    const r = rev(i);
    r.update(tp);
    ctx.drawImage(r.cv, 0, 0);
    drawAnims(i, p);
  }
  function drawSheet(v) {
    const vh = VH / v.z;
    seeLo = NP; seeHi = 0;
    for (let i = 0; i < NP; i++) if (!(G[i] + pg[i].h < v.y - 4 || G[i] > v.y + vh + 4)) { seeLo = Math.min(seeLo, i); seeHi = Math.max(seeHi, i); }
    for (let i = seeLo; i <= seeHi; i++) drawPage(i, tpOf(i), v);
    ctx.setTransform(v.z, 0, 0, v.z, -v.x * v.z, -v.y * v.z);
    ctx.lineCap = ctx.lineJoin = 'round';
    ctx.lineWidth = 7;
    for (const st of SB[0]) {
      ctx.strokeStyle = st.color;
      ctx.beginPath();
      ctx.moveTo(st.pts[0].x, st.pts[0].y);
      for (const pt of st.pts) ctx.lineTo(pt.x + .01, pt.y);
      ctx.stroke();
    }
  }
  function draw() {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = BREAK;
    ctx.fillRect(0, 0, VW, VH);
    drawSheet(view);
    const pen = fingerPen || (t > 0 && t < D ? penPos() : null);        // my own finger moves the same pen
    if (pen) { ctx.setTransform(view.z, 0, 0, view.z, -view.x * view.z, -view.y * view.z); drawPen(pen.x, pen.y); }
    if (rec && sim.isOpen()) sim.paint(ctx);                              // the animation window goes into the video
  }

  // ---------- main loop
  let last = performance.now(), sbTimer = 0;
  const mmss = (x) => { const s = Math.max(0, Math.round(x)); return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0'); };
  wrap._sk = { sim, anims: () => pg.map((p, i) => (p.anims || []).map((a, k) => ({ r: a.r, t1: a.t1, G: G[i], on: !!anims.get(i + ':' + k)?.on, tm: anims.get(i + ':' + k)?.tm ?? null, kind: a.k }))), tapAt: (x, y) => tapAnim({ x, y }), off, D, TURN, G, TOT, SP, pauseMode: () => pauseMode, setPause: (m) => { pauseMode = m; }, holding: () => holding, zoom: (z) => { view.z = clamp(z, minZ(), 4); follow = false; cam = null; clampView(); dirty = true; return view.z; }, look: (y) => { follow = false; cam = null; view.y = y; clampView(); dirty = true; return view.y; }, pageH: () => pg.map((p) => p.h), phases: () => pg.map((p) => p.phase), pages: NP, view: () => ({ ...view }), speed: (v) => setSpeed(v), speedLabel: () => q('.spv').textContent, time: () => t, playing: () => playing, tap: () => tapToggle(), seek: (x) => jump(x), pen: () => penPos(), strokes: () => SB.map((a) => a.map((k) => k.pts.map((p) => ({ x: p.x, y: p.y })))), tool: () => tool, setTool: (k) => setTool(k) };   // for tests
  const seekEl = q('.seek'), tmA = q('.tm-a');
  let seeking = false;
  q('.tm-b').textContent = mmss(D);
  function syncTime() {
    if (!seeking) seekEl.value = Math.round(t / D * 1000);
    const x = mmss(t);
    if (tmA.textContent !== x) tmA.textContent = x;
  }
  let holding = false;
  function hold(on) { if (holding === on) return; holding = on; wrap.classList.toggle('holding', on); }
  function loop(now) {
    if (dead) return;
    const dt = Math.min(.1, Math.max(0, (now - last) / 1000));
    last = now;
    const run = playing && speed > 0 && tool !== 'pen';          // while my own pen is in use the writing waits
    if (run) {
      let nt = t + dt * speed, hit = false;
      if (holding) hold(false);
      const sp = pausePoint(t, nt);
      if (sp != null) { nt = sp; hit = true; }
      if (nt >= D) { nt = D; playing = false; dirty = true; }
      t = nt;
      syncTime();
      if (hit) { playing = false; dirty = true; hold(true); }
    }
    cur = loc(t).i;
    const moved = moveCamera(dt);
    let live = false;
    for (const [key, st] of anims) if (st.on) { const [ai, ak] = key.split(':').map(Number); const a = pg[ai]?.anims?.[ak]; if (a && animLive(ai, a)) { st.tm += dt; live = true; } }
    if (dirty || run || moved || rec || live) { draw(); dirty = false; }
    updateBadge();
    raf = requestAnimationFrame(loop);
  }

  // ---------- controls
  function jump(v) {
    if (v < t - 1e-6) anims.clear();      // going back: the drawings start again from rest
    t = clamp(v, 0, D); follow = true; dirty = true; cam = null; snapCam = true; hold(false);
    view.z = clamp(view.z, minZ(), 4);
    syncTime();
  }
  // speed: [−] value [+] steps through the ladder; 0 = the writing stops (the recording, if any, goes on)
  const LADDER = [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4, 6, 8];
  const spLabel = (x) => (x <= 0 ? 'وەستاو' : +x.toFixed(2) + '×');
  function setSpeed(x) {
    const was = speed;
    speed = Math.max(0, x);
    if (speed > 0) prevSpeed = speed;
    const sv = q('.spv');
    sv.textContent = spLabel(speed); sv.classList.toggle('z', speed === 0);
    q('.spm').disabled = speed <= 0; q('.spp').disabled = speed >= LADDER[LADDER.length - 1];
    if (was === 0 && speed > 0 && started && !rpaused && t < D) { playing = true; follow = true; }   // from 0 the writing goes on
    dirty = true;
  }
  const stepSpeed = (dir) => {
    const E = 1e-6;
    if (dir > 0 && speed <= 0) setSpeed(prevSpeed || 1);                       // from the stop the writing goes on at the speed it had
    else if (dir > 0) { const v = LADDER.find((x) => x > speed + E); if (v != null) setSpeed(v); }
    else { const c = LADDER.filter((x) => x < speed - E); if (c.length) setSpeed(c[c.length - 1]); }
  };
  q('.spm').onclick = () => stepSpeed(-1);
  q('.spp').onclick = () => stepSpeed(1);
  q('.spv').onclick = () => setSpeed(1);                // a tap on the value brings back the normal speed
  setSpeed(speed);
  // the first start comes from the «دەستپێکردن» button (or ● / a tap): the board never starts by itself
  function begin() {
    started = true; q('.sk-start').hidden = true; hold(false);
    if (speed === 0) setSpeed(prevSpeed || 1, true);
    if (t >= D - 1e-3) jump(0);
    if (tool === 'pen') setTool('hand');
    playing = true; dirty = true;
  }
  q('.sk-start').onclick = begin;
  // a tap on the board (hand mode) stops / continues the writing; at the very end it starts again from the beginning
  function tapToggle() {
    if (rpaused) return;
    if (!started) { begin(); return; }
    if (t >= D - 1e-3) { SB.forEach((a) => (a.length = 0)); view.z = 1; jump(0); begin(); return; }
    if (playing && speed > 0) playing = false;
    else { playing = true; if (speed === 0) setSpeed(prevSpeed || 1, true); }
    dirty = true;
  }
  seekEl.oninput = () => { seeking = true; started = true; q('.sk-start').hidden = true; jump(Number(seekEl.value) / 1000 * D); };
  seekEl.onchange = () => { seeking = false; };
  seekEl.addEventListener('pointerup', () => { seeking = false; });
  $$('[data-clr]', wrap).forEach((b) => b.onclick = () => {
    penColor = b.dataset.clr; $$('[data-clr]', wrap).forEach((o) => o.classList.toggle('on', o === b));
    setTool('pen');
  });
  // my own pen: the writing of the solution stops while it is in use and goes on when the hand is back
  function setTool(k) {
    const was = tool;
    tool = k; q('.tool').classList.toggle('on', k === 'pen'); dirty = true;
    if (k === 'pen' && was !== 'pen' && playing && speed > 0 && t > 0 && t < D) say('نووسینی خۆکار وەستا. بۆ بەردەوامبوون دووبارە دوگمەی قەڵەم دابگرە.', 3500);
  }
  q('.tool').onclick = () => setTool(tool === 'pen' ? 'hand' : 'pen');
  q('.undo').onclick = () => { cs().pop(); dirty = true; };
  q('.clear').onclick = () => { cs().length = 0; dirty = true; };
  q('.fontb').onclick = () => { const f = q('.sk-fonts'); f.hidden = !f.hidden; q('.fontb').classList.toggle('on', !f.hidden); };
  $$('.fchip', wrap).forEach((b) => b.onclick = () => { if (b.dataset.font !== P.font) onFont?.(b.dataset.font); else { q('.sk-fonts').hidden = true; q('.fontb').classList.remove('on'); } });
  // ---------- screen layout: two arrangements, picked from the screen (or by the button at the top)
  //   mobile / portrait : the page on top at full width, the control deck under it
  //   tablet / landscape: the page at the full height of the screen, the control deck as a column beside it
  const LAYS = ['auto', 'phone', 'tablet'];
  const LAY_NAME = { auto: 'خۆکار', phone: 'مۆبایل', tablet: 'تابلێت' };
  let layPref = (() => { try { const v = localStorage.getItem('pa.sklay'); return LAYS.includes(v) ? v : 'auto'; } catch (e) { return 'auto'; } })();
  let lastNeed = 120;
  function fit() {
    const W = host.clientWidth, Hh = host.clientHeight;
    if (!W || !Hh) return;
    const small = Math.min(W, Hh);
    const wFull = Hh * VW / VH;                                   // the page at the full height of the screen
    const room = W - wFull;                                       // what is left beside it
    const canSide = W > Hh * 1.02 && room >= 250;
    const side = layPref !== 'phone' && canSide;
    const big = layPref === 'phone' ? false : layPref === 'tablet' ? small >= 360 : small >= 600;
    wrap.classList.toggle('side', side);
    wrap.classList.toggle('big', big);
    const lb = q('.sk-lay');
    lb.dataset.pref = layPref;
    const ic = side || big ? SVG.tab : SVG.phone;
    if (lb._ic !== ic) { lb.innerHTML = ic; lb._ic = ic; }
    let w, ch, top = 0, deckw = 0, deckh = 0;
    if (side) {
      deckw = Math.round(clamp(room - 24, 250, big ? 380 : 330));
      w = Math.max(120, Math.min(W - deckw - 12, wFull));
      ch = w * VH / VW;
      top = Math.max(0, (Hh - ch) / 2);
    } else {
      // the deck needs the height of its two rows (measured, so bigger buttons on a tablet are counted too)
      const tb = getComputedStyle(q('.sk-tb')), r1 = q('.r1').offsetHeight, r2 = q('.r2').offsetHeight;
      if (r1 && r2) lastNeed = r1 + r2 + (parseFloat(tb.rowGap) || 6) + parseFloat(tb.paddingTop) + parseFloat(tb.paddingBottom) + 4;
      w = Math.max(120, Math.min(W, (Hh - lastNeed) * VW / VH));
      ch = w * VH / VW;
      deckh = Hh - ch;
    }
    cv.style.width = w + 'px';
    cv.style.height = ch + 'px';
    host.style.setProperty('--ch', (side ? Hh : ch) + 'px');
    host.style.setProperty('--deckh', (side ? Hh : deckh) + 'px');
    host.style.setProperty('--deckw', deckw + 'px');
    host.style.setProperty('--cvt', top + 'px');
    dirty = true;
  }
  q('.sk-lay').onclick = () => {
    layPref = LAYS[(LAYS.indexOf(layPref) + 1) % LAYS.length];
    try { localStorage.setItem('pa.sklay', layPref); } catch (e) { /* private mode */ }
    fit();
    say('شێوازی شاشە: ' + LAY_NAME[layPref] + (layPref === 'auto' ? ' (بەپێی شاشەکەت)' : ''), 2200);
  };
  const ro = new ResizeObserver(fit);
  ro.observe(host);
  // full screen: the close button and the page label go, the toolbar stays
  const setFull = (on) => {
    host.classList.toggle('clean', on); q('.fs').classList.toggle('on', on);
    if (on) document.documentElement.requestFullscreen?.().catch(() => {});
    else if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
  };
  q('.fs').onclick = () => setFull(!host.classList.contains('clean'));
  const onFs = () => { if (!document.fullscreenElement && host.classList.contains('clean')) { host.classList.remove('clean'); q('.fs').classList.remove('on'); } };
  document.addEventListener('fullscreenchange', onFs);
  q('.sk-close').onclick = onClose;

  // ---------- touch: drag, pinch, tap, draw
  const pts = new Map();
  let gesture = null, fingerPen = null;
  const toCanvas = (e) => { const r = cv.getBoundingClientRect(); return { x: (e.clientX - r.left) * VW / r.width, y: (e.clientY - r.top) * VH / r.height }; };
  const toPage = (c) => ({ x: view.x + c.x / view.z, y: view.y + c.y / view.z });
  const pinchInfo = () => { const [a, b] = [...pts.values()]; return { d: Math.hypot(a.x - b.x, a.y - b.y) || 1, m: { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 } }; };
  cv.addEventListener('pointerdown', (e) => {
    cv.setPointerCapture(e.pointerId);
    const c = toCanvas(e);
    pts.set(e.pointerId, c);
    if (pts.size === 1) {
      gesture = { start: c, last: c, at: performance.now(), moved: false, pinch: null, stroke: null };
      if (tool !== 'hand') { gesture.stroke = { tool, color: penColor, pts: [toPage(c)] }; cs().push(gesture.stroke); fingerPen = gesture.stroke.pts[0]; gesture.anchor = c; holdArm(gesture); }
    } else if (pts.size === 2 && gesture) {
      if (gesture.stroke && gesture.stroke.pts.length < 8) cs().pop();
      gesture.stroke = null; fingerPen = null; holdStop();
      const i = pinchInfo();
      gesture.pinch = { d: i.d, z: view.z, at: toPage(i.m) };
      follow = false;
    }
    dirty = true;
  });
  cv.addEventListener('pointermove', (e) => {
    if (!pts.has(e.pointerId) || !gesture) return;
    const c = toCanvas(e);
    pts.set(e.pointerId, c);
    if (gesture.pinch) {
      if (pts.size < 2) return;
      const i = pinchInfo(), g = gesture.pinch;
      view.z = clamp(g.z * i.d / g.d, minZ(), 4);
      view.x = g.at.x - i.m.x / view.z;
      view.y = g.at.y - i.m.y / view.z;
      clampView();
    } else {
      if (Math.hypot(c.x - gesture.start.x, c.y - gesture.start.y) > 24) gesture.moved = true;
      if (gesture.stroke) {
        const pp = toPage(c);
        fingerPen = pp;
        if (!gesture.snapped) {                                // after the shape snapped, the finger only moves the pen
          gesture.stroke.pts.push(pp);
          if (Math.hypot(c.x - gesture.anchor.x, c.y - gesture.anchor.y) > 8) { gesture.anchor = c; holdArm(gesture); }   // resting again starts the clock again
        }
      }
      else if (gesture.moved) {
        follow = false;
        view.x -= (c.x - gesture.last.x) / view.z;
        view.y -= (c.y - gesture.last.y) / view.z;
        clampView();
      }
      gesture.last = c;
    }
    dirty = true;
  });
  // the finger rests at the end of a stroke: a recognised shape replaces the shaky drawing
  let holdT = 0;
  const holdStop = () => { clearTimeout(holdT); holdT = 0; };
  const holdArm = (g) => { holdStop(); holdT = setTimeout(() => snapHold(g), HOLD_MS); };
  function snapHold(g) {
    holdT = 0;
    if (gesture !== g || !g.stroke || g.snapped) return;
    const sh = recognizeShape(g.stroke.pts);
    if (!sh) return;
    g.stroke.pts.splice(0, g.stroke.pts.length, ...sh);
    g.snapped = true;
    navigator.vibrate?.(18);
    dirty = true;
  }
  const lift = (e) => {
    if (!pts.delete(e.pointerId) || pts.size || !gesture) return;
    holdStop();
    if (e.type === 'pointerup' && tool === 'hand' && !gesture.pinch && !gesture.moved && performance.now() - gesture.at < 350) { if (!tapAnim(toPage(gesture.last))) tapToggle(); }
    gesture = null; fingerPen = null; dirty = true;
  };
  cv.addEventListener('pointerup', lift);
  cv.addEventListener('pointercancel', lift);

  // ---------- messages
  let toastTimer;
  const say = (msg, ms = 6000) => {
    const el = q('.sk-toast');
    el.textContent = msg; el.style.display = 'block';
    clearTimeout(toastTimer); toastTimer = setTimeout(() => (el.style.display = 'none'), ms);
  };
  q('.sk-toast').onclick = () => (q('.sk-toast').style.display = 'none');

  // ---------- recording: board + microphone
  // The yellow circle starts a recording (from the beginning of the board); while recording it pauses / continues
  // the recording and the writing together, so the video carries on from the same place. The toolbar hides while
  // recording and only a small pill (time, pause, stop) stays.
  let rec = null, mix = null, blob = null, ext = 'mp4', saved = true, discardOk = false, recTime = 0, recSince = 0, wake = null, rpaused = false, resumePlay = false;
  const NO_MIC = 'مایک کار ناکات. ڕێگە بە مایک بدە لە ڕێکخستنەکانی Chrome، یان بە تۆمارکەری شاشەی مۆبایلەکە تۆماری بکە.';
  const fname = () => (title || 'shikar').replace(/[^\p{L}\p{N} ._-]+/gu, '').trim().replace(/\s+/g, '-').slice(0, 60) || 'shikar';
  function updateBadge() {
    if (!rec) return;
    const s = Math.floor((recTime + (rec.state === 'recording' ? performance.now() - recSince : 0)) / 1000);
    const text = (rec.state === 'paused' ? '❚❚ ' : '● ') + String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
    if (q('.sk-badge').textContent !== text) q('.sk-badge').textContent = text;
  }
  const recUI = (on) => { wrap.classList.toggle('recing', on); wrap.classList.toggle('rpaused', on && rpaused); if (!on) wrap.classList.remove('peek'); };
  async function startRecording() {
    if (blob && !saved && !discardOk) {
      discardOk = true;
      say('ڤیدیۆی پێشوو پاشەکەوت نەکراوە. ئەگەر دەتەوێت بیسڕیتەوە، دووبارە ● دابگرە.');
      return;
    }
    if (!navigator.mediaDevices?.getUserMedia || !cv.captureStream || !window.MediaRecorder) { say(NO_MIC, 15000); return; }
    q('.rec').disabled = true;
    playing = false;                                      // the board waits for the microphone permission
    let mic;
    try { mic = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } }); }
    catch { q('.rec').disabled = false; say(NO_MIC, 15000); return; }
    try {
      const stream = cv.captureStream(30);
      try { mix = sim.mixer(mic); stream.addTrack(mix.track); }       // the microphone + the animation's own sound in one track
      catch { mix = null; mic.getAudioTracks().forEach((tr) => stream.addTrack(tr)); }
      const type = ['video/mp4;codecs=avc1.640028,mp4a.40.2', 'video/mp4;codecs=avc1.42E028,mp4a.40.2', 'video/mp4;codecs=avc1,mp4a.40.2', 'video/mp4;codecs=avc1,opus', 'video/mp4', 'video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm'].find((m) => MediaRecorder.isTypeSupported(m));
      const chunks = [];
      const r = new MediaRecorder(stream, { mimeType: type, videoBitsPerSecond: 6e6, audioBitsPerSecond: 128000 });
      r.ondataavailable = (e) => { if (e.data.size) chunks.push(e.data); };
      r.onstop = () => {
        mic.getTracks().forEach((tr) => tr.stop());
        stream.getTracks().forEach((tr) => tr.stop());
        mix?.close(); mix = null;
        wake?.release?.().catch(() => {}); wake = null;
        ext = (r.mimeType || type || '').includes('mp4') ? 'mp4' : 'webm';
        blob = new Blob(chunks, { type: 'video/' + ext });
        saved = false; rec = null; playing = false; rpaused = false; dirty = true;
        recUI(false);
        hold(false);
        q('.sk-ready span').textContent = 'ڤیدیۆکە ئامادەیە';
        q('.sk-ready').style.display = 'flex';
      };
      // from the beginning: the board starts again, with the same pen strokes cleared
      SB.forEach((a) => (a.length = 0)); view.z = 1; jump(0);
      if (speed === 0) setSpeed(prevSpeed || 1, true);
      r.start(1000);
      rec = r;
    } catch {
      mic.getTracks().forEach((tr) => tr.stop());
      mix?.close(); mix = null;
      q('.rec').disabled = false;
      say('تۆمارکردن دەستی پێ نەکرد. بە تۆمارکەری شاشەی مۆبایلەکە تۆماری بکە.', 15000);
      return;
    }
    q('.rec').disabled = false;
    blob = null; discardOk = false; recTime = 0; recSince = performance.now(); rpaused = false;
    started = true; q('.sk-start').hidden = true;
    if (tool === 'pen') setTool('hand');
    playing = true;
    q('.sk-ready').style.display = 'none';
    q('.sk-toast').style.display = 'none';
    q('.sk-fonts').hidden = true; q('.fontb').classList.remove('on');
    recUI(true);
    navigator.wakeLock?.request('screen').then((w) => { wake = w; }).catch(() => {});
  }
  function recPause() {
    if (!rec) return;
    if (rec.state === 'recording') {
      rec.pause(); recTime += performance.now() - recSince; rpaused = true;
      resumePlay = playing; playing = false;               // the writing waits too, so it continues from the same place
    } else {
      rec.resume(); recSince = performance.now(); rpaused = false;
      playing = resumePlay && t < D;
    }
    recUI(true); dirty = true;
  }
  q('.rec').onclick = () => (rec ? recPause() : startRecording());
  q('.rpause').onclick = recPause;
  q('.rstop').onclick = () => { if (rec) rec.stop(); };
  q('.rtb').onclick = () => wrap.classList.toggle('peek');
  const asFile = () => new File([blob], fname() + '.' + ext, { type: 'video/' + ext });
  $('[data-a=save]', wrap).onclick = () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = fname() + '.' + ext;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 60000);
    saved = true; q('.sk-ready span').textContent = 'پاشەکەوت کرا ✓';
    say('پاشەکەوت کرا: ' + a.download);
  };
  $('[data-a=share]', wrap).onclick = async () => {
    const f = asFile();
    try {
      if (navigator.canShare?.({ files: [f] })) { await navigator.share({ files: [f], title: title }); saved = true; q('.sk-ready span').textContent = 'ناردرا ✓'; return; }
    } catch (e) { if (e.name === 'AbortError') return; }
    say('ناردن لێرە ناکرێت. «پاشەکەوت» بکە و لە گەلەری بینێرە.');
  };

  // ---------- start
  raf = requestAnimationFrame(loop);

  dirty = true;

  return {
    async canLeave() {
      if (rec) { say('سەرەتا تۆمارکردنەکە بوەستێنە.'); return false; }
      if (blob && !saved) return confirmBox('ڤیدیۆی تۆمارکراو پاشەکەوت نەکراوە. دەتەوێت دایبخەیت و بیسڕیتەوە؟', { ok: 'بسڕەوە', danger: true });
      return true;
    },
    destroy() { dead = true; sim.destroy(); mix?.close(); wrap.remove(); cancelAnimationFrame(raf); ro.disconnect(); document.removeEventListener('fullscreenchange', onFs); wake?.release?.().catch(() => {}); if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); },
  };
}
