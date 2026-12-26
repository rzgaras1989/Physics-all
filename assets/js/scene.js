// Ray diagrams and other drawings built from a list of simple items (lines, rays, mirrors, lenses, labels ...).
// The booklet stores such a figure as data (block.sc); this file draws it.  Every item belongs to a step:
//   step 0 (no `st`) -> always there (the mirror, the axis, the object ...)
//   step k  -> appears while the k-th part of the animation runs (the k-th ray goes, reflects, the label and the image appear)
// The resting picture (time `rest`) shows every step finished, so the figure is a normal drawing until it is touched.
// A touch starts the animation: ray 1, then ray 2, then ray 3 ... and it starts again from the beginning until it is touched again.

const TAU = Math.PI * 2;
const KT = '"Vazirmatn","Noto Sans Arabic","Segoe UI",Arial,sans-serif';
const MT = '"STIX Two Math","Times New Roman",serif';
const LK = 1.35;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const ss = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };

const COL = {
  ray: '#d11524', ray2: '#c2410c', ray3: '#6d28d9', rayb: '#1d4ed8', obj: '#ea8a1c', img: '#1e8e3e', imgv: '#1e8e3e',
  guide: '#6b7a93', axis: '#2a3550', mir: '#1b2540', lensf: 'rgba(110,172,236,.42)', lensl: '#3b7fc4', glass: '#7bb6e8',
  green: '#12963b', blue: '#2457d6', gold: '#d99a06', red: '#d11524', violet: '#7c3aed', orange: '#ea8a1c', pink: '#db2777', cyan: '#0e9ab5',
};
const col = (o, c) => (c === 'ink' || c === 'axis' || !c ? o.ink : COL[c] || c);
const HOLD = 1.8, T0 = 0.6;

function lineP(g, x1, y1, x2, y2, w, c, d) {
  g.strokeStyle = c; g.lineWidth = w * LK; g.lineCap = 'round'; g.setLineDash(d ? d.map((v) => v * LK) : []);
  g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); g.setLineDash([]);
}
function head(g, x, y, ang, size, c) {            // a filled arrow head with its tip at (x, y)
  g.fillStyle = c; g.beginPath();
  g.moveTo(x, y);
  g.lineTo(x - size * Math.cos(ang - .42), y - size * Math.sin(ang - .42));
  g.lineTo(x - size * .78 * Math.cos(ang), y - size * .78 * Math.sin(ang));
  g.lineTo(x - size * Math.cos(ang + .42), y - size * Math.sin(ang + .42));
  g.closePath(); g.fill();
}
const lum = (c) => { const m = /^#?([0-9a-f]{6})$/i.exec(c || ''); if (!m) return 0; const v = parseInt(m[1], 16); return (((v >> 16) & 255) * .3 + ((v >> 8) & 255) * .59 + (v & 255) * .11) / 255; };
function txt(g, o, it, alpha) {
  const f = it.f || 'k', size = it.z || 24, c = col(o, it.c), W8 = it.w || 800;
  g.save(); g.globalAlpha = alpha; g.fillStyle = c; g.textBaseline = 'alphabetic';
  const al = it.al === 'l' ? 'left' : it.al === 'r' ? 'right' : 'center';
  // every text gets a halo of the paper colour (unless it is white lettering on a coloured shape), so a line behind the letters never mixes with them
  const hal = it.hl === 0 || lum(c) > .86 ? null : (o.paper || '#ffffff');
  const halo = (s, x, y, k) => { if (!hal) return; g.save(); g.strokeStyle = hal; g.lineWidth = size * k; g.lineJoin = 'round'; g.strokeText(s, x, y); g.restore(); };
  if (f === 'y') {                                          // a formula with sub / superscripts: parts [[main, sub, sup?], ...]
    const sub = size * .62, gp = size * .06, W = [];
    let tot = 0;
    for (const p of it.p) {
      const ital = /^[A-Za-z\u0370-\u03ff]$/.test(p[0]) && !p[3];
      g.font = `${ital ? 'italic ' : ''}${W8} ${size}px ${MT}`; const w1 = g.measureText(p[0]).width;
      g.font = `${W8} ${sub}px ${MT}`; const w2 = Math.max(p[1] ? g.measureText(p[1]).width : 0, p[2] ? g.measureText(p[2]).width : 0);
      W.push([w1, w2, ital]); tot += w1 + w2 + gp;
    }
    let x = al === 'left' ? it.x : al === 'right' ? it.x - tot : it.x - tot / 2;
    g.direction = 'ltr'; g.textAlign = 'left';
    const R = [];                                           // everything to draw: [text, x, y, font, halo width]
    it.p.forEach((p, i) => {
      R.push([p[0], x, it.y, `${W[i][2] ? 'italic ' : ''}${W8} ${size}px ${MT}`, .34]);
      x += W[i][0];
      const f2 = `${W8} ${sub}px ${MT}`;
      if (p[1]) R.push([p[1], x, it.y + size * .22, f2, .5]);
      if (p[2]) R.push([p[2], x, it.y - size * .42, f2, .5]);
      x += W[i][1] + gp;
    });
    for (const r of R) { g.font = r[3]; halo(r[0], r[1], r[2], r[4]); }       // all the halos first: the halo of a subscript must never cover the letter before it
    for (const r of R) { g.font = r[3]; g.fillText(r[0], r[1], r[2]); }
  } else if (f === 'm') {                                    // italic letter(s) / numbers
    g.font = `italic ${W8} ${size}px ${MT}`; g.direction = 'ltr'; g.textAlign = al;
    halo(it.s, it.x, it.y, .34);
    g.fillText(it.s, it.x, it.y);
  } else if (f === 'n') {                                    // upright maths, numbers, units
    g.font = `${W8} ${size}px ${MT}`; g.direction = 'ltr'; g.textAlign = al;
    halo(it.s, it.x, it.y, .34);
    g.fillText(it.s, it.x, it.y);
  } else if (f === 'e') {                                    // Latin words (Air, Water ...)
    g.font = `${W8} ${size}px ${KT}`; g.direction = 'ltr'; g.textAlign = al;
    halo(it.s, it.x, it.y, .3);
    g.fillText(it.s, it.x, it.y);
  } else {                                                   // Kurdish
    g.font = `${W8} ${size}px ${KT}`; g.direction = 'rtl'; g.textAlign = al;
    halo(it.s, it.x, it.y, .3);
    g.fillText(it.s, it.x, it.y);
  }
  g.restore();
}
function readout(g, o, it, alpha) {                          // live numbers of a moving body: the distance it has covered and its displacement (v0 -> v1, in `u`)
  const q = it._q ?? 1, v = (it.v1 - it.v0) * q, z = it.z || 24, u = it.u || 'cm';
  const num = (x) => { const r = Math.round(Math.abs(x) * 10) / 10, t = (Number.isInteger(r) ? String(r) : r.toFixed(1)); return t; };
  const dsp = (v > 0.04 ? '+' : v < -0.04 ? '\u2212' : '') + num(v) + ' ' + u, dst = num(v) + ' ' + u;
  const grp = (cx, lab, val, c) => {
    g.save(); g.globalAlpha = alpha; g.textBaseline = 'alphabetic';
    g.font = `800 ${z}px ${KT}`; g.direction = 'rtl'; const w1 = g.measureText(lab).width;
    g.font = `800 ${z}px ${MT}`; g.direction = 'ltr'; const w2 = g.measureText(val).width, gap = z * .45, tot = w1 + gap + 108;   // the number has a fixed room, so the label does not jump
    const hal = o.paper || '#ffffff';
    g.fillStyle = c; g.textAlign = 'right'; g.direction = 'rtl'; g.font = `800 ${z}px ${KT}`;
    g.strokeStyle = hal; g.lineWidth = z * .3; g.lineJoin = 'round'; g.strokeText(lab, cx + tot / 2, it.y); g.fillText(lab, cx + tot / 2, it.y);
    g.textAlign = 'left'; g.direction = 'ltr'; g.font = `800 ${z}px ${MT}`;
    g.strokeText(val, cx - tot / 2, it.y); g.fillText(val, cx - tot / 2, it.y);
    g.restore();
  };
  grp(it.x + it.dx, it.l1 || '\u062f\u0648\u0648\u0631\u06cc', dst, col(o, it.c1 || '#b3261e'));
  grp(it.x - it.dx, it.l2 || '\u0644\u0627\u062f\u0627\u0646', dsp, col(o, it.c2 || '#1b6f86'));
}
function cap(g, o, it, alpha) {                              // «وێنەی 5-3» and its text
  g.save(); g.globalAlpha = alpha;
  const size = it.z || 28;
  g.font = `800 ${size}px ${KT}`; g.direction = 'rtl'; g.textBaseline = 'alphabetic'; g.fillStyle = o.ink;
  const lab = it.lab || 'وێنەی';
  const w1 = g.measureText(lab).width, w2 = g.measureText(it.no).width, gap = size * .32, tot = w1 + gap + w2;
  g.textAlign = 'right'; g.fillText(lab, it.x + tot / 2, it.y);
  g.textAlign = 'left'; g.direction = 'ltr'; g.fillText(it.no, it.x - tot / 2, it.y);
  const ls = it.ls || [], ts = it.t || size * .8, lh = it.lh || ts * 1.45;
  g.font = `800 ${ts}px ${KT}`; g.direction = 'rtl'; g.textAlign = 'center';
  ls.forEach((s, i) => g.fillText(s, it.x, it.y + size * 1.25 + i * lh));
  g.restore();
}
function polyLen(p) { let L = 0; const seg = []; for (let i = 2; i < p.length; i += 2) { const l = Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]); seg.push(l); L += l; } return [L, seg]; }

function ray(g, o, it, p, t) {
  const c = col(o, it.c || 'ray'), w = it.w || 3.6, P = it.p;
  const [L, seg] = polyLen(P);
  if (!L) return;
  const reveal = L * p;
  g.save(); g.strokeStyle = c; g.lineWidth = w * LK; g.lineCap = 'round'; g.lineJoin = 'round';
  g.setLineDash(it.d ? it.d.map((v) => v * LK) : []);
  g.beginPath(); g.moveTo(P[0], P[1]);
  let acc = 0, hx = P[0], hy = P[1];
  for (let i = 0; i < seg.length; i++) {
    const x1 = P[i * 2], y1 = P[i * 2 + 1], x2 = P[i * 2 + 2], y2 = P[i * 2 + 3];
    if (acc + seg[i] <= reveal + 1e-6) { g.lineTo(x2, y2); hx = x2; hy = y2; acc += seg[i]; }
    else { const t = (reveal - acc) / seg[i]; if (t > 0) { hx = x1 + (x2 - x1) * t; hy = y1 + (y2 - y1) * t; g.lineTo(hx, hy); } break; }
  }
  g.stroke(); g.setLineDash([]);
  if (!it.d && !it.na) {                                     // an arrow head in the middle of every long part (and at the end when asked)
    acc = 0;
    for (let i = 0; i < seg.length; i++) {
      const x1 = P[i * 2], y1 = P[i * 2 + 1], x2 = P[i * 2 + 2], y2 = P[i * 2 + 3];
      const a = Math.atan2(y2 - y1, x2 - x1);
      const at = it.e ? 1 : 0.5;
      if (seg[i] > 46 && acc + seg[i] * at <= reveal + 1e-6) {
        const hx2 = x1 + (x2 - x1) * at, hy2 = y1 + (y2 - y1) * at;
        const sh = it.e ? 0 : 7;
        head(g, hx2 + Math.cos(a) * sh, hy2 + Math.sin(a) * sh, a, 17, c);
      }
      acc += seg[i];
    }
  }
  if (p > 0 && p < 1) {                                      // the little light that runs along the ray
    g.fillStyle = '#fff3a0'; g.strokeStyle = c; g.lineWidth = 2.4;
    g.beginPath(); g.arc(hx, hy, 7, 0, TAU); g.fill(); g.stroke();
  }
  g.restore();
}
function objArrow(g, o, it, alpha) {
  const c = col(o, it.c || 'obj'), h = it.h, x = it.x, y = it.y, w = it.w || 7, dir = h >= 0 ? -1 : 1, H = Math.abs(h);
  g.save(); g.globalAlpha = alpha; g.setLineDash(it.d ? [9, 7] : []);
  const hs = Math.min(26, H * .42);
  g.strokeStyle = c; g.lineWidth = w * LK; g.lineCap = 'round';
  g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + dir * (H - hs * .8)); g.stroke();
  g.setLineDash([]);
  g.fillStyle = c; g.beginPath();
  g.moveTo(x, y + dir * H); g.lineTo(x - hs * .62, y + dir * (H - hs)); g.lineTo(x + hs * .62, y + dir * (H - hs)); g.closePath();
  if (it.d) { g.globalAlpha = alpha * .35; g.fill(); g.globalAlpha = alpha; g.strokeStyle = c; g.lineWidth = 2.4 * LK; g.setLineDash([6, 5]); g.stroke(); g.setLineDash([]); } else g.fill();
  g.restore();
}
function mirror(g, o, it) {
  // arc of a circle: centre (cx, cy), radius R, centred on direction `a0` (degrees, 0 = to the right, y down), half opening `h`; hatch on the back
  const { cx, cy, R } = it, a0 = it.a0 * Math.PI / 180, h = it.h * Math.PI / 180, back = it.back || 1;
  g.save(); g.strokeStyle = o.ink; g.lineWidth = (it.w || 5.5) * LK; g.lineCap = 'round';
  g.beginPath(); g.arc(cx, cy, R, a0 - h, a0 + h); g.stroke();
  g.lineWidth = 2.4 * LK;
  const n = Math.max(6, Math.round(R * h * 2 / 22));
  for (let i = 0; i <= n; i++) {
    const a = a0 - h + (2 * h) * i / n, px = cx + R * Math.cos(a), py = cy + R * Math.sin(a);
    const dx = Math.cos(a) * back, dy = Math.sin(a) * back, tx = -Math.sin(a), ty = Math.cos(a);
    g.beginPath(); g.moveTo(px, py); g.lineTo(px + (dx + tx * .75) * 15, py + (dy + ty * .75) * 15); g.stroke();
  }
  g.restore();
}
function planeMirror(g, o, it) {                              // a straight mirror from (x1,y1) to (x2,y2); the back is on the right of the direction of travel
  const { x1, y1, x2, y2 } = it, L = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / L, uy = (y2 - y1) / L, nx = -uy * (it.back || 1), ny = ux * (it.back || 1);
  g.save(); g.strokeStyle = o.ink; g.lineWidth = (it.w || 5.5) * LK; g.lineCap = 'round';
  g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); g.lineWidth = 2.4 * LK;
  const n = Math.floor(L / 20);
  for (let i = 0; i <= n; i++) {
    const px = x1 + ux * (L * i / n), py = y1 + uy * (L * i / n);
    g.beginPath(); g.moveTo(px, py); g.lineTo(px + (nx + ux * .8) * 16, py + (ny + uy * .8) * 16); g.stroke();
  }
  g.restore();
}
function lens(g, o, it) {
  const { x, y0, y1 } = it, t = it.t || 15, ym = (y0 + y1) / 2;
  g.save(); g.fillStyle = COL.lensf; g.strokeStyle = COL.lensl; g.lineWidth = 3 * LK; g.lineJoin = 'round';
  g.beginPath();
  if (it.kd === 'c') {                                        // diverging: thin in the middle
    const w = t * .22;
    g.moveTo(x - t, y0); g.lineTo(x + t, y0); g.quadraticCurveTo(x + 2 * w - t, ym, x + t, y1); g.lineTo(x - t, y1); g.quadraticCurveTo(x - 2 * w + t, ym, x - t, y0);
  } else {                                                     // converging: thick in the middle
    g.moveTo(x, y0); g.quadraticCurveTo(x + 2 * t, ym, x, y1); g.quadraticCurveTo(x - 2 * t, ym, x, y0);
  }
  g.closePath(); g.fill(); g.stroke();
  g.strokeStyle = 'rgba(59,127,196,.55)'; g.lineWidth = 2 * LK; g.setLineDash([6, 6]);
  g.beginPath(); g.moveTo(x, y0 - 8); g.lineTo(x, y1 + 8); g.stroke(); g.setLineDash([]);
  g.restore();
}
function slab(g, o, it) {                                     // a block of water / glass / oil
  const { x, y, w, h } = it, k = it.fl || 'water';
  const gr = g.createLinearGradient(0, y, 0, y + h);
  if (k === 'water') { gr.addColorStop(0, '#cfe7fb'); gr.addColorStop(1, '#8cc0ee'); }
  else if (k === 'glass') { gr.addColorStop(0, '#dff1fb'); gr.addColorStop(1, '#b8dcf3'); }
  else if (k === 'oil') { gr.addColorStop(0, '#f6ecc2'); gr.addColorStop(1, '#ead891'); }
  else { gr.addColorStop(0, '#eef5fc'); gr.addColorStop(1, '#dbe8f6'); }
  g.save(); g.fillStyle = gr; g.fillRect(x, y, w, h);
  if (it.edge !== 0) { g.strokeStyle = 'rgba(40,70,120,.55)'; g.lineWidth = 2 * LK; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.stroke(); }
  g.restore();
}
function poly(g, o, it, alpha) {
  const P = it.p, [L, seg] = polyLen(P);
  const dr = isTrace(it, L);
  g.save(); g.globalAlpha = dr ? 1 : alpha; g.lineJoin = 'round'; g.lineCap = 'round';
  g.beginPath(); g.moveTo(P[0], P[1]);
  let hx = P[0], hy = P[1];
  if (dr) {                                                       // a curve (graph, path, field line) is drawn from its start, a pen dot runs in front of it
    const reveal = L * alpha; let acc = 0;
    if (it.ti) {                                                  // the points were taken at equal time steps: the pen reaches them at equal times (a thrown ball: slow at the top, fast at the ends)
      const N = P.length / 2 - 1, f = alpha * N, k = Math.min(N, Math.floor(f));
      for (let i = 1; i <= k; i++) { g.lineTo(P[i * 2], P[i * 2 + 1]); hx = P[i * 2]; hy = P[i * 2 + 1]; }
      if (k < N) { const t = f - k; hx = P[k * 2] + (P[k * 2 + 2] - P[k * 2]) * t; hy = P[k * 2 + 1] + (P[k * 2 + 3] - P[k * 2 + 1]) * t; g.lineTo(hx, hy); }
    } else for (let i = 0; i < seg.length; i++) {
      const x1 = P[i * 2], y1 = P[i * 2 + 1], x2 = P[i * 2 + 2], y2 = P[i * 2 + 3];
      if (acc + seg[i] <= reveal + 1e-6) { g.lineTo(x2, y2); hx = x2; hy = y2; acc += seg[i]; }
      else { const t = seg[i] ? (reveal - acc) / seg[i] : 0; if (t > 0) { hx = x1 + (x2 - x1) * t; hy = y1 + (y2 - y1) * t; g.lineTo(hx, hy); } break; }
    }
  } else { for (let i = 2; i < P.length; i += 2) g.lineTo(P[i], P[i + 1]); if (it.z) g.closePath(); }
  if (it.f) { g.fillStyle = col(o, it.f); g.fill(); }
  if (it.c !== 0) { g.strokeStyle = col(o, it.c); g.lineWidth = (it.w || 3) * LK; g.setLineDash(it.d ? it.d.map((v) => v * LK) : []); g.stroke(); g.setLineDash([]); }
  if (dr && it.bl) {                                              // the moving body itself (a ball) sits at the head of its path
    const r = it.bl;
    g.fillStyle = 'rgba(0,0,0,.18)'; g.beginPath(); g.arc(hx + 2, hy + 3, r, 0, TAU); g.fill();
    g.fillStyle = it.bc || '#ff7a1a'; g.strokeStyle = it.bs || '#7a2e00'; g.lineWidth = 2.6 * LK;
    g.beginPath(); g.arc(hx, hy, r, 0, TAU); g.fill(); g.stroke();
    g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.arc(hx - r * .3, hy - r * .32, r * .3, 0, TAU); g.fill();
  } else if (dr && alpha > .01 && alpha < .995 && it.c !== 0) {
    g.fillStyle = col(o, it.c); g.strokeStyle = '#fff'; g.lineWidth = 2.6 * LK;
    g.beginPath(); g.arc(hx, hy, 7.5, 0, TAU); g.fill(); g.stroke();
  }
  g.restore();
}
function isTrace(it, L) { return !!it.st && !it.z && !it.f && it.c !== 0 && it.dr !== 0 && (L === undefined ? polyLen(it.p)[0] : L) > 50; }
function badge(g, o, it, alpha) {                             // the number of a ray in a small coloured disc
  const c = col(o, it.c || 'ray');
  g.save(); g.globalAlpha = alpha; g.fillStyle = c; g.beginPath(); g.arc(it.x, it.y, 14, 0, TAU); g.fill();
  g.fillStyle = '#fff'; g.font = `700 20px ${MT}`; g.direction = 'ltr'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(it.s, it.x, it.y + 1.5); g.restore();
}
function eye(g, o, it, alpha) {
  const { x, y } = it, s = it.z || 1;
  g.save(); g.globalAlpha = alpha; g.translate(x, y); g.scale(s * (it.fl ? -1 : 1), s);
  g.fillStyle = '#fff'; g.strokeStyle = o.ink; g.lineWidth = 3 * LK;
  g.beginPath(); g.moveTo(-26, 0); g.quadraticCurveTo(0, -24, 26, 0); g.quadraticCurveTo(0, 24, -26, 0); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = '#2a4a8a'; g.beginPath(); g.arc(4, 0, 10, 0, TAU); g.fill(); g.fillStyle = '#000'; g.beginPath(); g.arc(6, 0, 4.5, 0, TAU); g.fill();
  g.restore();
}

function wave(g, o, it, p, t) {                                 // a travelling sine wave: x0..x1 at height y, amplitude A, wavelength lam, speed sp (px/s)
  const ph = (x) => TAU * ((x - it.x0) / it.lam - t * (it.sp || 0) / it.lam) + (it.ph || 0);
  g.save(); g.globalAlpha = p; g.lineJoin = 'round';
  if (it.fl) {                                                   // thin lines from the axis to the wave (field arrows)
    g.strokeStyle = col(o, it.c); g.lineWidth = 1.8 * LK; g.globalAlpha = p * .55;
    for (let x = it.x0; x <= it.x1 + .1; x += it.fl) { const yy = it.y - it.A * Math.sin(ph(x)); g.beginPath(); g.moveTo(x, it.y); g.lineTo(x, yy); g.stroke(); }
    g.globalAlpha = p;
  }
  g.strokeStyle = col(o, it.c); g.lineWidth = (it.w || 4) * LK; g.lineCap = 'round'; g.beginPath();
  for (let x = it.x0, k = 0; x <= it.x1 + .1; x += 3, k++) { const yy = it.y - it.A * Math.sin(ph(x)); if (!k) g.moveTo(x, yy); else g.lineTo(x, yy); }
  g.stroke(); g.restore();
}
function emwave(g, o, it, p, t) {                               // E (vertical) and B (oblique, out of the page) fields of a light wave
  const { x0, x1, y, lam } = it, Ae = it.Ae || 70, Ab = it.Ab || 60, sp = it.sp || 0;
  const ph = (x) => TAU * ((x - x0) / lam - t * sp / lam);
  const zx = -.62, zy = .5;                                      // direction of the B field on the page
  g.save(); g.globalAlpha = p; g.lineCap = 'round'; g.lineJoin = 'round';
  const pts = (fn) => { g.beginPath(); for (let x = x0, k = 0; x <= x1 + .1; x += 3, k++) { const [a, b] = fn(x); if (!k) g.moveTo(a, b); else g.lineTo(a, b); } g.stroke(); };
  const cE = col(o, it.ce || 'blue'), cB = col(o, it.cb || 'orange');
  // B first (behind)
  g.strokeStyle = cB; g.fillStyle = cB; g.lineWidth = 1.8 * LK; g.globalAlpha = p * .6;
  for (let x = x0 + it.fl / 2; x <= x1; x += it.fl) { const s = Math.sin(ph(x)) * Ab; g.beginPath(); g.moveTo(x, y); g.lineTo(x + zx * s, y + zy * s); g.stroke(); }
  g.globalAlpha = p; g.lineWidth = 4 * LK; pts((x) => [x + zx * Math.sin(ph(x)) * Ab, y + zy * Math.sin(ph(x)) * Ab]);
  g.strokeStyle = cE; g.fillStyle = cE; g.lineWidth = 1.8 * LK; g.globalAlpha = p * .6;
  for (let x = x0; x <= x1; x += it.fl) { const s = Math.sin(ph(x)) * Ae; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y - s); g.stroke(); }
  g.globalAlpha = p; g.lineWidth = 4 * LK; pts((x) => [x, y - Math.sin(ph(x)) * Ae]);
  g.restore();
  lineP(g, x0 - 10, y, x1 + 16, y, 3.2, col(o, 'ink'), null); head(g, x1 + 34, y, 0, 18, col(o, 'ink'));
}
function ewave(g, o, it, p, t) {                               // trains of a light wave: E (blue) and B (green) oscillate in a plane turned by th degrees about the axis; the trains travel to the right
  const { x0, x1, y, lam } = it, Ae = it.Ae || 40, Ab = it.Ab || 32, sp = it.sp || 0, Lp = it.Lp || lam * 3.4, du = it.du || .78, fl = it.fl || 5;
  const th = (it.th || 0) * Math.PI / 180, cs = Math.cos(th), sn = Math.sin(th), vx = it.vx ?? .55, vy = it.vy ?? .3;
  const ex = sn * vx, ey = -cs + sn * vy, bx = cs * vx, by = sn + cs * vy;                 // the screen directions of E and B (u = up, v = oblique)
  const ph = (x) => TAU * ((x - x0) / lam - t * sp / lam + (it.ph || 0));
  const env = (x) => { let f = (((x - x0 - t * sp - (it.sh || 0)) / Lp) % 1 + 1) % 1; return (f < du ? Math.sin(Math.PI * f / du) : 0) * ss(clamp((x - x0) / 46, 0, 1)) * ss(clamp((x1 - 12 - x) / 60, 0, 1)); };
  const cE = col(o, it.ce || '#1e6fd9'), cB = col(o, it.cb || '#22a35a'), cA = col(o, it.ca || '#d11524');
  g.save(); g.globalAlpha = p; g.lineCap = 'round'; g.lineJoin = 'round';
  const one = (A, dx, dy, c) => {
    g.strokeStyle = c; g.lineWidth = 1.7 * LK; g.globalAlpha = p * .5;
    for (let x = x0; x <= x1; x += fl) { const s = env(x) * A * Math.sin(ph(x)); if (Math.abs(s) < .8) continue; g.beginPath(); g.moveTo(x, y); g.lineTo(x + dx * s, y + dy * s); g.stroke(); }
    g.globalAlpha = p; g.lineWidth = 3.6 * LK; g.beginPath();
    for (let x = x0, k = 0; x <= x1 + .1; x += 2, k++) { const s = env(x) * A * Math.sin(ph(x)); if (!k) g.moveTo(x + dx * s, y + dy * s); else g.lineTo(x + dx * s, y + dy * s); }
    g.stroke();
  };
  one(Ab, bx, by, cB); one(Ae, ex, ey, cE);
  g.globalAlpha = p; lineP(g, x0, y, x1 - 10, y, 3.4, cA, null); head(g, x1 + 8, y, 0, 18, cA);
  g.restore();
}
function wfronts(g, o, it, p, t) {                             // a family of travelling wave fronts that meet the line y = y0 at x = x0 + k*Lam + V*t, drawn as segments (dx, dy)*len inside a clip box
  const [bx0, by0, bx1, by1] = it.box;
  g.save(); g.globalAlpha = p; g.beginPath(); g.rect(bx0, by0, bx1 - bx0, by1 - by0); g.clip();
  g.strokeStyle = col(o, it.c || 'ink'); g.lineWidth = (it.w || 2.6) * LK; g.lineCap = 'round'; g.setLineDash(it.d ? it.d.map((v) => v * LK) : []);
  const ph = ((it.V || 0) * t) % it.Lam;
  const k0 = Math.floor((bx0 - it.x0 - ph) / it.Lam) - 8, k1 = Math.ceil((bx1 - it.x0 - ph) / it.Lam) + 8;
  for (let k = k0; k <= k1; k++) {
    const x = it.x0 + k * it.Lam + ph;
    g.beginPath(); g.moveTo(x, it.y0); g.lineTo(x + it.dx * it.len, it.y0 + it.dy * it.len); g.stroke();
  }
  g.restore();
}

// ---- particles that jitter about their places (the hotter, the wider) ----
const PCACHE = new WeakMap();
function parts(g, o, it, p, t) {
  const [x0, y0, x1, y1] = it.box;
  let P = PCACHE.get(it);
  if (!P) {
    const n = it.n, w = x1 - x0, h = y1 - y0;
    const cols = Math.max(1, Math.round(Math.sqrt(n * w / h))), rows = Math.ceil(n / cols), cw = w / cols, ch = h / rows;
    let sd = it.seed || 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
    P = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      if (P.length >= n) break;
      P.push([x0 + (c + .5 + (rnd() - .5) * .45) * cw, y0 + (r + .5 + (rnd() - .5) * .45) * ch, rnd() * TAU, rnd() * TAU, .75 + rnd() * .5, .75 + rnd() * .5]);
    }
    PCACHE.set(it, P);
  }
  g.save(); g.globalAlpha = p;
  if (it.el) { g.beginPath(); g.ellipse(it.el[0], it.el[1], it.el[2], it.el[3], 0, 0, TAU); g.clip(); }
  const A = it.A || 2, fr = it.fr || 1.4, r = it.r || 6, c = col(o, it.f || 'ink'), ec = it.c ? col(o, it.c) : null;
  for (const q of P) {
    const x = q[0] + A * Math.sin(TAU * fr * q[4] * t + q[2]), y = q[1] + A * Math.cos(TAU * fr * q[5] * t + q[3]);
    g.beginPath(); g.arc(x, y, r, 0, TAU); g.fillStyle = c; g.fill();
    if (ec) { g.strokeStyle = ec; g.lineWidth = 1.2 * LK; g.stroke(); }
  }
  g.restore();
}
// ---- packets of energy travelling along a line ----
function flow(g, o, it, p, t) {
  const n = it.n || 4, T = it.T || 2.4, r = it.r || 5, c = col(o, it.c || 'ink');
  g.save(); g.fillStyle = c;
  for (let i = 0; i < n; i++) {
    const u = (((t / T) + i / n) % 1 + 1) % 1, a = Math.pow(Math.sin(Math.PI * u), .7) * p;
    const x = it.x1 + (it.x2 - it.x1) * u, y = it.y1 + (it.y2 - it.y1) * u;
    g.globalAlpha = a; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  }
  g.restore();
}
// ---- a standing wave between x0 and x1 (n half-waves; both ends fixed, or `cl`: 'f' = free end at the right / 'l' = free end at the left, the others fixed) ----
function standing(g, o, it, p, t) {
  const L = it.x1 - it.x0, n = it.n || 1, T = it.T || 3, A = it.A || 40, c = col(o, it.c || 'red');
  // the shape: fixed-fixed sin(n pi s); an end that is free makes a quarter-wave: sin((n - 1/2) pi s) (n counted from 1) from the fixed end
  const shape = (s) => it.cl === 'f' ? Math.sin((n - .5) * Math.PI * s) : it.cl === 'l' ? Math.sin((n - .5) * Math.PI * (1 - s)) : it.cl === 'o' ? Math.cos(n * Math.PI * s) : Math.sin(n * Math.PI * s);
  const cu = (amp, w, al, dash) => {
    g.globalAlpha = p * al; g.lineWidth = w * LK; g.setLineDash(dash || []);
    g.beginPath();
    for (let k = 0; k <= 160; k++) { const s = k / 160, x = it.x0 + L * s, y = it.y - amp * A * shape(s); if (!k) g.moveTo(x, y); else g.lineTo(x, y); }
    g.stroke();
  };
  g.save(); g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = c;
  if (it.ev) { cu(1, 1.6, .55); cu(-1, 1.6, .55); }                        // the envelope
  if (it.sn) for (let k = 1; k < it.sn; k++) cu(Math.cos(Math.PI * k / it.sn) * .98, 1.2, .35);   // faint earlier snapshots
  const ph = it.fixed ? 0 : Math.cos(TAU * t / T);
  cu(ph, it.w || 4.2, 1);
  g.restore();
}
// ---- a pendulum swinging about its pivot (x, y): string length L, bob radius r, amplitude a (deg), period T (s) ----
function pendulum(g, o, it, p, t) {
  const th = (it.a || 15) * Math.PI / 180 * Math.cos(TAU * t / (it.T || 2) + (it.ph || 0));
  const bx = it.x + it.L * Math.sin(th), by = it.y + it.L * Math.cos(th), r = it.r || 22, c = col(o, it.c || 'blue');
  g.save(); g.globalAlpha = p; g.strokeStyle = col(o, 'ink'); g.lineWidth = 2.6 * LK; g.beginPath(); g.moveTo(it.x, it.y); g.lineTo(bx, by - r * Math.cos(th)); g.stroke();
  const gr = g.createRadialGradient(bx - r * .35, by - r * .35, r * .1, bx, by, r); gr.addColorStop(0, '#ffffff'); gr.addColorStop(.25, c); gr.addColorStop(1, c);
  g.fillStyle = gr; g.beginPath(); g.arc(bx, by, r, 0, TAU); g.fill();
  g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 1.4 * LK; g.stroke(); g.restore();
}
// ---- circular wave fronts leaving a source at (x, y): spacing Lam, speed V, up to radius R; a source that moves at vs (to the right) is drawn from its own frame ----
function ripples(g, o, it, p, t) {
  const Lam = it.Lam || 40, V = it.V || 60, vs = it.vs || 0, c = col(o, it.c || 'blue');
  g.save(); g.globalAlpha = p; g.strokeStyle = c; g.lineWidth = (it.w || 2.4) * LK;
  if (it.box) { const [a, b, d, e] = it.box; g.beginPath(); g.rect(a, b, d - a, e - b); g.clip(); }
  const ph = (V * t) % Lam;
  for (let r = ph; r < (it.R || 200); r += Lam) {
    if (r < 1.5) continue;
    const cx = it.x - vs * r / V;                                   // where the source was when this front left it
    g.globalAlpha = p * (1 - .6 * r / (it.R || 200));
    g.beginPath(); g.arc(cx, it.y, r, 0, TAU); g.stroke();
  }
  g.restore();
}
// ---- charges drifting round a circuit: n dots travelling along the poly-line p (a closed loop when it ends where it starts) ----
function current(g, o, it, p, t) {
  const P = it.p, seg = []; let L = 0;
  for (let i = 2; i < P.length; i += 2) { const l = Math.hypot(P[i] - P[i - 2], P[i + 1] - P[i - 1]); seg.push(l); L += l; }
  const n = it.n || 14, T = it.T || 6, r = it.r || 5, c = col(o, it.c || 'blue');
  g.save(); g.globalAlpha = p; g.fillStyle = c;
  for (let i = 0; i < n; i++) {
    let d = ((((t / T) + i / n) % 1) + 1) % 1 * L, k = 0;
    while (k < seg.length - 1 && d > seg[k]) { d -= seg[k]; k++; }
    const f = seg[k] ? d / seg[k] : 0;
    g.beginPath(); g.arc(P[2 * k] + (P[2 * k + 2] - P[2 * k]) * f, P[2 * k + 1] + (P[2 * k + 3] - P[2 * k + 1]) * f, r, 0, TAU); g.fill();
  }
  g.restore();
}
// ---- the apparatus of Joule: falling weights turn the paddles in the water ----
function joule(g, o, it, p, t) {
  const T = it.T || 7, u = (((t / T) % 1) + 1) % 1, s = Math.min(1, u / .82), fall = 96 * s;
  const th = TAU * 3.2 * s, ink = col(o, 'ink');
  g.save(); g.globalAlpha = p; g.translate(it.x, it.y); const k = it.s || 1; g.scale(k, k);
  const rope = (x1, y1, x2, y2) => { g.strokeStyle = '#5a4634'; g.lineWidth = 2.6; g.lineCap = 'round'; g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); };
  // the vessel
  const cx = 150, topY = 138, botY = 332, rx = 82, ry = 17;
  const wr = Math.round(108 + 70 * s), wg = Math.round(196 - 10 * s), wb = Math.round(239 - 50 * s);
  g.fillStyle = `rgba(${wr},${wg},${wb},.92)`;
  g.beginPath(); g.moveTo(cx - rx, topY + 16); g.lineTo(cx - rx, botY); g.ellipse(cx, botY, rx, ry, 0, Math.PI, 0, true); g.lineTo(cx + rx, topY + 16); g.ellipse(cx, topY + 16, rx, ry, 0, 0, Math.PI, true); g.closePath(); g.fill();
  // the axle and the paddles
  g.strokeStyle = '#7a4a2a'; g.lineWidth = 7; g.lineCap = 'butt'; g.beginPath(); g.moveTo(cx, 78); g.lineTo(cx, botY - 6); g.stroke();
  for (const [vy, ph] of [[214, 0], [278, Math.PI / 2]]) {
    const c = Math.cos(th + ph), sg = Math.sin(th + ph), L = 64 * Math.abs(c) + 3;
    g.fillStyle = sg > 0 ? '#6e3d1f' : '#8e5a33'; g.strokeStyle = '#4a2812'; g.lineWidth = 1.6;
    g.beginPath(); g.moveTo(cx - L, vy + 20); g.lineTo(cx + L, vy - 20); g.lineTo(cx + L, vy - 2); g.lineTo(cx - L, vy + 38); g.closePath(); g.fill(); g.stroke();
  }
  g.fillStyle = 'rgba(255,255,255,.2)'; g.beginPath(); g.ellipse(cx, topY + 16, rx, ry, 0, 0, TAU); g.fill();
  g.strokeStyle = '#2f7fae'; g.lineWidth = 3.4; g.beginPath(); g.ellipse(cx, topY, rx + 6, ry + 2, 0, 0, TAU); g.stroke();
  g.beginPath(); g.moveTo(cx - rx - 6, topY); g.lineTo(cx - rx - 6, botY); g.ellipse(cx, botY, rx + 6, ry + 2, 0, Math.PI, 0, true); g.lineTo(cx + rx + 6, topY); g.stroke();
  // the thermometer
  g.fillStyle = '#f4f6f8'; g.strokeStyle = '#8895a0'; g.lineWidth = 1.6; g.fillRect(cx - 52, topY - 6, 8, 96); g.strokeRect(cx - 52, topY - 6, 8, 96);
  g.fillStyle = '#e02020'; const hm = 24 + 52 * s; g.fillRect(cx - 50, topY + 84 - hm, 4, hm);
  // the drum, the pulleys and the ropes
  const dy = 64; g.fillStyle = '#3d8fc0'; g.beginPath(); g.ellipse(cx, dy + 12, 32, 9, 0, 0, TAU); g.fill();
  g.fillStyle = '#4aa3d6'; g.fillRect(cx - 32, dy - 4, 64, 16); g.fillStyle = '#7bc4ee'; g.beginPath(); g.ellipse(cx, dy - 4, 32, 9, 0, 0, TAU); g.fill();
  g.strokeStyle = '#3a2a1c'; g.lineWidth = 3; g.beginPath(); g.moveTo(cx - 32, dy + 4); g.lineTo(cx + 32, dy + 4); g.stroke();
  for (const px of [44, 256]) { g.fillStyle = '#3d8fc0'; g.beginPath(); g.arc(px, 40, 19, 0, TAU); g.fill(); g.fillStyle = '#9fd6f4'; g.beginPath(); g.arc(px, 40, 8, 0, TAU); g.fill(); }
  rope(cx - 32, dy + 4, 44, 22); rope(cx + 32, dy + 4, 256, 22);
  for (const wx of [25, 275]) {
    rope(wx, 40, wx, 168 + fall);
    const gx = wx - 22, gy = 168 + fall;
    g.fillStyle = '#c5ccd2'; g.fillRect(gx, gy, 44, 62); g.fillStyle = '#e6eaed'; g.beginPath(); g.ellipse(wx, gy, 22, 6, 0, 0, TAU); g.fill();
    g.fillStyle = 'rgba(0,0,0,.14)'; g.fillRect(wx + 6, gy, 16, 62); g.strokeStyle = '#6a737a'; g.lineWidth = 1.6; g.strokeRect(gx, gy, 44, 62);
    g.strokeStyle = ink; g.lineWidth = 2.4; g.setLineDash([4, 4]); g.beginPath(); g.moveTo(wx + 36, 168); g.lineTo(wx + 36, 168 + fall); g.stroke(); g.setLineDash([]);
  }
  // the turning arrow at the top
  g.strokeStyle = '#d11524'; g.fillStyle = '#d11524'; g.lineWidth = 3; g.beginPath(); g.ellipse(cx, 36, 40, 10, 0, Math.PI * .1 + th % TAU, Math.PI * 1.55 + th % TAU); g.stroke();
  g.restore();
}

function drawItem(g, o, it, p, t) {
  const m = it.mv;
  if (!m) return drawItem0(g, o, it, p, t);
  if (m.kf) {                                    // key-frames [[u, dx, dy], ...] over one period T (a collision, a drift): the item is moved along them
    const K = m.kf; const u = Math.max(0, Math.min(1, t / (m.T || 6) + (m.ph || 0)));      // plays once and stays in its last position
    let i = 0; while (i < K.length - 2 && u > K[i + 1][0]) i++;
    const A = K[i], B = K[i + 1], w = B[0] > A[0] ? clamp((u - A[0]) / (B[0] - A[0]), 0, 1) : 1;
    const fade = Math.min(1, u / .05);
    g.save(); g.globalAlpha *= fade; g.translate(A[1] + (B[1] - A[1]) * w, (A[2] || 0) + ((B[2] || 0) - (A[2] || 0)) * w);
    drawItem0(g, o, it, p * fade, t); g.restore(); return;
  }
  const T = m.T || 4; let u = (t / T + (m.ph || 0)) % 1; if (u < 0) u += 1;
  let s = u, fade = 1;
  const md = m.m || 'saw';
  if (md === 'tri') s = u < .5 ? u * 2 : 2 - 2 * u;
  else if (md === 'sin') s = .5 - .5 * Math.cos(TAU * u);
  else if (md === 'hold') { s = Math.min(1, u / (m.f || .8)); fade = Math.min(1, u / .05, (1 - u) / .08); }
  else if (md === 'fade') fade = Math.min(1, u / .12, (1 - u) / .12);
  if (m.e) s = ss(s);
  g.save(); g.translate((m.dx || 0) * s, (m.dy || 0) * s);
  if (m.sc) { const k = m.sc[2] + (m.sc[3] - m.sc[2]) * s; g.translate(m.sc[0], m.sc[1]); g.scale(k, k); g.translate(-m.sc[0], -m.sc[1]); }
  if (m.sy) { const k = m.sy[1] + (m.sy[2] - m.sy[1]) * s; g.translate(0, m.sy[0]); g.scale(1, k); g.translate(0, -m.sy[0]); }
  drawItem0(g, o, it, p * fade, t); g.restore();
}
function drawItem0(g, o, it, p, t) {
  switch (it.k) {
    case 'pt': parts(g, o, it, p, t); break;
    case 'fl': flow(g, o, it, p, t); break;
    case 'cur': current(g, o, it, p, t); break;
    case 'sw': standing(g, o, it, p, t); break;
    case 'pnd': pendulum(g, o, it, p, t); break;
    case 'rw': ripples(g, o, it, p, t); break;
    case 'jl': joule(g, o, it, p, t); break;
    case 'wf': wfronts(g, o, it, p, t); break;
    case 'wv': wave(g, o, it, p, t); break;
    case 'emw': emwave(g, o, it, p, t); break;
    case 'ew': ewave(g, o, it, p, t); break;
    case 'ln': if (it.gr) { const q = it._q ?? 1; g.save(); g.globalAlpha *= Math.min(1, p * 4); lineP(g, it.x1, it.y1, it.x1 + (it.x2 - it.x1) * q, it.y1 + (it.y2 - it.y1) * q, it.w || 3, col(o, it.c), it.d); g.restore(); }   // grows with the body that draws it
      else lineP(g, it.x1, it.y1, it.x2, it.y2, it.w || 3, col(o, it.c), it.d); break;
    case 'rd': readout(g, o, it, p); break;
    case 'ar': { const c = col(o, it.c), a = Math.atan2(it.y2 - it.y1, it.x2 - it.x1), hs = it.h || 17;
      if (it.fr) { g.save(); g.globalAlpha *= Math.min(1, p * 3); lineP(g, it.x1, it.y1, it.x2 - Math.cos(a) * hs * .6, it.y2 - Math.sin(a) * hs * .6, it.w || 3, c, it.d); head(g, it.x2, it.y2, a, hs, c); g.restore(); break; }   // slides in whole (tail to head construction)
      const q = it.st ? p : 1, X2 = it.x1 + (it.x2 - it.x1) * q, Y2 = it.y1 + (it.y2 - it.y1) * q, hq = hs * Math.min(1, q * 2.2);   // the arrow grows out of its tail
      if (q < .02) break;
      lineP(g, it.x1, it.y1, X2 - Math.cos(a) * hq * .6, Y2 - Math.sin(a) * hq * .6, it.w || 3, c, it.d); head(g, X2, Y2, a, hq, c); break; }
    case 'dm': { const c = col(o, it.c), a = Math.atan2(it.y2 - it.y1, it.x2 - it.x1), hs = it.h || 14;      // a dimension arrow with a head at both ends
      lineP(g, it.x1, it.y1, it.x2, it.y2, it.w || 2.4, c, it.d); head(g, it.x2, it.y2, a, hs, c); head(g, it.x1, it.y1, a + Math.PI, hs, c); break; }
    case 'pl': poly(g, o, it, p); break;
    case 'ci': g.save(); g.globalAlpha = p; if (it.cm) g.globalCompositeOperation = it.cm; g.beginPath(); g.arc(it.x, it.y, it.r, 0, TAU);
      if (it.f) { g.fillStyle = col(o, it.f); g.fill(); }
      if (it.c !== 0) { g.strokeStyle = col(o, it.c); g.lineWidth = (it.w || 2.5) * LK; g.stroke(); } g.restore(); break;
    case 'arc': g.save(); g.globalAlpha = p; g.strokeStyle = col(o, it.c); g.lineWidth = (it.w || 2.6) * LK; g.setLineDash(it.d ? it.d.map((v) => v * LK) : []);
      g.beginPath(); g.arc(it.x, it.y, it.r, it.a0 * Math.PI / 180, it.a1 * Math.PI / 180); g.stroke(); g.restore(); break;
    case 'tx': txt(g, o, it, p); break;
    case 'cap': cap(g, o, it, p); break;
    case 'ray': ray(g, o, it, p, t); break;
    case 'bd': badge(g, o, it, p); break;
    case 'ob': objArrow(g, o, it, p); break;
    case 'mr': mirror(g, o, it); break;
    case 'pm': planeMirror(g, o, it); break;
    case 'ls': lens(g, o, it); break;
    case 'sl': slab(g, o, it); break;
    case 'ey': eye(g, o, it, p); break;
    case 'dot': g.save(); g.globalAlpha = p; g.fillStyle = col(o, it.c); g.beginPath(); g.arc(it.x, it.y, it.r || 6, 0, TAU); g.fill(); g.restore(); break;
    default: break;
  }
}

export function sceneCycle(sc) { return T0 + (sc.n || 0) * (sc.D || 2.2) + HOLD; }
const CONT = new Set(['pt', 'fl', 'cur', 'sw', 'pnd', 'rw', 'jl', 'wf', 'wv', 'emw', 'ew']);
// a figure with a wave, a flow, a pendulum ... keeps moving for ever (its steps still play only once)
function continuous(sc) {
  if (sc._c == null) sc._c = sc.items.some((it) => CONT.has(it.k) || (it.mv && !it.mv.kf)) ? 1 : 0;
  return sc._c === 1;
}
// when the figure is finished (0: it never ends)
export function sceneEnd(sc) {
  if (continuous(sc)) return 0;
  let e = sceneCycle(sc);
  if (sc.per) for (const it of sc.items) if (it.mv && it.mv.kf) e = Math.max(e, (it.mv.T || 6) * (1 - (it.mv.ph || 0)) + .3);
  return e;
}
export function drawScene(sc, g, o, tm) {
  const D = sc.D || 2.2, n = sc.n || 0, Tc = sceneCycle(sc), u = Math.min(tm, Tc);          // plays once and then keeps its last picture (it starts again only when «دووبارە» is pressed)
  const tmo = sc.per || continuous(sc) ? tm : u;                       // the time the moving items go by
  g.save();
  if (sc.bg) { g.fillStyle = sc.bg; g.fillRect(0, 0, sc.W, sc.H); }
  for (const it of sc.items) {
    let p = 1, q = 1;
    if (it.st) {
      const pk = clamp((u - T0 - (it.st - 1) * D) / (D * (it.sp || 1)), 0, 1);       // `sp`: the item takes several steps
      const isRay = it.k === 'ray';
      const isArr = it.k === 'ar' || it.k === 'dm';
      const isTr = it.k === 'pl' && isTrace(it);
      const a = it.a ?? (isRay ? 0 : isTr ? .03 : isArr ? .04 : .74), b = it.b ?? (isRay ? .78 : isTr ? .8 : isArr ? .6 : .92);
      p = clamp((pk - a) / (b - a), 0, 1);
      if (!isRay && !isTr) p = ss(p);
      q = it.mw ? ss(clamp((pk - it.mw[0]) / (it.mw[1] - it.mw[0]), 0, 1)) : p;       // `mw`: the window of its movement (a ball on a ruler), apart from the window it appears in
    }
    if (p <= 0 && !it.bl) continue;
    it._q = q;
    if (it.fr) {                                                  // the item flies in: it starts displaced by `fr` and glides to its place while it appears
      const e = 1 - q; g.save(); g.translate(it.fr[0] * e, it.fr[1] * e);
      drawItem(g, o, it, p, tmo); g.restore();
    } else drawItem(g, o, it, p, tmo);
  }
  g.restore();
}
// the registry entry of a figure made from data
export function sceneAnim(sc, bw) {
  const rest = sc.rest ?? (T0 + (sc.n || 0) * (sc.D || 2.2) + HOLD * .5);
  return { W: sc.W, H: sc.H, rest, end: sceneEnd(sc), bw: bw || 520, draw: (g, o, tm) => drawScene(sc, g, o, tm) };
}
