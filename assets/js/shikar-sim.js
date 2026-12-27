// ئەنیمەیشنی HTML لەسەر تەختەی شیکار.
// The teacher picks an .html file from the phone (a simulation, an animation ...). It opens in a window on the board that can be moved,
// resized and used with the finger. While the board is recorded, the picture of the animation (its canvas), its sound and the teacher's
// voice go into the same video. The window itself is also seen by the phone's own screen recorder.
// The files stay on this device only (IndexedDB), they are never sent anywhere.
import { h, $, esc, toast } from './ui.js';

const DBN = 'pa-sims', STO = 'files', KEEP = 12;
const idb = () => new Promise((res, rej) => {
  const r = indexedDB.open(DBN, 1);
  r.onupgradeneeded = () => r.result.createObjectStore(STO, { keyPath: 'id' });
  r.onsuccess = () => res(r.result);
  r.onerror = () => rej(r.error);
});
async function tx(mode, fn) {
  const db = await idb();
  return new Promise((res, rej) => {
    const t = db.transaction(STO, mode), r = fn(t.objectStore(STO));
    t.oncomplete = () => { db.close(); res(r && r.result); };
    t.onerror = t.onabort = () => { db.close(); rej(t.error); };
  });
}
const listFiles = () => tx('readonly', (s) => s.getAll()).then((a) => (a || []).sort((x, y) => y.used - x.used)).catch(() => []);
const putFile = (o) => tx('readwrite', (s) => s.put(o)).catch(() => {});
const delFile = (id) => tx('readwrite', (s) => s.delete(id)).catch(() => {});

// Runs first inside the animation: makes WebGL canvases readable (so they can be copied into the video) and taps the sound
// (everything that goes to the speakers also goes into a MediaStream the recorder can mix with the microphone).
const SHIM = `(function(){var W=window;W.__pa={taps:[]};
try{var gc=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,o){if(t&&/webgl/i.test(String(t))){o=Object.assign({},o||{},{preserveDrawingBuffer:true});}return gc.call(this,t,o);};}catch(e){}
try{var AC=W.AudioContext||W.webkitAudioContext;if(AC){var oc=AudioNode.prototype.connect;
AudioNode.prototype.connect=function(d){var r=oc.apply(this,arguments);try{var c=this.context;if(d&&c&&d===c.destination&&c.__pt)oc.call(this,c.__pt);}catch(e){}return r;};
var PA=class extends AC{constructor(...a){super(...a);try{this.__pt=this.createMediaStreamDestination();W.__pa.taps.push(this.__pt);}catch(e){}}};
W.AudioContext=PA;W.webkitAudioContext=PA;}}catch(e){}
})();`;
export function withShim(html) {
  const tag = '<script>' + SHIM + '<\/script>';
  for (const re of [/<head[^>]*>/i, /<html[^>]*>/i, /<!doctype[^>]*>/i]) {
    const m = re.exec(html);
    if (m) return html.slice(0, m.index + m[0].length) + tag + html.slice(m.index + m[0].length);
  }
  return tag + html;
}

// ---- CSS gradients of the page behind a canvas (the scene is drawn on a transparent canvas, its colour is CSS)
function angleOf(a) {
  if (a.startsWith('to ')) {
    const w = a.slice(3).split(/\s+/).sort().join(' ');
    return ({ top: 0, right: 90, bottom: 180, left: 270, 'right top': 45, 'bottom right': 135, 'bottom left': 225, 'left top': 315 })[w] ?? 180;
  }
  const v = parseFloat(a);
  return /turn/.test(a) ? v * 360 : /rad/.test(a) ? v * 180 / Math.PI : /grad/.test(a) ? v * .9 : v;
}
function parseGrad(s) {
  const m = /linear-gradient\((.*)\)\s*$/.exec(s || '');
  if (!m) return null;
  const parts = []; let depth = 0, cur = '';
  for (const ch of m[1]) {
    if (ch === '(') depth++; else if (ch === ')') depth--;
    if (ch === ',' && !depth) { parts.push(cur.trim()); cur = ''; } else cur += ch;
  }
  parts.push(cur.trim());
  let ang = 180;
  if (/^(to\s|-?[\d.]+(deg|turn|rad|grad))/.test(parts[0])) ang = angleOf(parts.shift());
  const stops = parts.map((p) => { const q = /^(.*?)\s+(-?[\d.]+)%$/.exec(p); return q ? { c: q[1], p: +q[2] / 100 } : { c: p, p: null }; });
  if (stops.length < 2) return null;
  if (stops[0].p == null) stops[0].p = 0;
  if (stops[stops.length - 1].p == null) stops[stops.length - 1].p = 1;
  for (let i = 1; i < stops.length - 1; i++) if (stops[i].p == null) {
    let j = i; while (stops[j].p == null) j++;
    const a = stops[i - 1].p, b = stops[j].p;
    for (let k = i; k < j; k++) stops[k].p = a + (b - a) * (k - i + 1) / (j - i + 1);
  }
  return { ang, stops };
}
const alphaOf = (c) => { const m = /rgba?\(([^)]*)\)/.exec(c || ''); if (!m) return c && c !== 'transparent' ? 1 : 0; const p = m[1].split(/[,\s/]+/).filter(Boolean); return p.length > 3 ? +p[3] : 1; };

function rr(g, x, y, w, hh, r) {
  r = Math.min(r, w / 2, hh / 2);
  g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + hh, r); g.arcTo(x + w, y + hh, x, y + hh, r); g.arcTo(x, y + hh, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}

const ICON = '<svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="13" rx="2.5"/><path d="M10 8.5v4.5l4-2.25z" fill="currentColor" stroke="none"/><path d="M8 21h8M12 17v4"/></svg>';
export const simIcon = ICON;

export function mountSim(wrap, { cv, VW, VH }) {
  const stage = $('.sk-stage', wrap);
  let win = null, fr = null, vp = null, sheet = null, big = null, bg = null, bgAt = 0, name = '';
  // The animation thinks it runs on a screen of VPW css pixels wide (the shape follows the window): 800 / 1000 / 640 wide pictures
  // like a landscape phone; 0 = the real size of the window (portrait). The window then scales it down to fit.
  const PRE = [800, 1000, 640, 0];
  let vpw = (() => { try { const g = localStorage.getItem('pa.simvw'), v = +g; return g != null && PRE.includes(v) ? v : 800; } catch (e) { return 800; } })();
  // the window lives on the page itself (the part of the stage the recording shows), not on the dark margins beside it
  const region = () => {
    const a = stage.getBoundingClientRect(), c = cv.getBoundingClientRect();
    return c.width > 20 && c.height > 20 ? { x: c.left - a.left, y: c.top - a.top, w: c.width, h: c.height } : { x: 0, y: 0, w: stage.clientWidth, h: stage.clientHeight };
  };
  const clampRect = () => {
    if (!win) return;
    const R = region(), W = R.w, H = R.h;
    let w = Math.min(Math.max(win._w, 170), W), hh = Math.min(Math.max(win._h, 150), H);
    const l = Math.min(Math.max(win._l, R.x), R.x + W - w), t = Math.min(Math.max(win._t, R.y), R.y + H - hh);
    Object.assign(win.style, { left: l + 'px', top: t + 'px', width: w + 'px', height: hh + 'px' });
    win._l = l; win._t = t; win._w = w; win._h = hh;
    applyVp();
  };
  function applyVp() {
    if (!win || !fr || !vp) return;
    const pw = vp.clientWidth, ph = vp.clientHeight;
    if (pw < 10 || ph < 10) return;
    const sc = vpw ? pw / vpw : 1;
    fr.style.width = (vpw || pw) + 'px';
    fr.style.height = (ph / sc) + 'px';
    fr.style.transform = sc === 1 ? '' : 'scale(' + sc + ')';
    const b = $('.vw', win); if (b) b.textContent = vpw ? '↔' + vpw : '↔ 1:1';
  }
  const place = (l, t, w, hh) => { win._l = l; win._t = t; win._w = w; win._h = hh; clampRect(); };
  const ro = new ResizeObserver(() => clampRect());
  ro.observe(stage); ro.observe(cv);

  function closeWin() {
    if (!win) return;
    try { fr.srcdoc = ''; } catch (e) { /* closing */ }
    win.remove(); win = null; fr = null; vp = null; big = null; bg = null;
  }
  function openHtml(nm, html) {
    closeWin();
    name = nm;
    win = h(`<div class="sk-sim"><div class="bar"><span class="t">${esc(nm)}</span><button class="vw" aria-label="پانی شاشە"></button><button class="rl" aria-label="دووبارە">↺</button><button class="fl" aria-label="پڕ شاشە">⛶</button><button class="xx" aria-label="داخستن">✕</button></div><div class="vp"><iframe allow="autoplay; fullscreen; clipboard-write"></iframe></div><i class="rs"></i></div>`);
    fr = $('iframe', win); vp = $('.vp', win);
    fr.srcdoc = withShim(html);
    stage.appendChild(win);
    const R = region(), W = R.w, H = R.h, w = Math.min(W - 16, 520), hh = vpw ? 30 + w * 9 / 16 : Math.min(H * .52, w * 1.05);
    place(R.x + (W - w) / 2, R.y + H - hh - 10, w, hh);
    // drag by the bar
    const bar = $('.bar', win);
    let drag = null;
    bar.addEventListener('pointerdown', (e) => {
      if (e.target.closest('button')) return;
      drag = { x: e.clientX, y: e.clientY, l: win._l, t: win._t }; bar.setPointerCapture(e.pointerId); e.preventDefault();
    });
    bar.addEventListener('pointermove', (e) => { if (drag) { win._l = drag.l + e.clientX - drag.x; win._t = drag.t + e.clientY - drag.y; big = null; clampRect(); } });
    const endDrag = () => { drag = null; };
    bar.addEventListener('pointerup', endDrag); bar.addEventListener('pointercancel', endDrag);
    // resize by the corner
    const rs = $('.rs', win);
    let rz = null;
    rs.addEventListener('pointerdown', (e) => { rz = { x: e.clientX, y: e.clientY, w: win._w, h: win._h }; rs.setPointerCapture(e.pointerId); e.preventDefault(); });
    rs.addEventListener('pointermove', (e) => { if (rz) { win._w = rz.w + e.clientX - rz.x; win._h = rz.h + e.clientY - rz.y; big = null; clampRect(); } });
    const endRz = () => { rz = null; };
    rs.addEventListener('pointerup', endRz); rs.addEventListener('pointercancel', endRz);
    $('.xx', win).onclick = closeWin;
    $('.vw', win).onclick = () => {
      vpw = PRE[(PRE.indexOf(vpw) + 1) % PRE.length];
      try { localStorage.setItem('pa.simvw', String(vpw)); } catch (e) { /* private mode */ }
      applyVp(); bg = null;
    };
    $('.rl', win).onclick = () => { const s = fr.srcdoc; fr.srcdoc = ''; setTimeout(() => { if (fr) fr.srcdoc = s; }, 60); };
    $('.fl', win).onclick = () => {
      if (big) { place(big.l, big.t, big.w, big.h); big = null; }
      else { big = { l: win._l, t: win._t, w: win._w, h: win._h }; const R = region(); place(R.x, R.y, R.w, R.h); }
    };
    toast('پەنجەرەکە بە ناونیشانەکەی ڕابکێشە و لە گۆشەی خوارەوە گەورەی بکە', 3500);
  }

  // ---- the file list
  async function drawList(box) {
    const L = await listFiles(), el = $('.lst', box);
    if (!el.isConnected) return;
    el.innerHTML = L.length ? L.map((f) => `<div class="it" data-id="${esc(f.id)}"><button class="op"><b>${esc(f.name)}</b><small>${Math.max(1, Math.round(f.size / 1024))} KB</small></button><button class="dl" aria-label="سڕینەوە">✕</button></div>`).join('') : '<p class="no">هێشتا هیچ فایلێک هەڵنەبژێردراوە.</p>';
    $$all(el, '.it').forEach((it) => {
      const f = L.find((x) => x.id === it.dataset.id);
      $('.op', it).onclick = async () => { f.used = Date.now(); putFile(f); closeSheet(); openHtml(f.name, f.html); };
      $('.dl', it).onclick = async () => { await delFile(f.id); drawList(box); };
    });
  }
  const $$all = (r, s) => [...r.querySelectorAll(s)];
  function closeSheet() { sheet?.remove(); sheet = null; }
  function openSheet() {
    if (sheet) return;
    sheet = h(`<div class="sk-simsheet"><div class="sk-simbox"><b>ئەنیمەیشنی HTML</b><p>فایلێکی HTML (ئەنیمەیشن یان سیمیولەیشن) لە مۆبایلەکەت هەڵبژێرە. لەسەر تەختەکە وەک پەنجەرەیەک دەکرێتەوە و لە تۆمارکردنی ئەپەکەدا (وێنە، دەنگی ئەنیمەیشن و دەنگی خۆت) دەچێتە ناو ڤیدیۆکە.</p><button class="pk">＋ فایلی HTML هەڵبژێرە</button><div class="lst"></div><button class="cl">داخستن</button></div></div>`);
    wrap.appendChild(sheet);
    sheet.addEventListener('pointerdown', (e) => { if (e.target === sheet) closeSheet(); });
    $('.cl', sheet).onclick = closeSheet;
    $('.pk', sheet).onclick = () => {
      const inp = Object.assign(document.createElement('input'), { type: 'file', accept: '.html,.htm,text/html' });
      inp.onchange = async () => {
        const f = inp.files && inp.files[0];
        if (!f) return;
        let html = '';
        try { html = await f.text(); } catch (e) { toast('فایلەکە نەخوێندرایەوە'); return; }
        if (!/<\w+[\s>]/.test(html)) { toast('ئەمە فایلێکی HTML نییە'); return; }
        const nm = f.name.replace(/\.html?$/i, '').replace(/[_]+/g, ' ');
        const rec = { id: nm + '|' + f.size, name: nm, size: f.size, used: Date.now(), html };
        await putFile(rec);
        listFiles().then((L) => L.slice(KEEP).forEach((x) => delFile(x.id)));
        closeSheet(); openHtml(nm, html);
      };
      inp.click();
    };
    drawList(sheet);
  }
  $('.sk-simb', wrap).onclick = openSheet;

  // ---- the picture of the animation goes into the board's canvas (only while recording)
  function backdrop(win_, c) {
    const now = performance.now();
    if (bg && now - bgAt < 400) return bg;
    bgAt = now; bg = null;
    for (let el = c; el; el = el.parentElement) {
      const cs = win_.getComputedStyle(el);
      const g = parseGrad(cs.backgroundImage);
      if (g) { bg = { g, el }; break; }
      if (alphaOf(cs.backgroundColor) > .05) { bg = { color: cs.backgroundColor, el }; break; }
    }
    return bg || (bg = { color: '#ffffff', el: null });
  }
  function paint(g) {
    if (!win || !fr) return;
    let doc, w_;
    try { doc = fr.contentDocument; w_ = fr.contentWindow; } catch (e) { return; }
    if (!doc || !doc.body || !w_) return;
    const cb = cv.getBoundingClientRect(), fb = fr.getBoundingClientRect();
    if (cb.width < 10 || fb.width < 10) return;
    const sf = fb.width / (fr.offsetWidth || fb.width);                    // the animation sits in a scaled-down virtual screen
    const sr = (r) => ({ left: r.left * sf, top: r.top * sf, right: r.right * sf, bottom: r.bottom * sf, width: r.width * sf, height: r.height * sf });
    const items = [];
    for (const c of doc.querySelectorAll('canvas')) {
      const r = sr(c.getBoundingClientRect());
      if (r.width < 24 || r.height < 24 || r.right <= 0 || r.bottom <= 0 || r.left >= fb.width || r.top >= fb.height) continue;
      const cs = w_.getComputedStyle(c);
      if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) continue;
      items.push({ c, r });
    }
    if (!items.length) return;
    const U = { l: Math.max(0, Math.min(...items.map((o) => o.r.left))), t: Math.max(0, Math.min(...items.map((o) => o.r.top))), r: Math.min(fb.width, Math.max(...items.map((o) => o.r.right))), b: Math.min(fb.height, Math.max(...items.map((o) => o.r.bottom))) };
    const uw = U.r - U.l, uh = U.b - U.t;
    if (uw < 8 || uh < 8) return;
    const k = VW / cb.width, s = Math.min(fb.width / uw, fb.height / uh), sc = s * k;
    const dx = (fb.left - cb.left + (fb.width - uw * s) / 2) * k, dy = (fb.top - cb.top + (fb.height - uh * s) / 2) * k;
    const mx = (x) => dx + (x - U.l) * sc, my = (y) => dy + (y - U.t) * sc;
    const big_ = items.reduce((a, o) => (o.r.width * o.r.height > a.r.width * a.r.height ? o : a));
    g.save();
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 22; g.fillStyle = '#000';
    rr(g, dx, dy, uw * sc, uh * sc, 14); g.fill();
    g.shadowBlur = 0; g.shadowColor = 'transparent';
    g.save(); rr(g, dx, dy, uw * sc, uh * sc, 14); g.clip();
    const b = backdrop(w_, big_.c);
    if (b.g && b.el) {
      const er = sr(b.el.getBoundingClientRect()), X = mx(er.left), Y = my(er.top), Wd = er.width * sc, Hd = er.height * sc;
      const a = b.g.ang * Math.PI / 180, ux = Math.sin(a), uy = -Math.cos(a), len = Math.abs(Wd * ux) + Math.abs(Hd * uy), cx = X + Wd / 2, cy = Y + Hd / 2;
      const gr = g.createLinearGradient(cx - ux * len / 2, cy - uy * len / 2, cx + ux * len / 2, cy + uy * len / 2);
      try { b.g.stops.forEach((q) => gr.addColorStop(Math.min(1, Math.max(0, q.p)), q.c)); } catch (e) { gr.addColorStop(0, '#222'); gr.addColorStop(1, '#222'); }
      g.fillStyle = '#000'; g.fillRect(dx, dy, uw * sc, uh * sc);
      g.fillStyle = gr; g.fillRect(X, Y, Wd, Hd);
    } else { g.fillStyle = b.color; g.fillRect(dx, dy, uw * sc, uh * sc); }
    for (const o of items) { try { g.drawImage(o.c, mx(o.r.left), my(o.r.top), o.r.width * sc, o.r.height * sc); } catch (e) { /* a canvas that cannot be read is skipped */ } }
    g.restore();
    g.lineWidth = 4; g.strokeStyle = 'rgba(255,255,255,.7)'; rr(g, dx, dy, uw * sc, uh * sc, 14); g.stroke();
    g.restore();
  }

  // ---- sound: the microphone and the animation's own sound in one track
  function mixer(micStream) {
    const AC = window.AudioContext || window.webkitAudioContext;
    const ac = new AC(), dest = ac.createMediaStreamDestination();
    ac.createMediaStreamSource(micStream).connect(dest);
    const seen = new Set();
    const attach = () => {
      try {
        for (const t of (fr && fr.contentWindow && fr.contentWindow.__pa && fr.contentWindow.__pa.taps) || []) {
          if (seen.has(t)) continue;
          seen.add(t); ac.createMediaStreamSource(t.stream).connect(dest);
        }
      } catch (e) { /* the animation went away */ }
    };
    attach();
    const iv = setInterval(attach, 400);
    if (ac.state === 'suspended') ac.resume().catch(() => {});
    return { track: dest.stream.getAudioTracks()[0], close() { clearInterval(iv); try { ac.close(); } catch (e) { /* already closed */ } } };
  }

  return {
    paint, mixer, openHtml, closeWin,
    isOpen: () => !!win,
    frame: () => fr,
    win: () => win,
    destroy() { closeSheet(); closeWin(); ro.disconnect(); },
  };
}
