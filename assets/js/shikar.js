// تەختەی شیکار — handwriting board player + recorder (teacher only).
// Pages come from shikar-gen.js: { w, h, phase, dur, steps, marks, toks, val (time per pixel), ink (RGBA per pixel) }.
import { icon } from './icons.js';
import { $, $$, h, esc, toast, confirmBox } from './ui.js';
import { generate } from './shikar-gen.js';

const VW = 1080, VH = 1920;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const PEN_COLORS = ['#e0262f', '#1d4ed8', '#15803d', '#111827'];
const STAGES = { font: 'فۆنتەکان…', layout: 'دانانی لاپەڕە…', snap: 'ڕێکخستنی دێڕەکان…', raster: 'کێشانی لاپەڕە…', pen: 'دیاریکردنی جووڵەی قەڵەم…' };

let live = null;   // the one board that can be open
function css() {
  if (document.getElementById('sk-css')) return;
  document.head.appendChild(Object.assign(document.createElement('link'), { id: 'sk-css', rel: 'stylesheet', href: new URL('../css/shikar.css', import.meta.url).href }));
}

export async function openBoard(blocks, { title = 'شیکار' } = {}) {
  if (live) return;
  css();
  const root = h(`<div class="sk" dir="rtl">
    <div class="sk-wait"><div class="sk-spin"></div><b class="sk-ws">…</b><div class="sk-bar"><i></i></div><button class="sk-x2">${icon('close')} داخستن</button></div>
  </div>`);
  document.body.appendChild(root);
  document.body.classList.add('sk-open');
  history.pushState({ sk: 1 }, '');
  let closed = false, player = null;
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
  $('.sk-x2', root).onclick = () => tryClose();

  const st = $('.sk-ws', root), bar = $('.sk-bar i', root);
  try {
    const page = await generate(blocks, (s, v) => {
      st.textContent = STAGES[s] || s;
      bar.style.width = s === 'pen' ? Math.round(30 + 70 * (v || 0)) + '%' : ({ font: 4, layout: 10, snap: 16, raster: 24 }[s] || 0) + '%';
    });
    if (closed) return;
    $('.sk-wait', root).remove();
    player = mountPlayer(root, page, title, () => tryClose());
  } catch (e) {
    console.error(e);
    st.textContent = e.message === 'toolong' ? 'ئەم بەشە زۆر درێژە. بلۆکی کەمتر هەڵبژێرە.' : 'دروستکردنی لاپەڕەکە سەرکەوتوو نەبوو.';
    $('.sk-spin', root)?.remove();
  }
}

function mountPlayer(host, P, title, onClose) {
  const W = P.w, H = P.h, D = P.dur;
  const wrap = h(`<div class="sk-app">
    <div class="sk-stage"><canvas class="sk-cv" width="${VW}" height="${VH}"></canvas>
      <div class="sk-badge">● 00:00</div><div class="sk-toast"></div>
      <div class="sk-ready"><span>ڤیدیۆکە ئامادەیە</span><button class="go" data-a="save">پاشەکەوت</button><button class="go2" data-a="share">${icon('share')} ناردن</button></div>
      <button class="sk-show">☰</button>
      <button class="sk-close" aria-label="داخستن">${icon('close')}</button>
    </div>
    <div class="sk-panel">
      <input type="range" class="seek" min="0" max="1000" value="0" aria-label="شوێنی نووسین">
      <div class="row">
        <button class="rec">● تۆمار</button>
        <button class="rpause" hidden>❚❚ تۆمار</button>
        <button class="prev">پێشوو</button>
        <button class="play">▶</button>
        <button class="next">داهاتوو</button>
        <button class="rate">1×</button>
        <button class="more" aria-label="ئامرازەکان">☰</button>
      </div>
      <div class="extra" hidden>
        <div class="row"><span class="lbl">خێرایی</span><input type="range" class="speed" min="0.25" max="3" step="0.05" value="1" aria-label="خێرایی"><span class="spv">1.00×</span><button class="stepb">دێڕ بە دێڕ</button></div>
        <div class="row tools">
          <button data-tool="hand" class="on" aria-label="دەست">✋</button>
          <button data-tool="pen" aria-label="قەڵەم">✏️</button>
          <button data-tool="hl" aria-label="هایلایت">🖍️</button>
          ${PEN_COLORS.map((c, i) => `<button class="clr ${i ? '' : 'on'}" data-clr="${c}" style="--c:${c}" aria-label="ڕەنگ"></button>`).join('')}
          <button class="undo" aria-label="گەڕانەوە">↶</button>
          <button class="clear" aria-label="سڕینەوە">🗑️</button>
          <button class="restart" aria-label="لە سەرەتاوە">↺</button>
          <button class="hide" aria-label="شاردنەوەی پانێڵ">⛶</button>
        </div>
      </div>
    </div>
  </div>`);
  host.appendChild(wrap);
  const q = (s) => $(s, wrap);
  const cv = q('.sk-cv'), ctx = cv.getContext('2d');

  let t = 0, shownT = -1, playing = false, speed = 1, stepMode = false;
  let view = { x: 0, y: -96, z: 1 }, follow = true, dirty = true, tool = 'hand', penColor = PEN_COLORS[0], strokes = [];
  let raf = 0, dead = false;

  // ---------- ink: every pixel appears at its own moment
  const reveal = document.createElement('canvas');
  reveal.width = W; reveal.height = H;
  const rg = reveal.getContext('2d');
  const ink32 = P.ink, val = P.val;
  const count = new Uint32Array(65536);
  for (let i = 0; i < val.length; i++) if (val[i]) count[val[i]]++;
  const start = new Uint32Array(65537);
  for (let v = 1; v < 65536; v++) start[v + 1] = start[v] + count[v];
  const order = new Uint32Array(start[65536]);
  { const pos = start.slice(); for (let i = 0; i < val.length; i++) if (val[i]) order[pos[val[i]]++] = i; }
  const rdata = rg.createImageData(W, H);
  const r32 = new Uint32Array(rdata.data.buffer);
  let shown = 0;
  function updateInk() {
    if (t === shownT) return;
    shownT = t;
    const qv = t >= D ? 65535 : t <= 0 ? 0 : Math.floor(t / D * 65533) + 1;
    const n = start[Math.min(qv + 1, 65536)];
    if (n === shown) return;
    const a = Math.min(n, shown), b = Math.max(n, shown), add = n > shown;
    let x0 = W, y0 = H, x1 = 0, y1 = 0;
    for (let k = a; k < b; k++) {
      const p = order[k], x = p % W, y = (p / W) | 0;
      r32[p] = add ? ink32[p] : 0;
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
    }
    rg.putImageData(rdata, 0, 0, x0, y0, x1 - x0 + 1, y1 - y0 + 1);
    shown = n;
  }

  // ---------- pen
  function penPos() {
    const K = P.toks;
    if (!K.length) return null;
    let lo = 0, hi = K.length - 1, i = -1;
    while (lo <= hi) { const m = (lo + hi) >> 1; if (K[m][0] <= t) { i = m; lo = m + 1; } else hi = m - 1; }
    if (i < 0) return { x: K[0][2][0], y: K[0][2][1] };
    const [s, e, p] = K[i], n = p.length / 2;
    if (t <= e) {
      const u = (t - s) / Math.max(1e-6, e - s) * (n - 1);
      const j = Math.min(n - 2, Math.floor(u)), f = u - j;
      if (n < 2) return { x: p[0], y: p[1] };
      return { x: p[2 * j] + (p[2 * j + 2] - p[2 * j]) * f, y: p[2 * j + 1] + (p[2 * j + 3] - p[2 * j + 1]) * f };
    }
    if (i + 1 >= K.length) return null;
    const next = K[i + 1];
    let u = clamp((t - e) / Math.max(1e-6, next[0] - e), 0, 1);
    u = u * u * (3 - 2 * u);
    return { x: p[2 * n - 2] + (next[2][0] - p[2 * n - 2]) * u, y: p[2 * n - 1] + (next[2][1] - p[2 * n - 1]) * u };
  }
  function drawPen(x, y) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(-55 * Math.PI / 180);
    ctx.scale(.25, .25);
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
  const minZ = Math.min(1, VH / H);
  function clampView() {
    const vw = VW / view.z, vh = VH / view.z;
    view.x = vw >= W ? (W - vw) / 2 : clamp(view.x, 0, W - vw);
    view.y = vh >= H ? (H - vh) / 2 : clamp(view.y, -96, H - vh);
  }
  function moveCamera(dt) {
    if (!follow) return false;
    const pen = penPos();
    if (!pen) return false;
    const old = view;
    view = { x: pen.x - VW / view.z * .5, y: pen.y - VH / view.z * .55, z: view.z };
    clampView();
    const g = view;
    view = old;
    const k = 1 - Math.exp(-dt * 3);
    const dx = (g.x - view.x) * k, dy = (g.y - view.y) * k;
    view.x += dx; view.y += dy;
    return Math.abs(dx) + Math.abs(dy) > .05;
  }

  // ---------- drawing
  function draw() {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#343c52';
    ctx.fillRect(0, 0, VW, VH);
    const z = view.z;
    ctx.setTransform(z, 0, 0, z, -view.x * z, -view.y * z);
    ctx.fillStyle = '#fdfbf4';
    ctx.fillRect(0, -128, W, H + 128);
    ctx.fillStyle = '#c4d8e8';
    for (let y = P.phase - 64 * 3; y < H; y += 64) ctx.fillRect(0, y - 1, W, 2);
    ctx.fillStyle = '#eebebe';
    ctx.fillRect(W - 19, -128, 2, H + 128);
    for (const m of P.marks) {
      const p = clamp((t - m.s) / (m.e - m.s), 0, 1);
      if (p <= 0) continue;
      const [x0, y0, x1, y1] = m.r, bh = (y1 - y0) / m.bands;
      ctx.fillStyle = m.c;
      for (let k = 0; k < m.bands; k++) {
        const w = (x1 - x0) * clamp(p * m.bands - k, 0, 1);
        if (w > 0) ctx.fillRect(k % 2 ? x0 : x1 - w, y0 + k * bh, w, bh + .6);
      }
    }
    ctx.drawImage(reveal, 0, 0);
    ctx.lineCap = ctx.lineJoin = 'round';
    for (const s of strokes) {
      ctx.globalCompositeOperation = s.tool === 'hl' ? 'multiply' : 'source-over';
      ctx.strokeStyle = s.tool === 'hl' ? '#ffe45c' : s.color;
      ctx.lineWidth = s.tool === 'hl' ? 36 : 7;
      ctx.beginPath();
      ctx.moveTo(s.pts[0].x, s.pts[0].y);
      for (const p of s.pts) ctx.lineTo(p.x + .01, p.y);
      ctx.stroke();
    }
    ctx.globalCompositeOperation = 'source-over';
    if (playing) { const pen = penPos(); if (pen) drawPen(pen.x, pen.y); }
  }

  // ---------- main loop
  let last = performance.now(), playLabel = '';
  function loop(now) {
    if (dead) return;
    const dt = Math.min(.1, Math.max(0, (now - last) / 1000));
    last = now;
    if (playing) {
      let nt = t + dt * speed;
      if (stepMode) {
        const b = P.steps.find((s) => s > t + .001);
        if (b !== undefined && nt >= b) { nt = b; playing = false; dirty = true; }
      }
      if (nt >= D) { nt = D; playing = false; dirty = true; }
      t = nt;
      q('.seek').value = Math.round(t / D * 1000);
    }
    updateInk();
    const moved = moveCamera(dt);
    if (dirty || playing || moved || rec) { draw(); dirty = false; }
    const label = playing ? '❚❚' : '▶';
    if (label !== playLabel) q('.play').textContent = playLabel = label;
    updateBadge();
    raf = requestAnimationFrame(loop);
  }

  // ---------- controls
  function toggle() { if (t >= D) t = 0; playing = !playing; if (playing) follow = true; dirty = true; }
  function jump(v) { t = clamp(v, 0, D); playing = false; follow = true; dirty = true; q('.seek').value = Math.round(t / D * 1000); }
  q('.play').onclick = toggle;
  q('.restart').onclick = () => { strokes = []; view.z = 1; jump(0); };
  q('.next').onclick = () => { const b = P.steps.find((s) => s > t + .05); jump(b === undefined ? D : b); };
  q('.prev').onclick = () => { const b = P.steps.filter((s) => s < t - .4); jump(b.length ? b[b.length - 1] : 0); };
  q('.seek').oninput = (e) => jump(e.target.value / 1000 * D);
  function setSpeed(v) { speed = v; q('.speed').value = v; q('.spv').textContent = v.toFixed(2) + '×'; q('.rate').textContent = +v.toFixed(2) + '×'; }
  q('.speed').oninput = (e) => setSpeed(Number(e.target.value));
  const RATES = [0.5, 0.75, 1, 1.5, 2];
  q('.rate').onclick = () => setSpeed(RATES.find((v) => v > speed + .001) ?? RATES[0]);
  q('.more').onclick = () => { q('.extra').hidden = !q('.extra').hidden; q('.more').classList.toggle('on', !q('.extra').hidden); fit(); };
  q('.stepb').onclick = () => { stepMode = !stepMode; q('.stepb').classList.toggle('on', stepMode); };
  $$('[data-tool]', wrap).forEach((b) => b.onclick = () => { tool = b.dataset.tool; $$('[data-tool]', wrap).forEach((o) => o.classList.toggle('on', o === b)); });
  $$('[data-clr]', wrap).forEach((b) => b.onclick = () => {
    penColor = b.dataset.clr; $$('[data-clr]', wrap).forEach((o) => o.classList.toggle('on', o === b));
    if (tool === 'hand') $('[data-tool=pen]', wrap).click();
  });
  q('.undo').onclick = () => { strokes.pop(); dirty = true; };
  q('.clear').onclick = () => { strokes = []; dirty = true; };
  function fit() {
    const st = q('.sk-stage');
    const w = Math.min(st.clientWidth, st.clientHeight * VW / VH);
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
      if (tool !== 'hand') { gesture.stroke = { tool, color: penColor, pts: [toPage(c)] }; strokes.push(gesture.stroke); }
    } else if (pts.size === 2 && gesture) {
      if (gesture.stroke && gesture.stroke.pts.length < 8) strokes.pop();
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
      view.z = clamp(g.z * i.d / g.d, minZ, 4);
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
    destroy() { dead = true; cancelAnimationFrame(raf); ro.disconnect(); wake?.release?.().catch(() => {}); if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); },
  };
}
