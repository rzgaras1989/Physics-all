// تەختەی شیکار — handwriting board player + recorder (teacher only).
// Pages come from shikar-gen.js: { w, h, phase, dur, steps, marks, toks, val (time per pixel), ink (RGBA per pixel) }.
import { icon } from './icons.js';
import { $, $$, h, esc, toast, confirmBox } from './ui.js';
import { generate } from './shikar-gen.js';
import { getFont, setFont, fontChips, BOARDS, getBoard, setBoard } from './shikar-fonts.js';

const VW = 1080, VH = 1920;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const PEN_COLORS = ['#e0262f', '#1d4ed8', '#15803d', '#111827', '#ffffff', '#ffd43b'];
const STAGES = { font: 'فۆنتەکان…', layout: 'دانانی بابەتەکە…', images: 'وێنەکان…', snap: 'دابەشکردن بە سەر پەڕەکاندا…', raster: 'کێشانی پەڕە', pen: 'دیاریکردنی جووڵەی قەڵەم' };
const TURN = 1.4;   // seconds of the page turn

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
        : e.message === 'toomany' ? 'ئەم بابەتە زۆر درێژە (' + e.pages + ' پەڕە). بەشێکی کەمتر هەڵبژێرە — زۆرترین 40 پەڕە.'
        : e.message === 'empty' ? 'هیچ نووسراوێک نییە بۆ تەختەکە.'
        : 'دروستکردنی لاپەڕەکە سەرکەوتوو نەبوو.';
      $('.sk-spin', root)?.remove();
    }
  };
  build(getFont());
}

function mountPlayer(host, P, title, onClose, onFont) {
  const pg = P.pages, NP = pg.length;
  // global timeline: every page writes for `dur` seconds, then the page is turned (TURN seconds)
  const off = [];
  let D = 0;
  pg.forEach((p, i) => { off.push(D); D += p.dur + (i < NP - 1 ? TURN : 0); });
  const steps = [...new Set(pg.flatMap((p, i) => [...(i ? [off[i]] : []), ...p.steps.map((x) => +(off[i] + x).toFixed(3))]))].sort((x, y) => x - y);
  const wrap = h(`<div class="sk-app">
    <div class="sk-stage"><canvas class="sk-cv" width="${VW}" height="${VH}"></canvas>
      <div class="sk-badge">● 00:00</div><div class="sk-toast"></div>
      <div class="sk-pg" ${NP > 1 ? '' : 'hidden'}></div>
      <div class="sk-ready"><span>ڤیدیۆکە ئامادەیە</span><button class="go" data-a="save">پاشەکەوت</button><button class="go2" data-a="share">${icon('share')} ناردن</button></div>
      <button class="sk-show">☰</button>
      <button class="sk-close" aria-label="داخستن">${icon('close')}</button>
      <div class="sk-tools">
        <button data-tool="hand" class="on" aria-label="دەست">✋</button>
        <button data-tool="pen" aria-label="قەڵەم">✏️</button>
        <button data-tool="hl" aria-label="هایلایت">🖍️</button>
        <button class="clrb" aria-label="ڕەنگی قەڵەم"><i></i></button>
        <div class="clrs" hidden>${PEN_COLORS.map((c, i) => `<button class="clr ${i ? '' : 'on'}" data-clr="${c}" style="--c:${c}" aria-label="ڕەنگ"></button>`).join('')}</div>
        <button class="undo" aria-label="گەڕانەوە">↶</button>
        <button class="clear" aria-label="سڕینەوە">🗑️</button>
      </div>
    </div>
    <div class="sk-panel">
      <div class="seekrow"><span class="tm-a">00:00</span><input type="range" class="seek" min="0" max="1000" value="0" aria-label="شوێنی نووسین"><span class="tm-b">00:00</span></div>
      <div class="row main">
        <button class="rec">● تۆمار</button>
        <button class="rpause" hidden>❚❚ تۆمار</button>
        <button class="prev" aria-label="پێشوو">⏮</button>
        <button class="play">▶</button>
        <button class="next" aria-label="داهاتوو">⏭</button>
        <button class="rate">1×</button>
        <button class="more" aria-label="ڕێکخستن">⚙</button>
      </div>
      <div class="extra" hidden>
        <div class="grid">
          <button data-opt="font"><b>Aa</b><span>فۆنت</span></button>
          <button data-opt="board"><b class="bdot"></b><span>تەختە</span></button>
          <button data-opt="speed"><b>⏱</b><span>خێرایی</span></button>
          ${NP > 1 ? '<button data-opt="pages"><b>📄</b><span>پەڕە</span></button>' : ''}
          <button class="restart"><b>↺</b><span>لە سەرەتا</span></button>
          <button class="hide"><b>⛶</b><span>شاردنەوە</span></button>
        </div>
        <div class="opt row fonts" data-for="font" hidden>${fontChips(P.font)}</div>
        <div class="opt row boards" data-for="board" hidden>${Object.entries(BOARDS).map(([k, b]) => `<button class="bsw" data-board="${k}" style="--c:${b.bg}" aria-label="${b.name}"><span>${b.name}</span></button>`).join('')}</div>
        <div class="opt row" data-for="speed" hidden><input type="range" class="speed" min="0.25" max="3" step="0.05" value="1" aria-label="خێرایی"><span class="spv">1.00×</span><button class="stepb">دێڕ بە دێڕ</button></div>
        ${NP > 1 ? `<div class="opt row" data-for="pages" hidden><button class="pgp" aria-label="پەڕەی پێشوو">›</button><b class="pgn">1 / ${NP}</b><button class="pgn2" aria-label="پەڕەی داهاتوو">‹</button></div>` : ''}
      </div>
    </div>
  </div>`);
  host.appendChild(wrap);
  const q = (s) => $(s, wrap);
  const cv = q('.sk-cv'), ctx = cv.getContext('2d');

  let t = 0, playing = false, speed = 1, stepMode = false;
  let view = { x: 0, y: -96, z: 1 }, prevView = { x: 0, y: -96, z: 1 }, follow = true, dirty = true, tool = 'hand', penColor = PEN_COLORS[0];
  let raf = 0, dead = false, focus = 0;
  let board = getBoard();
  const T = () => BOARDS[board];
  const SB = pg.map(() => []);                 // the teacher's own pen strokes, per page
  const cs = () => SB[focus];

  // ---------- where is t: page i, time inside the page tp, page-turn progress u (-1 when not turning)
  function loc(x) {
    let i = 0;
    for (let k = NP - 1; k >= 0; k--) if (x >= off[k] - 1e-6) { i = k; break; }
    const tp = x - off[i];
    return tp > pg[i].dur && i < NP - 1 ? { i, tp: pg[i].dur, u: Math.min(1, (tp - pg[i].dur) / TURN) } : { i, tp: Math.min(tp, pg[i].dur), u: -1 };
  }

  // ---------- ink: every pixel appears at its own moment (pixels are kept sorted by time)
  // on a dark board the dark ink becomes chalk: grey / black -> white, colours stay but get lighter
  function chalk(col) {
    const out = new Uint32Array(col.length);
    for (let i = 0; i < col.length; i++) {
      const c = col[i];
      let r = c & 255, g = (c >>> 8) & 255, b = (c >>> 16) & 255;
      const a = c >>> 24, mx = Math.max(r, g, b), mn = Math.min(r, g, b), L = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
      if ((mx - mn) < 64) { if (L < .85) { r = g = b = 244; } }
      else { const t = Math.min(.8, .62 * (1 - L) + .22); r += (255 - r) * t; g += (255 - g) * t; b += (255 - b) * t; }
      out[i] = (r | 0) | ((g | 0) << 8) | ((b | 0) << 16) | (a << 24);
    }
    return out;
  }
  class Rev {
    constructor(p) {
      this.p = p;
      this.col = T().dark ? chalk(p.col) : p.col;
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
      for (const k of [...revs.keys()]) if (Math.abs(k - i) > 1) revs.delete(k);    // only this page and its neighbours stay in memory
    }
    return r;
  }

  // ---------- pen
  function penPos() {
    const L = loc(t);
    if (L.u >= 0) return null;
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
  const minZ = () => Math.min(1, VH / pg[focus].h);
  function clampView() {
    const W = pg[focus].w, H = pg[focus].h;
    const vw = VW / view.z, vh = VH / view.z;
    view.x = vw >= W ? (W - vw) / 2 : clamp(view.x, 0, W - vw);
    view.y = vh >= H ? (H - vh) / 2 : clamp(view.y, -96, H - vh);
  }
  // The camera keeps still while the pen writes. Only when the pen gets near the bottom edge (or the side edge
  // when zoomed in) the view moves by half a screen — smoothly, once — and stays still again.
  let cam = null, snapCam = true;
  function wantCamera(pen) {
    const P = pg[focus], z = view.z, vw = VW / z, vh = VH / z;
    const my = vh * .1, mx = vw * .06, stepY = vh / 2, stepX = vw / 2, top = -96;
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
    if (!follow) return false;
    const pen = penPos();
    if (!pen) return false;
    const g = wantCamera(pen);
    if (Math.abs(g.x - view.x) + Math.abs(g.y - view.y) < 1) { snapCam = false; return false; }
    if (snapCam || !playing) { view.x = g.x; view.y = g.y; snapCam = false; return true; }
    cam = { x0: view.x, y0: view.y, x1: g.x, y1: g.y, t: 0, dur: .9 };
    return true;
  }
  // a new page is in front of the camera: start at its top
  function enterPage(i) {
    prevView = { ...view };
    focus = i;
    cam = null; snapCam = true;
    view = { x: 0, y: -96, z: clamp(view.z, minZ(), 4) };
    follow = true;
    clampView();
    if (NP > 1) {
      q('.sk-pg').textContent = 'پەڕە ' + (i + 1) + ' / ' + NP;
      const n = wrap.querySelector('.pgn'); if (n) n.textContent = (i + 1) + ' / ' + NP;
    }
    dirty = true;
  }

  // ---------- drawing
  function drawPage(i, tp, v, xOff, showStrokes = true) {
    const p = pg[i], W = p.w, H = p.h, z = v.z;
    ctx.setTransform(z, 0, 0, z, -v.x * z + xOff, -v.y * z);
    const B = T();
    ctx.fillStyle = B.bg;
    ctx.fillRect(0, -128, W, H + 128);
    ctx.fillStyle = B.ln;
    for (let y = p.phase - 64 * 3; y < H; y += 64) ctx.fillRect(0, y - 1, W, 2);
    ctx.fillStyle = B.mg;
    ctx.fillRect(W - 19, -128, 2, H + 128);
    for (const m of p.marks) {
      const k = clamp((tp - m.s) / (m.e - m.s), 0, 1);
      if (k <= 0) continue;
      const [x0, y0, x1, y1] = m.r, bh = (y1 - y0) / m.bands;
      if (B.dark && !m.d) m.d = m.c.replace(/\d+/g, (x) => Math.round(x * .5));
      ctx.fillStyle = B.dark ? m.d : m.c;
      for (let b = 0; b < m.bands; b++) {
        const w = (x1 - x0) * clamp(k * m.bands - b, 0, 1);
        if (w > 0) ctx.fillRect(b % 2 ? x0 : x1 - w, y0 + b * bh, w, bh + .6);
      }
    }
    const r = rev(i);
    r.update(tp);
    ctx.drawImage(r.cv, 0, 0);
    if (!showStrokes) return;
    ctx.lineCap = ctx.lineJoin = 'round';
    for (const s of SB[i]) {
      ctx.globalCompositeOperation = s.tool === 'hl' && !B.dark ? 'multiply' : 'source-over';
      ctx.globalAlpha = s.tool === 'hl' && B.dark ? .4 : 1;
      ctx.strokeStyle = s.tool === 'hl' ? '#ffe45c' : s.color;
      ctx.lineWidth = s.tool === 'hl' ? 36 : 7;
      ctx.beginPath();
      ctx.moveTo(s.pts[0].x, s.pts[0].y);
      for (const pt of s.pts) ctx.lineTo(pt.x + .01, pt.y);
      ctx.stroke();
    }
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 1;
  }
  function draw() {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#343c52';
    ctx.fillRect(0, 0, VW, VH);
    const L = loc(t);
    if (L.u < 0) {
      drawPage(L.i, L.tp, view, 0);
      if (playing) { const pen = penPos(); if (pen) { ctx.setTransform(view.z, 0, 0, view.z, -view.x * view.z, -view.y * view.z); drawPen(pen.x, pen.y); } }
    } else {
      // the finished page slides out to the right, the next one comes in from the left
      const e = L.u * L.u * (3 - 2 * L.u);
      drawPage(L.i, pg[L.i].dur, prevView, e * VW);
      drawPage(L.i + 1, 0, view, (e - 1) * VW);
    }
  }

  // ---------- main loop
  let last = performance.now(), playLabel = '';
  const mmss = (x) => { const s = Math.max(0, Math.round(x)); return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0'); };
  q('.tm-b').textContent = mmss(D);
  if (NP > 1) { q('.sk-pg').textContent = 'پەڕە 1 / ' + NP; }
  wrap._sk = { off, D, TURN, pages: NP, view: () => ({ ...view }), speed: (v) => setSpeed(v) };   // for tests
  function syncTime() {
    q('.seek').value = Math.round(t / D * 1000);
    q('.tm-a').textContent = mmss(t);
  }
  function loop(now) {
    if (dead) return;
    const dt = Math.min(.1, Math.max(0, (now - last) / 1000));
    last = now;
    if (playing) {
      let nt = t + dt * speed;
      if (stepMode) {
        const b = steps.find((s) => s > t + .001);
        if (b !== undefined && nt >= b) { nt = b; playing = false; dirty = true; }
      }
      if (nt >= D) { nt = D; playing = false; dirty = true; }
      t = nt;
      syncTime();
    }
    const L = loc(t);
    const want = L.u >= 0 ? L.i + 1 : L.i;
    if (want !== focus) enterPage(want);
    const moved = moveCamera(dt);
    if (dirty || playing || moved || rec) { draw(); dirty = false; }
    const label = playing ? '❚❚' : '▶';
    if (label !== playLabel) { q('.play').textContent = playLabel = label; wrap.classList.toggle('pl', playing); }
    updateBadge();
    raf = requestAnimationFrame(loop);
  }

  // ---------- controls
  function toggle() { if (t >= D) t = 0; playing = !playing; if (playing) follow = true; dirty = true; }
  function jump(v) {
    const was = focus;
    t = clamp(v, 0, D); playing = false; follow = true; dirty = true; cam = null; snapCam = true;
    const L = loc(t);
    if (L.u >= 0 || L.i !== was) { view = { x: 0, y: -96, z: view.z }; prevView = { x: 0, y: -96, z: 1 }; }
    syncTime();
  }
  q('.play').onclick = toggle;
  q('.restart').onclick = () => { SB.forEach((a) => (a.length = 0)); view.z = 1; jump(0); };
  q('.next').onclick = () => { const b = steps.find((s) => s > t + .05); jump(b === undefined ? D : b); };
  q('.prev').onclick = () => { const b = steps.filter((s) => s < t - .4); jump(b.length ? b[b.length - 1] : 0); };
  q('.seek').oninput = (e) => jump(e.target.value / 1000 * D);
  const pgp = wrap.querySelector('.pgp'), pgn2 = wrap.querySelector('.pgn2');
  if (pgp) {
    pgp.onclick = () => { const L = loc(t); jump(L.i > 0 && L.tp > 1 ? off[L.i] : off[Math.max(0, L.i - 1)]); };
    pgn2.onclick = () => { const L = loc(t); jump(L.i < NP - 1 ? off[L.i + 1] : D); };
  }
  function setSpeed(v) { speed = v; q('.speed').value = v; q('.spv').textContent = v.toFixed(2) + '×'; q('.rate').textContent = +v.toFixed(2) + '×'; }
  q('.speed').oninput = (e) => setSpeed(Number(e.target.value));
  const RATES = [0.5, 0.75, 1, 1.5, 2];
  q('.rate').onclick = () => setSpeed(RATES.find((v) => v > speed + .001) ?? RATES[0]);
  q('.more').onclick = () => { q('.extra').hidden = !q('.extra').hidden; q('.more').classList.toggle('on', !q('.extra').hidden); };
  // settings: one small button per setting, its choices open in a single row below
  $$('[data-opt]', wrap).forEach((b) => b.onclick = () => {
    const on = !b.classList.contains('on');
    $$('[data-opt]', wrap).forEach((o) => o.classList.toggle('on', o === b && on));
    $$('.opt', wrap).forEach((o) => { o.hidden = !(on && o.dataset.for === b.dataset.opt); });
  });
  const paintBoard = () => {
    $$('[data-board]', wrap).forEach((b) => b.classList.toggle('on', b.dataset.board === board));
    wrap.querySelector('.bdot').style.setProperty('--c', T().bg);
  };
  $$('[data-board]', wrap).forEach((b) => b.onclick = () => {
    board = b.dataset.board; setBoard(board); revs.clear(); dirty = true; paintBoard();
    // a dark board needs light pen colours: switch away from black ink
    if (T().dark && penColor === '#111827') { const w = wrap.querySelector('[data-clr="#ffffff"]'); w?.click(); }
  });
  paintBoard();
  q('.clrb').onclick = () => { q('.clrs').hidden = !q('.clrs').hidden; };
  q('.stepb').onclick = () => { stepMode = !stepMode; q('.stepb').classList.toggle('on', stepMode); };
  $$('[data-tool]', wrap).forEach((b) => b.onclick = () => { tool = b.dataset.tool; $$('[data-tool]', wrap).forEach((o) => o.classList.toggle('on', o === b)); });
  const paintPen = () => { q('.clrb i').style.background = penColor; };
  $$('[data-clr]', wrap).forEach((b) => b.onclick = () => {
    penColor = b.dataset.clr; $$('[data-clr]', wrap).forEach((o) => o.classList.toggle('on', o === b));
    q('.clrs').hidden = true; paintPen();
    if (tool === 'hand') $('[data-tool=pen]', wrap).click();
  });
  paintPen();
  q('.undo').onclick = () => { cs().pop(); dirty = true; };
  q('.clear').onclick = () => { cs().length = 0; dirty = true; };
  $$('.fchip', wrap).forEach((b) => b.onclick = () => { if (b.dataset.font !== P.font) onFont?.(b.dataset.font); });
  function fit() {
    const st = q('.sk-stage');
    const w = Math.min(st.clientWidth, st.clientHeight * VW / VH);   // full width of the screen on a phone
    cv.style.width = w + 'px';
    cv.style.height = w * VH / VW + 'px';
    dirty = true;
  }
  const ro = new ResizeObserver(fit);
  ro.observe(q('.sk-stage'));
  q('.hide').onclick = () => { host.classList.add('clean'); document.documentElement.requestFullscreen?.().catch(() => {}); };
  q('.sk-show').onclick = () => { host.classList.remove('clean'); if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); };
  q('.sk-close').onclick = onClose;

  // ---------- touch: drag, pinch, tap, draw
  const pts = new Map();
  let gesture = null;
  const toCanvas = (e) => { const r = cv.getBoundingClientRect(); return { x: (e.clientX - r.left) * VW / r.width, y: (e.clientY - r.top) * VH / r.height }; };
  const toPage = (c) => ({ x: view.x + c.x / view.z, y: view.y + c.y / view.z });
  const pinchInfo = () => { const [a, b] = [...pts.values()]; return { d: Math.hypot(a.x - b.x, a.y - b.y) || 1, m: { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 } }; };
  cv.addEventListener('pointerdown', (e) => {
    cv.setPointerCapture(e.pointerId);
    const c = toCanvas(e);
    pts.set(e.pointerId, c);
    if (pts.size === 1) {
      gesture = { start: c, last: c, at: performance.now(), moved: false, pinch: null, stroke: null };
      if (tool !== 'hand') { gesture.stroke = { tool, color: penColor, pts: [toPage(c)] }; cs().push(gesture.stroke); }
    } else if (pts.size === 2 && gesture) {
      if (gesture.stroke && gesture.stroke.pts.length < 8) cs().pop();
      gesture.stroke = null;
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
      if (gesture.stroke) gesture.stroke.pts.push(toPage(c));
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
  const lift = (e) => {
    if (!pts.delete(e.pointerId) || pts.size || !gesture) return;
    if (e.type === 'pointerup' && tool === 'hand' && !gesture.pinch && !gesture.moved && performance.now() - gesture.at < 350) toggle();
    gesture = null;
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
  let rec = null, blob = null, ext = 'mp4', saved = true, discardOk = false, recTime = 0, recSince = 0, wake = null;
  const NO_MIC = 'مایک کار ناکات. ڕێگە بە مایک بدە لە ڕێکخستنەکانی Chrome، یان لە ☰ دوگمەی ⛶ دابگرە و بە تۆمارکەری شاشەی مۆبایلەکە تۆماری بکە.';
  const fname = () => (title || 'shikar').replace(/[^\p{L}\p{N} ._-]+/gu, '').trim().replace(/\s+/g, '-').slice(0, 60) || 'shikar';
  function updateBadge() {
    if (!rec) return;
    const s = Math.floor((recTime + (rec.state === 'recording' ? performance.now() - recSince : 0)) / 1000);
    const text = (rec.state === 'paused' ? '❚❚ ' : '● ') + String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
    if (q('.sk-badge').textContent !== text) q('.sk-badge').textContent = text;
  }
  async function startRecording() {
    if (blob && !saved && !discardOk) {
      discardOk = true;
      say('ڤیدیۆی پێشوو پاشەکەوت نەکراوە. ئەگەر دەتەوێت بیسڕیتەوە، دووبارە «تۆمار» دابگرە.');
      return;
    }
    if (!navigator.mediaDevices?.getUserMedia || !cv.captureStream || !window.MediaRecorder) { say(NO_MIC, 15000); return; }
    q('.rec').disabled = true;
    let mic;
    try { mic = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } }); }
    catch { q('.rec').disabled = false; say(NO_MIC, 15000); return; }
    try {
      const stream = cv.captureStream(30);
      mic.getAudioTracks().forEach((tr) => stream.addTrack(tr));
      const type = ['video/mp4;codecs=avc1.640028,mp4a.40.2', 'video/mp4;codecs=avc1.42E028,mp4a.40.2', 'video/mp4;codecs=avc1,mp4a.40.2', 'video/mp4;codecs=avc1,opus', 'video/mp4', 'video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm'].find((m) => MediaRecorder.isTypeSupported(m));
      const chunks = [];
      const r = new MediaRecorder(stream, { mimeType: type, videoBitsPerSecond: 6e6, audioBitsPerSecond: 128000 });
      r.ondataavailable = (e) => { if (e.data.size) chunks.push(e.data); };
      r.onstop = () => {
        mic.getTracks().forEach((tr) => tr.stop());
        stream.getTracks().forEach((tr) => tr.stop());
        wake?.release?.().catch(() => {}); wake = null;
        ext = (r.mimeType || type || '').includes('mp4') ? 'mp4' : 'webm';
        blob = new Blob(chunks, { type: 'video/' + ext });
        saved = false; rec = null; playing = false; dirty = true;
        q('.rec').textContent = '● تۆمار';
        q('.rpause').hidden = true;
        q('.restart').disabled = false;
        q('.sk-badge').style.display = 'none';
        q('.sk-ready').style.display = 'flex';
      };
      r.start(1000);
      rec = r;
    } catch {
      mic.getTracks().forEach((tr) => tr.stop());
      q('.rec').disabled = false;
      say('تۆمارکردن دەستی پێ نەکرد. لە ☰ دوگمەی ⛶ دابگرە و بە تۆمارکەری شاشەی مۆبایلەکە تۆماری بکە.', 15000);
      return;
    }
    q('.rec').disabled = false;
    blob = null; discardOk = false; recTime = 0; recSince = performance.now();
    q('.rec').textContent = '■ کۆتایی';
    q('.rpause').hidden = false; q('.rpause').textContent = '❚❚ تۆمار';
    q('.restart').disabled = true;
    q('.sk-ready').style.display = 'none';
    q('.sk-toast').style.display = 'none';
    q('.sk-badge').style.display = 'block';
    navigator.wakeLock?.request('screen').then((w) => { wake = w; }).catch(() => {});
  }
  q('.rec').onclick = () => (rec ? rec.stop() : startRecording());
  q('.rpause').onclick = () => {
    if (!rec) return;
    if (rec.state === 'recording') { rec.pause(); recTime += performance.now() - recSince; q('.rpause').textContent = '▶ تۆمار'; }
    else { rec.resume(); recSince = performance.now(); q('.rpause').textContent = '❚❚ تۆمار'; }
  };
  const asFile = () => new File([blob], fname() + '.' + ext, { type: 'video/' + ext });
  $('[data-a=save]', wrap).onclick = () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = fname() + '.' + ext;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 60000);
    saved = true; q('.sk-ready').style.display = 'none';
    say('پاشەکەوت کرا: ' + a.download);
  };
  $('[data-a=share]', wrap).onclick = async () => {
    const f = asFile();
    try {
      if (navigator.canShare?.({ files: [f] })) { await navigator.share({ files: [f], title: title }); saved = true; q('.sk-ready').style.display = 'none'; return; }
    } catch (e) { if (e.name === 'AbortError') return; }
    say('ناردن لێرە ناکرێت. «پاشەکەوت» بکە و لە گەلەری بینێرە.');
  };

  // ---------- start
  q('.sk-show').style.display = '';
  raf = requestAnimationFrame(loop);
  say('▶ یان تەختەکە دابگرە. بە دوو پەنجە نزیکی بکەرەوە. ئامرازەکان لە ☰ دان.', 6000);
  dirty = true;

  return {
    async canLeave() {
      if (rec) { say('سەرەتا تۆمارکردنەکە بوەستێنە.'); return false; }
      if (blob && !saved) return confirmBox('ڤیدیۆی تۆمارکراو پاشەکەوت نەکراوە. دەتەوێت دایبخەیت و بیسڕیتەوە؟', { ok: 'بسڕەوە', danger: true });
      return true;
    },
    destroy() { dead = true; wrap.remove(); cancelAnimationFrame(raf); ro.disconnect(); wake?.release?.().catch(() => {}); if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); },
  };
}
