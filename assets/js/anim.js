// Live drawings (animations) shared by the booklet and the handwriting board.
// A figure is a function of time: draw(g, o, tm) paints into a box of W x H units (the caller scales it).
// In the booklet a tap starts / stops the figure; on the board the player calls the same function while the figure is "live".
// A figure rests in the same picture as the printed drawing (time `rest`); the first tap starts it from the beginning.

import { sceneAnim } from './scene.js';

const TAU = Math.PI * 2;
const KT = '"Vazirmatn","Noto Sans Arabic","Segoe UI",Arial,sans-serif';
const MT = '"STIX Two Math","Times New Roman",serif';
const LK = 1.45;                                   // the strokes are drawn a little heavier than the numbers say
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const ease = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const seg = (tm, a, b) => clamp((tm - a) / (b - a), 0, 1);      // 0..1 while tm runs from a to b

export function animFontsReady() {
  const f = document.fonts;
  if (!f?.load) return Promise.resolve();
  return Promise.all([f.load(`700 20px ${KT}`, 'ابج٠١٢'), f.load(`600 20px ${MT}`, 'FTNx'), f.load(`700 20px ${KT}`, 'AB 12')]).catch(() => {});
}

// ---------------------------------------------------------------- drawing helpers (units of the figure)
function line(g, x1, y1, x2, y2, w, c) {
  g.strokeStyle = c; g.lineWidth = w * LK; g.lineCap = 'round';
  g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
}
function arrow(g, x1, y1, x2, y2, w, head, c) {
  head *= 1.15;
  const a = Math.atan2(y2 - y1, x2 - x1), bx = x2 - head * .85 * Math.cos(a), by = y2 - head * .85 * Math.sin(a), l = .42;
  line(g, x1, y1, bx, by, w, c);
  g.fillStyle = c;
  g.beginPath();
  g.moveTo(x2, y2);
  g.lineTo(x2 - head * Math.cos(a - l), y2 - head * Math.sin(a - l));
  g.lineTo(bx, by);
  g.lineTo(x2 - head * Math.cos(a + l), y2 - head * Math.sin(a + l));
  g.closePath(); g.fill();
}
function kt(g, o, s, x, y, size, opt = {}) {          // Kurdish label, bold
  g.font = `${opt.weight || 700} ${size}px ${KT}`;
  g.direction = 'rtl'; g.textAlign = opt.align || 'center'; g.textBaseline = 'alphabetic';
  g.fillStyle = opt.color || o.ink;
  g.fillText(s, x, y);
}
function ktl(g, o, arr, x, y, size, lh, opt) {         // several lines, the block centred vertically on y
  lh = lh || size * 1.5;
  const y0 = y - (arr.length - 1) * lh / 2;
  arr.forEach((t, i) => kt(g, o, t, x, y0 + i * lh + size * .35, size, opt));
}
function mt(g, o, s, x, y, size, opt = {}) {           // letters and numbers of a formula
  g.font = `${opt.italic ? 'italic ' : ''}${opt.weight || 600} ${size}px ${opt.font || MT}`;
  g.direction = 'ltr'; g.textAlign = opt.align || 'center'; g.textBaseline = 'alphabetic';
  g.fillStyle = opt.color || o.ink;
  g.fillText(s, x, y);
}
function capt(g, o, label, num, x, y, size) {          // «وێنەی 16-2»: the number keeps its left-to-right order
  g.font = `700 ${size}px ${KT}`;
  g.direction = 'rtl';
  const w1 = g.measureText(label).width, w2 = g.measureText(num).width, gap = size * .32, tot = w1 + gap + w2;
  g.fillStyle = o.ink; g.textBaseline = 'alphabetic';
  g.textAlign = 'right'; g.direction = 'rtl'; g.fillText(label, x + tot / 2, y);
  g.textAlign = 'left'; g.direction = 'ltr'; g.fillText(num, x - tot / 2, y);
}
function ball(g, x, y, r, cols, stroke, lw = 1.4) {
  const gr = g.createRadialGradient(x - r * .3, y - r * .4, r * .08, x, y, r);
  gr.addColorStop(0, cols[0]); gr.addColorStop(.55, cols[1]); gr.addColorStop(1, cols[2]);
  g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  g.strokeStyle = stroke; g.lineWidth = lw * LK; g.stroke();
}
const GREEN = ['#8be39a', '#2fa24a', '#17662b'], REDB = ['#ff9a7e', '#ea4a30', '#a62412'];
function electron(g, x, y, r = 9) {
  ball(g, x, y, r, GREEN, '#17662b', 1.2);
  line(g, x - r * .42, y, x + r * .42, y, 1.6, '#0f4a1e');
}
// a helical spring seen from the side: the front half of every turn dark, the back half light (the wire is thick, the coil keeps its width)
function coil(g, cx, ya, yb, r, turns, wire = 2.4, front = '#7a3b2a', back = '#dcc0b6') {
  const n = Math.max(60, Math.floor(turns * 36)), e = r * .32;
  const P = [];
  for (let i = 0; i <= n; i++) { const th = TAU * turns * i / n; P.push([cx + r * Math.cos(th), ya + (yb - ya) * i / n + e * Math.sin(th), Math.sin(th) > 0]); }
  const runs = [];
  let cur = [P[0]], f = P[0][2];
  for (let i = 1; i <= n; i++) { cur.push(P[i]); if (P[i][2] !== f) { runs.push([cur, f]); cur = [P[i]]; f = P[i][2]; } }
  runs.push([cur, f]);
  g.lineCap = g.lineJoin = 'round';
  for (const pass of [false, true]) {                     // back first, then the front
    g.strokeStyle = pass ? front : back;
    g.lineWidth = (pass ? wire * 1.3 : wire * 1.05) * LK;
    for (const [pts, fr] of runs) {
      if (fr !== pass) continue;
      g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
      g.stroke();
    }
  }
}
function weightBlock(g, x, y, w = 34, h = 17) {
  const gr = g.createLinearGradient(0, y, 0, y + h);
  gr.addColorStop(0, '#d9a24f'); gr.addColorStop(1, '#8f5d1c');
  g.fillStyle = gr; g.strokeStyle = '#5a3a12'; g.lineWidth = 1.6 * LK;
  g.beginPath(); g.roundRect(x - w / 2, y, w, h, 2); g.fill(); g.stroke();
  g.fillStyle = 'rgba(255,255,255,.35)'; g.beginPath(); g.roundRect(x - w / 2 + 3, y + 3, w - 6, 3, 1.5); g.fill();
}
function hookWeight(g, x, y) {                          // a hook at y and the weight under it
  line(g, x, y, x, y + 12, 2, '#444');
  g.strokeStyle = '#444'; g.lineWidth = 2 * LK; g.beginPath(); g.arc(x, y + 18, 6, 0, TAU); g.stroke();
  weightBlock(g, x, y + 24);
}
const dot = (g, x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); };

// ---------------------------------------------------------------- springs one after the other (fig. 16-2)
const T0 = 1.5;                                          // base period (s)
function chain(g, x, y0, n, sg, gap, tm) {              // n springs in a row: every spring stretches the same, the total is n times as much
  const w = TAU / (T0 * Math.sqrt(n)), d = 7 * Math.sin(w * tm);
  let y = y0;
  const mids = [];
  for (let i = 0; i < n; i++) {
    const L = sg + d;
    coil(g, x, y, y + L, 14, 6, 2.4);
    mids.push(y + L / 2);
    y += L;
    if (i < n - 1) { line(g, x, y, x, y + gap, 2, '#555'); dot(g, x, y + gap / 2, 4.5, '#222'); y += gap; }
  }
  hookWeight(g, x, y);
  return mids;
}
function drawSeries(g, o, tm) {
  line(g, 210, 36, 420, 36, 2.4, o.ink);
  dot(g, 250, 36, 5, o.ink); dot(g, 340, 36, 5, o.ink);
  chain(g, 250, 36, 3, 78, 18, tm);
  const m = chain(g, 340, 36, 2, 78, 18, tm);
  capt(g, o, 'وێنەی', '16-2', 100, 40, 28);
  ktl(g, o, ['سپرینگە دوایەك', 'بەستراوەکان لەژێر', 'هەمان کاریگەری', 'کێشدا.'], 104, 116, 22, 32);
  kt(g, o, 'دوو', 486, 196, 20); kt(g, o, 'سپرینگ', 486, 224, 20);
  line(g, 446, 160, 346, m[0], 1.5, '#888'); line(g, 446, 160, 346, m[1], 1.5, '#888');
}

// ---------------------------------------------------------------- springs side by side (fig. 18-2): every spring takes a share of the load
function bundle(g, o, xs, x1, x2, y1, n, tm) {
  const w = TAU / (T0 / Math.sqrt(n)), d = (26 / n) * Math.sin(w * tm), yb = y1 + d;
  for (const x of xs) coil(g, x, 36, yb, 11, 11, 2.2);
  g.fillStyle = o.ink; g.beginPath(); g.roundRect(x1, yb, x2 - x1, 9, 2); g.fill();
  hookWeight(g, (x1 + x2) / 2, yb + 9);
}
function drawParallel(g, o, tm) {
  line(g, 50, 36, 500, 36, 2.4, o.ink);
  for (const x of [96, 136, 176, 356, 396]) dot(g, x, 36, 5, o.ink);
  bundle(g, o, [96, 136, 176], 76, 196, 190, 3, tm);
  bundle(g, o, [356, 396], 336, 416, 190, 2, tm);
  capt(g, o, 'وێنەی', '18-2', 280, 316, 28);
  ktl(g, o, ['سپرینگی هاوڕێك بەستراو لەژێر', 'کاریگەری هەمان کێشدا.'], 280, 358, 22, 32);
}

// ---------------------------------------------------------------- two systems carrying 10 N
function drawTwo(g, o, tm) {
  const w1 = TAU / (T0 * Math.sqrt(2)), w2 = TAU / (T0 / Math.sqrt(2));
  const d1 = 6 * Math.sin(w1 * tm), d2 = 13 * Math.sin(w2 * tm);        // one after the other: twice the stretch; side by side: half of it
  const B = '#7a3b2a', TEAL = '#1b8a95';
  line(g, 80, 34, 200, 34, 2.4, B);
  const s1 = 78 + d1, j = 34 + s1, s2e = j + 14 + s1;
  coil(g, 140, 34, j, 12, 5, 2.2, B, '#dcc0b6');
  line(g, 140, j, 140, j + 14, 2, '#555');
  coil(g, 140, j + 14, s2e, 12, 5, 2.2, B, '#dcc0b6');
  line(g, 140, s2e, 140, s2e + 18, 2, '#555');
  g.fillStyle = o.paper || 'rgba(255,255,255,0)'; g.strokeStyle = B; g.lineWidth = 2.2 * LK;
  g.beginPath(); g.rect(116, s2e + 18, 48, 36); g.fill(); g.stroke();
  mt(g, o, '10 N', 140, s2e + 96, 26, { weight: 700, font: KT });
  line(g, 330, 34, 590, 34, 2.4, TEAL);
  const yb = 190 + d2;
  for (const x of [372, 548]) { line(g, x, 34, x, 50, 2, TEAL); coil(g, x, 50, yb, 12, 6, 2.2, TEAL, '#b8dadd'); line(g, x, yb, x, yb + 16, 2, TEAL); }
  g.fillStyle = TEAL; g.beginPath(); g.roundRect(352, yb + 16, 216, 9, 2); g.fill();
  kt(g, o, 'تولێك کێشەکەی', 500, 262, 22);
  mt(g, o, '10 N', 384, 262, 22, { weight: 700, font: KT });
}

// ---------------------------------------------------------------- covalent bond: two oxygen atoms share two pairs of electrons
const CO = { M: [247.5, 229], u: [0.758, 0.652], R: 118, r: 46, dFar: 300, dNear: 217.7, P: 15 };
const GAPH = (d) => Math.sqrt(Math.max(CO.R * CO.R - d * d / 4, 0));
function oxPhase(tm) {                                   // d(tm), how much the pairs are shared (0..1)
  const ap = ease(seg(tm, 2, 5)), back = ease(seg(tm, 12.5, 14.6));
  const share = ease(seg(tm, 5, 7.5)) * (1 - ease(seg(tm, 12, 13.4)));
  const d = CO.dFar + (CO.dNear - CO.dFar) * ap * (1 - back);
  return { d, share };
}
const angDiff = (a, b) => { let x = (a - b) % TAU; if (x > Math.PI) x -= TAU; if (x < -Math.PI) x += TAU; return Math.abs(x); };
const W_OUT = TAU * 2 / CO.P, W_IN = TAU * 3 / CO.P;
// which two of the six outer electrons of an atom go to the shared pairs: those nearest to the lenses at the moment the sharing starts
function bonders(sign) {
  const { d } = { d: CO.dNear }, h = GAPH(d), u = CO.u, v = [-u[1], u[0]];
  const A = [CO.M[0] - sign * u[0] * d / 2, CO.M[1] - sign * u[1] * d / 2];
  const tg = [1, -1].map((s) => Math.atan2(CO.M[1] + s * v[1] * h - A[1], CO.M[0] + s * v[0] * h - A[0]));
  const out = [];
  const used = new Set();
  tg.forEach((t) => {
    let best = -1, bd = 9;
    for (let k = 0; k < 6; k++) { if (used.has(k)) continue; const a = W_OUT * 5 + k * TAU / 6 + (sign > 0 ? 0 : .5); const dd = angDiff(a, t); if (dd < bd) { bd = dd; best = k; } }
    used.add(best); out.push(best);
  });
  return out;
}
const BA = bonders(1), BB = bonders(-1);
function drawCovalent(g, o, tm) {
  tm = ((tm % CO.P) + CO.P) % CO.P;
  g.save(); g.translate(30, 36);
  const { d, share } = oxPhase(tm), u = CO.u, v = [-u[1], u[0]], M = CO.M, R = CO.R, r = CO.r;
  const A = [M[0] - u[0] * d / 2, M[1] - u[1] * d / 2], Bp = [M[0] + u[0] * d / 2, M[1] + u[1] * d / 2];
  const h = GAPH(d);
  const lens = [[M[0] + v[0] * h, M[1] + v[1] * h], [M[0] - v[0] * h, M[1] - v[1] * h]];
  const atoms = [[A, 1, BA, 0], [Bp, -1, BB, .5]];
  // orbits
  for (const [c] of atoms) { for (const rad of [R, r]) { g.strokeStyle = '#444'; g.lineWidth = 1.8 * LK; g.beginPath(); g.arc(c[0], c[1], rad, 0, TAU); g.stroke(); } }
  // the shared pairs: a soft green patch in each lens
  if (share > 0) {
    const ang = Math.atan2(v[1], v[0]);
    lens.forEach((P, k) => {
      g.save(); g.translate(P[0], P[1]); g.rotate(Math.atan2(u[1], u[0]));
      g.globalAlpha = .78 * share; g.fillStyle = '#9bd48b'; g.strokeStyle = '#6faa5f'; g.lineWidth = 1.6 * LK;
      g.beginPath(); g.roundRect(-27, -21, 54, 42, 18); g.fill(); g.stroke(); g.restore();
    });
  }
  // outer electrons
  const ph = (k, off) => W_OUT * tm + k * TAU / 6 + off;
  atoms.forEach(([c, sg, bond, off], ai) => {
    for (let k = 0; k < 6; k++) {
      const a = ph(k, off), orb = [c[0] + R * Math.cos(a), c[1] + R * Math.sin(a)];
      const bi = bond.indexOf(k);
      if (bi >= 0 && share > 0) {                          // a bonding electron travels to its lens and moves about there
        const L = lens[bi], jig = 4.5 * Math.sin(5.4 * tm + k * 2 + ai), jig2 = 3.2 * Math.cos(4.6 * tm + k + ai);
        const tx = L[0] - sg * u[0] * 9 + u[0] * jig, ty = L[1] - sg * u[1] * 9 + u[1] * jig + v[1] * jig2;
        electron(g, orb[0] + (tx + v[0] * jig2 - orb[0]) * share, orb[1] + (ty - orb[1]) * share);
      } else electron(g, orb[0], orb[1]);
    }
    // the two inner electrons and the nucleus
    for (let k = 0; k < 2; k++) { const a = W_IN * tm + k * Math.PI + off * 3; electron(g, c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)); }
    ball(g, c[0], c[1], 11, REDB, '#a62412', 1.2);
  });
  // counters
  const n = share < .45 ? '٦' : '٨';
  [[A, -R - 14], [Bp, R + 30]].forEach(([c, dy]) => {
    g.save(); g.fillStyle = 'rgba(255,255,255,.9)'; g.strokeStyle = '#6faa5f'; g.lineWidth = 1.6 * LK;
    g.beginPath(); g.roundRect(c[0] - 70, c[1] + dy - 20, 140, 28, 14); g.fill(); g.stroke(); g.restore();
    kt(g, o, `${n} ئەلیکترۆن`, c[0], c[1] + dy, 17, { color: '#1c1e2c' });
  });
  // labels: «electron» points at the outer electron of the lower atom that is nearest to it
  const ax = Bp[0] + 166, ay = Bp[1] - 110;
  let best = null, bd = 1e9;
  for (let k = 0; k < 6; k++) {
    const a = ph(k, .5), x = Bp[0] + R * Math.cos(a), y = Bp[1] + R * Math.sin(a), dd = Math.hypot(x - ax, y - ay);
    if (dd < bd && !(share > 0 && BB.includes(k))) { bd = dd; best = [x, y]; }
  }
  kt(g, o, 'ئەلیکترۆن', Bp[0] + 200, Bp[1] - 118, 22);
  if (best) line(g, best[0] + 5, best[1] - 6, ax, ay, 1.8, o.ink);
  kt(g, o, 'ناووك', 56, Bp[1] + 46, 22);
  line(g, 96, Bp[1] + 46, Bp[0] - 14, Bp[1], 1.8, o.ink);
  if (share > .5) {
    g.save(); g.globalAlpha = (share - .5) * 2;
    kt(g, o, 'بۆندی هاوبەش', M[0] + 253, M[1] - 144, 22);
    line(g, M[0] + 172, M[1] - 131, lens[0][0] + 6, lens[0][1] - 14, 1.8, o.ink);
    g.restore();
  }
  g.restore();
}

// ---------------------------------------------------------------- formulas with subscripts: parts = [[text, sub], ...]
function sym(g, o, parts, x, y, size, opt = {}) {
  const ss = size * .62, gp = size * .1, W = [];
  let w = 0;
  for (const p of parts) {
    const it = /^[A-Za-z]$/.test(p[0]);
    g.font = `${it ? 'italic ' : ''}600 ${size}px ${MT}`;
    const w1 = g.measureText(p[0]).width;
    let w2 = 0;
    if (p[1]) { g.font = `600 ${ss}px ${MT}`; w2 = g.measureText(p[1]).width; }
    W.push([w1, w2, it]); w += w1 + w2 + gp;
  }
  let cx = opt.align === 'left' ? x : opt.align === 'right' ? x - w : x - w / 2;
  g.direction = 'ltr'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = opt.color || o.ink;
  parts.forEach((p, i) => {
    g.font = `${W[i][2] ? 'italic ' : ''}${opt.weight || 700} ${size}px ${MT}`; g.fillText(p[0], cx, y); cx += W[i][0];
    if (p[1]) { g.font = `${opt.weight || 700} ${ss}px ${MT}`; g.fillText(p[1], cx, y + size * .2); cx += W[i][1]; }
    cx += gp;
  });
}
const ss3 = (v) => { v = clamp(v, 0, 1); return v * v * (3 - 2 * v); };
const AIR = '#eaf6fc', WAT = '#4aa8dc';
function glass(g, x0, y0, x1, y1, lw = 3) {                 // an open container: sides and floor
  g.strokeStyle = '#6a7a86'; g.lineWidth = lw * LK; g.lineJoin = 'round'; g.lineCap = 'round';
  g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0, y1); g.lineTo(x1, y1); g.lineTo(x1, y0); g.stroke();
}
function captBlock(g, o, no, arr, x, y) {                    // «وێنەی 4-3» and the text of the picture under it
  capt(g, o, 'وێنەی', no, x, y, 28);
  ktl(g, o, arr, x, y + 44 + (arr.length - 1) * 16, 22, 32);
}

// ---------------------------------------------------------------- Archimedes: does the boat float or sink? (fig. 4-3 to 6-3)
const BT = { P: 15, S: 220, floor: 410, HH: 40, HW: 176, bx: 280, d1: 24, FB: 90, FG1: 55, FG2: 111 };
function boatY(tm) {
  const { S, floor, HH, d1 } = BT, yT = S - HH, yEq = yT + d1;
  if (tm < 1.1) { const u = tm / 1.1; return yT - 84 + 84 * u * u; }
  if (tm < 7) { const t = tm - 1.1; return yEq + (yT - yEq) * Math.exp(-t / 1.1) * Math.cos(TAU * t / 1.7); }
  return yEq + (floor - HH - 2 - yEq) * Math.pow(ss3((tm - 7) / 3.4), 1.15);
}
function drawBoat(g, o, tm) {
  tm = ((tm % BT.P) + BT.P) % BT.P;
  const { S, floor, HH, HW, bx } = BT, y = boatY(tm);
  g.save();
  g.globalAlpha = clamp(tm / .4, 0, 1) * clamp((BT.P - tm) / 1, 0, 1);
  // the tank and its water
  g.fillStyle = AIR; g.fillRect(24, 124, 512, floor - 124);
  g.fillStyle = '#e3c88f'; g.fillRect(24, floor, 512, 18);
  // the boat: hull, deck, boxes
  const hull = () => { g.beginPath(); g.moveTo(bx - HW / 2, y); g.lineTo(bx + HW / 2, y); g.lineTo(bx + HW / 2 - 22, y + HH); g.lineTo(bx - HW / 2 + 22, y + HH); g.closePath(); };
  const gr = g.createLinearGradient(0, y, 0, y + HH); gr.addColorStop(0, '#3f7bc8'); gr.addColorStop(1, '#1f4a8c');
  g.fillStyle = gr; hull(); g.fill(); g.strokeStyle = '#13305c'; g.lineWidth = 2.4 * LK; g.lineJoin = 'round'; g.stroke();
  line(g, bx - HW / 2 + 5, y + 9, bx + HW / 2 - 5, y + 9, 2, '#f1c40f');
  const box = (cx, by, col) => { g.fillStyle = col; g.strokeStyle = '#4b5c66'; g.lineWidth = 1.8 * LK; g.beginPath(); g.roundRect(cx - 17, by - 30, 34, 30, 2); g.fill(); g.stroke(); line(g, cx, by - 30, cx, by, 1.6, '#a62412'); };
  box(bx, y, '#cfdde3');
  for (const dx of [-40, 40]) {
    const u = clamp((tm - 5.7) / 1.0, 0, 1), by = y - 190 * (1 - u * u);
    if (tm > 5.7) box(bx + dx, by, '#e0a23d');
  }
  // the water in front of the part of the boat that is under it
  g.fillStyle = WAT; g.globalAlpha *= .42; g.fillRect(24, S, 512, floor - S); g.globalAlpha /= .42;
  line(g, 24, S, 536, S, 2.4, '#1d6fa5');
  if (tm > 1.0 && tm < 4.6) {                              // ripples where the boat enters
    for (const k of [0, 1]) {
      const r = (tm - 1.0 - k * .5), a = clamp(1 - r / 2.8, 0, 1);
      if (r > 0) { g.strokeStyle = `rgba(255,255,255,${.8 * a})`; g.lineWidth = 2 * LK; g.beginPath(); g.ellipse(bx, S, 70 + r * 46, 7 + r * 3, 0, 0, TAU); g.stroke(); }
    }
  }
  glass(g, 24, 124, 536, floor, 3.4);
  // the forces
  const draft = clamp(y + HH - S, 0, HH), fb = BT.FB * draft / HH;
  const fg = BT.FG1 + (BT.FG2 - BT.FG1) * ease(seg(tm, 6.6, 7.0));
  const py = y + HH * .55;
  if (fb > 2) arrow(g, bx, py, bx, py - fb, 3.4, 15, '#1b78c9');
  arrow(g, bx, py, bx, py + fg, 3.4, 15, '#d8382a');
  if (fb > 2) sym(g, o, [['F', 'B']], bx + 40, py - fb + 8, 28, { color: '#1b78c9' });
  sym(g, o, [['F', 'g']], bx + 40, py + fg + 2, 28, { color: '#d8382a' });
  // what the picture says
  const ph2 = tm >= 6.2;
  g.globalAlpha = 1;
  kt(g, o, ph2 ? 'بارێکی قورس: بەلەمەکە نقوم دەبێت' : 'بارێکی سووک: بەلەمەکە دەکەوێتە سەر ئاو', 280, 40, 26, { color: ph2 ? '#c0301f' : '#177a3a' });
  if (!ph2 && tm > 3) sym(g, o, [['F', 'B'], ['=', ''], ['F', 'g']], 280, 90, 32);
  if (ph2 && tm > 7.8) sym(g, o, [['F', 'B'], ['<', ''], ['F', 'g']], 280, 90, 32);
  g.restore();
  captBlock(g, o, '4-3', ['بەلەم و بارەکەی نقوم دەبێت ئەگەر چڕییان', 'لە چڕی ئاو زیاتر بێت.'], 280, 548);
}

// ---------------------------------------------------------------- a fluid goes from a wide pipe into a narrow one (fig. 16-3): it speeds up
const FL = { x0: 40, x1: 580, cy: 178, hW: 74, hN: 24, c: 3300, dT: 2300 };
const flH = (x) => FL.hW + (FL.hN - FL.hW) * ss3((x - 190) / 190);
const FLT = (() => { const t = [0]; for (let x = FL.x0 + 1; x <= FL.x1; x++) t.push(t[t.length - 1] + (flH(x) + flH(x - 1)) / 2); return t; })();
const flX = (tau) => { const T = FLT[FLT.length - 1]; if (tau <= 0) return FL.x0 + tau / FL.hW; if (tau >= T) return FL.x1 + (tau - T) / FL.hN;
  let a = 0, b = FLT.length - 1; while (b - a > 1) { const m = (a + b) >> 1; (FLT[m] <= tau ? (a = m) : (b = m)); } return FL.x0 + a + (tau - FLT[a]) / (FLT[b] - FLT[a]); };
function drawFlow(g, o, tm) {
  const { x0, x1, cy } = FL;
  const edge = (x, s) => cy + s * flH(x);
  // the dye: slices of equal volume, long in the narrow part (they run faster there)
  const per = 2 * FL.dT, base = FL.c * tm;
  for (let k = -3; k < 14; k++) {
    const t1 = k * FL.dT + (base % per) - per, t2 = t1 + FL.dT;
    const xa = Math.max(x0, flX(t1)), xb = Math.min(x1, flX(t2));
    if (xb <= xa) continue;
    g.beginPath(); g.moveTo(xa, edge(xa, -1));
    for (let x = xa; x <= xb; x += 4) g.lineTo(x, edge(x, -1));
    g.lineTo(xb, edge(xb, -1));
    for (let x = xb; x >= xa; x -= 4) g.lineTo(x, edge(x, 1));
    g.lineTo(xa, edge(xa, 1)); g.closePath();
    g.fillStyle = (((k % 2) + 2) % 2) ? '#9fd3ee' : '#d4ecf8'; g.fill();
  }
  // the pipe walls
  g.strokeStyle = '#2a3a46'; g.lineWidth = 4 * LK; g.lineCap = g.lineJoin = 'round';
  for (const s of [-1, 1]) { g.beginPath(); for (let x = x0; x <= x1; x += 4) (x === x0 ? g.moveTo(x, edge(x, s)) : g.lineTo(x, edge(x, s))); g.stroke(); }
  g.beginPath(); g.ellipse(x0, cy, 14, FL.hW, 0, 0, TAU); g.stroke();
  // three tracer dots
  for (const [f, off] of [[-.6, .15], [0, .5], [.6, .85]]) {
    const tau = (off * per + base) % per, x = flX(tau * (FLT[FLT.length - 1] / per));
    dot(g, x, cy + f * flH(x), 6, '#c93a2a');
  }
  // speeds and sections
  arrow(g, 56, cy - 8, 108, cy - 8, 4, 16, '#d11');
  arrow(g, 430, cy - 6, 566, cy - 6, 4.4, 18, '#d11');
  sym(g, o, [['v', '2']], 84, cy - 22, 30); sym(g, o, [['v', '1']], 500, cy - 24, 30);
  for (const [x, a] of [[150, 'A2'], [470, 'A1']]) {
    g.save(); g.setLineDash([6, 5]); g.strokeStyle = '#555'; g.lineWidth = 1.8 * LK; g.beginPath(); g.ellipse(x, cy, 9, flH(x), 0, 0, TAU); g.stroke(); g.restore();
    sym(g, o, [[a[0], a[1]]], x, cy + flH(x) + 34, 30);
  }
  kt(g, o, 'لە بەشی تەنگدا شلگاز خێراتر دەڕوات', 310, 36, 25, { color: '#1f6fb0' });
  sym(g, o, [['A', '1'], ['v', '1'], ['=', ''], ['A', '2'], ['v', '2']], 310, 330, 30);
  captBlock(g, o, '16-3', ['کاتی چوونی شلگازێک بۆ ناو بۆرییەکی ئاسۆیی کە', 'تەسک بوونەوەیەکی تێدابێت و لە بەرزییەکی نەگۆڕدابێت،', 'شلگازەکە تووشی گۆڕان لە خێرایی و پەستاندا دەبێت.'], 310, 380);
}

// ---------------------------------------------------------------- the hydraulic jack with a truck on it (pump down and up, the truck rises in small steps)
const JK = { P: 15, ground: 262, ws: 52, wb: 156, stroke: 38 };
function jackState(tm) {
  const n = 5, T = 2, t = tm % JK.P;
  let down = 0, f1 = 0;                                       // how far the pump piston is pushed in (0..stroke) and whether F1 acts
  let raised = 0;
  if (t < n * T) {
    const k = Math.floor(t / T), u = (t - k * T) / T;
    const dn = u < .5 ? ease(u / .5) : 1 - ease((u - .5) / .5);
    down = dn * JK.stroke; f1 = u < .5 ? 1 : 0;
    raised = (k + (u < .5 ? ease(u / .5) : 1)) * JK.stroke / (JK.wb / JK.ws) ** 2;
  } else if (t < n * T + 1.2) raised = n * JK.stroke / (JK.wb / JK.ws) ** 2;
  else if (t < JK.P) raised = n * JK.stroke / (JK.wb / JK.ws) ** 2 * (1 - ease((t - n * T - 1.2) / (JK.P - n * T - 1.2)));
  return { down, f1, raised };
}
function drawJack(g, o, tm) {
  const { ground } = JK, st = jackState(tm), ys = 300 + st.down, yb = 340 - st.raised;
  const bx0 = 110, bx1 = bx0 + JK.wb, sx0 = 460, sx1 = sx0 + JK.ws;
  // the pit: walls and fluid
  g.fillStyle = '#b9e6c8'; g.fillRect(bx0, yb, JK.wb, 400 - yb);
  g.fillRect(bx1, 372, sx0 - bx1, 28); g.fillRect(sx0, ys, JK.ws, 400 - ys);
  g.strokeStyle = '#3f5f4a'; g.lineWidth = 5 * LK; g.lineCap = g.lineJoin = 'round';
  g.beginPath(); g.moveTo(bx0 - 6, ground); g.lineTo(bx0 - 6, 408); g.lineTo(sx1 + 6, 408); g.lineTo(sx1 + 6, ground); g.stroke();
  g.beginPath(); g.moveTo(bx1 + 6, ground); g.lineTo(bx1 + 6, 364); g.lineTo(sx0 - 6, 364); g.lineTo(sx0 - 6, ground); g.stroke();
  g.fillStyle = '#e8e2d2'; g.fillRect(0, ground, bx0 - 6, 150); g.fillRect(bx1 + 6, ground, sx0 - bx1 - 12, 100); g.fillRect(sx1 + 6, ground, 80, 150);
  g.strokeStyle = o.ink; g.lineWidth = 4 * LK; g.beginPath(); g.moveTo(0, ground); g.lineTo(bx0 - 6, ground); g.moveTo(bx1 + 6, ground); g.lineTo(sx0 - 6, ground); g.moveTo(sx1 + 6, ground); g.lineTo(640, ground); g.stroke();
  // pistons
  const pg = g.createLinearGradient(bx0, 0, bx1, 0); pg.addColorStop(0, '#9aa0a6'); pg.addColorStop(.5, '#6d7379'); pg.addColorStop(1, '#4c5156');
  g.fillStyle = pg; g.fillRect(bx0 + 2, yb - 96, JK.wb - 4, 96);
  g.fillStyle = '#d8382a'; g.fillRect(bx0 + 2, yb - 7, JK.wb - 4, 7);
  g.fillStyle = '#d8382a'; g.fillRect(40, yb - 108, 320, 12);                 // the platform
  g.fillStyle = pg; g.fillRect(sx0 + 2, ys - 44, JK.ws - 4, 44);
  g.fillStyle = '#d8382a'; g.fillRect(sx0 + 2, ys - 6, JK.ws - 4, 6);
  line(g, sx0 + JK.ws / 2, ys - 44, sx0 + JK.ws / 2, ys - 86, 7, '#555');
  g.fillStyle = '#6d7379'; g.strokeStyle = '#333'; g.lineWidth = 2 * LK; g.beginPath(); g.roundRect(sx0 - 14, ys - 104, JK.ws + 28, 18, 3); g.fill(); g.stroke();
  // the truck on the platform
  const ty = yb - 108;
  g.save(); g.translate(0, ty);
  g.fillStyle = '#1f55a8'; g.strokeStyle = '#102d5c'; g.lineWidth = 2.6 * LK; g.lineJoin = 'round';
  g.beginPath(); g.moveTo(62, -20); g.lineTo(62, -50); g.lineTo(116, -58); g.lineTo(144, -92); g.lineTo(204, -92); g.lineTo(218, -58); g.lineTo(226, -58); g.lineTo(226, -72); g.lineTo(350, -72); g.lineTo(350, -20); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = '#dcedf9'; g.beginPath(); g.moveTo(150, -86); g.lineTo(198, -86); g.lineTo(209, -62); g.lineTo(130, -62); g.closePath(); g.fill(); g.stroke();
  line(g, 168, -62, 168, -26, 2, '#102d5c');
  g.fillStyle = '#f2d34d'; g.fillRect(62, -46, 8, 10);
  for (const wx of [112, 290]) { g.fillStyle = '#222'; g.beginPath(); g.arc(wx, -24, 24, 0, TAU); g.fill(); g.fillStyle = '#c9ced3'; g.beginPath(); g.arc(wx, -24, 12, 0, TAU); g.fill(); g.fillStyle = '#555'; g.beginPath(); g.arc(wx, -24, 4, 0, TAU); g.fill(); }
  g.restore();
  // forces and labels
  const big = 78, small = big / ((JK.wb / JK.ws) ** 1);        // the forces are in the ratio of the areas
  arrow(g, bx0 + JK.wb / 2, yb + 74, bx0 + JK.wb / 2, yb + 6, 3.6, 16, '#1b78c9');
  sym(g, o, [['F', '2']], bx0 + JK.wb / 2 + 26, yb + 50, 28, { color: '#1b78c9' });
  const fa = st.f1 ? 1 : .0;
  if (fa || tm < .01) { arrow(g, sx0 + JK.ws / 2, ys - 160, sx0 + JK.ws / 2, ys - 108, 3.6, 16, '#1b78c9'); }
  sym(g, o, [['F', '1']], sx0 + JK.ws / 2 + 30, ys - 140, 28, { color: '#1b78c9' });
  sym(g, o, [['A', '2']], 56, 352, 30); line(g, 84, 340, bx0 + 4, yb + 6, 1.8, o.ink);
  sym(g, o, [['A', '1']], 392, 336, 30); line(g, 420, 336, sx0 + 4, ys + 6, 1.8, o.ink);
  kt(g, o, 'پەستان لە هەموو شلەکەدا یەکسان دەگوازرێتەوە', 320, 26, 22, { color: '#1f6fb0' });
  sym(g, o, [['F', '1'], ['/', ''], ['A', '1'], ['=', ''], ['F', '2'], ['/', ''], ['A', '2']], 320, 66, 28);
}

// ---------------------------------------------------------------- an object is lowered into a liquid: the spring scale reads less, the balance reads more
function drawImmerse(g, o, tm) {
  const P = 14;
  tm = ((tm % P) + P) % P;
  const dip = 130 * ease(seg(tm, 1, 4.4)) * (1 - ease(seg(tm, 9, 12.2)));      // how far the scale is let down
  const bx0 = 120, bx1 = 300, bTop = 336, bBot = 504, lvl0 = 404, sx = 210;
  const s0 = 52 + dip, objY = s0 + 230, oh = 70;
  const sub = clamp((objY + oh - lvl0) / oh, 0, 1);              // the part of the object that is under the liquid
  const lvl = lvl0 - 16 * sub;
  const fb = 2.0 * sub, rd = 5 - fb, bal = 20 + fb;
  // ceiling and the arm that carries the scale
  line(g, 20, 22, 400, 22, 4, o.ink);
  line(g, sx, 22, sx, s0 - 2, 4, '#777');
  // the spring scale
  g.strokeStyle = '#666'; g.lineWidth = 3 * LK; g.beginPath(); g.arc(sx, s0 + 6, 8, 0, TAU); g.stroke();
  const gr = g.createLinearGradient(sx - 28, 0, sx + 28, 0); gr.addColorStop(0, '#d5dae0'); gr.addColorStop(.5, '#f7f8fa'); gr.addColorStop(1, '#b6bdc5');
  g.fillStyle = gr; g.strokeStyle = '#555'; g.lineWidth = 2.4 * LK; g.beginPath(); g.roundRect(sx - 28, s0 + 14, 56, 150, 9); g.fill(); g.stroke();
  for (let i = 0; i <= 10; i++) line(g, sx - 14, s0 + 30 + i * 11, sx - (i % 5 ? 6 : 0), s0 + 30 + i * 11, 1.6, '#333');
  g.fillStyle = '#d8382a'; g.fillRect(sx - 18, s0 + 30 + rd * 22 - 3, 36, 6);
  g.fillStyle = 'rgba(255,255,255,.92)'; g.strokeStyle = '#9aa7b3'; g.lineWidth = 1.6 * LK; g.beginPath(); g.roundRect(sx + 40, s0 + 62, 84, 34, 17); g.fill(); g.stroke();
  mt(g, o, `${rd.toFixed(1)} N`, sx + 82, s0 + 86, 22, { weight: 700, font: KT, color: '#1c1e2c' });
  // hook, strings and the object
  line(g, sx, s0 + 164, sx, s0 + 184, 3, '#666');
  g.strokeStyle = '#666'; g.lineWidth = 3 * LK; g.beginPath(); g.arc(sx, s0 + 191, 7, 0, TAU); g.stroke();
  line(g, sx, s0 + 198, sx - 46, objY, 1.8, '#333'); line(g, sx, s0 + 198, sx + 46, objY, 1.8, '#333');
  const og = g.createLinearGradient(0, objY, 0, objY + oh); og.addColorStop(0, '#74837d'); og.addColorStop(1, '#2d3a36');
  g.fillStyle = og; g.strokeStyle = '#1d2724'; g.lineWidth = 2.4 * LK; g.beginPath(); g.roundRect(sx - 60, objY, 120, oh, 3); g.fill(); g.stroke();
  // the liquid goes in front of the part of the object that is under it
  g.fillStyle = 'rgba(226,168,76,.55)'; g.fillRect(bx0 + 2, lvl, bx1 - bx0 - 4, bBot - lvl);
  line(g, bx0 + 2, lvl, bx1 - 2, lvl, 2, 'rgba(160,110,40,.9)');
  glass(g, bx0, bTop, bx1, bBot, 3.4);
  line(g, bx0 - 8, bTop, bx0 + 4, bTop, 3.4, '#6a7a86'); line(g, bx1 - 4, bTop, bx1 + 8, bTop, 3.4, '#6a7a86');
  if (sub > .05) {
    const cy = objY + oh / 2;
    arrow(g, sx + 74, cy + 10, sx + 74, cy - 24 - 36 * sub, 3.2, 14, '#1b78c9');
    sym(g, o, [['F', 'B']], sx + 112, cy - 12 - 30 * sub, 26, { color: '#1b78c9' });
  }
  // the balance
  g.fillStyle = '#8fb8cc'; g.fillRect(70, bBot, 280, 12);
  g.fillStyle = '#e9d9a7'; g.fillRect(150, bBot + 12, 120, 24);
  line(g, 176, bBot + 36, 176, bBot + 50, 7, '#222'); line(g, 244, bBot + 36, 244, bBot + 50, 7, '#222');
  const bg = g.createLinearGradient(0, bBot + 50, 0, bBot + 214); bg.addColorStop(0, '#b6c8d6'); bg.addColorStop(1, '#8aa0b2');
  g.fillStyle = bg; g.strokeStyle = '#6a2a46'; g.lineWidth = 4 * LK; g.beginPath(); g.roundRect(100, bBot + 50, 220, 168, 8); g.fill(); g.stroke();
  const cx = 210, cy2 = bBot + 134;
  g.fillStyle = '#fff'; g.strokeStyle = '#555'; g.lineWidth = 3 * LK; g.beginPath(); g.arc(cx, cy2, 62, 0, TAU); g.fill(); g.stroke();
  for (let i = 0; i < 24; i++) { const a = i * TAU / 24; line(g, cx + 54 * Math.cos(a), cy2 + 54 * Math.sin(a), cx + 61 * Math.cos(a), cy2 + 61 * Math.sin(a), 1.6, '#555'); }
  const th = (-215 + bal * 8) * Math.PI / 180;
  line(g, cx, cy2, cx + 52 * Math.cos(th), cy2 + 52 * Math.sin(th), 4, '#a01642');
  dot(g, cx, cy2, 6, '#a01642');
  g.fillStyle = 'rgba(255,255,255,.95)'; g.strokeStyle = '#9aa7b3'; g.lineWidth = 1.6 * LK; g.beginPath(); g.roundRect(cx - 46, bBot + 222, 92, 34, 17); g.fill(); g.stroke();
  mt(g, o, `${bal.toFixed(1)} N`, cx, bBot + 247, 22, { weight: 700, font: KT, color: '#1c1e2c' });
}

// ---------------------------------------------------------------- a spring is stretched by a balloon / by a block that floats under water (the extension is Δx)
function stretchRig(g, o, tm, kind) {
  const water = kind === 'buoy';
  g.save(); if (water) g.translate(0, -70);
  const L0 = water ? 80 : 90, DX = water ? 118 : 128, base = water ? 480 : 500;
  const damp = Math.exp(-tm / 1.5) * Math.cos(TAU * tm / 1.35);
  const ext = DX * (1 - damp);                                 // the extension of the spring in (b)
  const ax = water ? 140 : 150, bx = water ? 410 : 400, ta = base - L0, tb = base - L0 - ext;
  if (water) {
    for (const [x0, x1] of [[40, 240], [310, 510]]) {
      g.fillStyle = '#e8f4fb'; g.fillRect(x0, 150, x1 - x0, 346);
      g.fillStyle = 'rgba(74,168,220,.45)'; g.fillRect(x0, 215, x1 - x0, 281);
      line(g, x0, 215, x1, 215, 2, '#1d6fa5');
      glass(g, x0, 150, x1, 496, 3.4);
    }
  } else {
    for (const x of [ax, bx]) { g.fillStyle = '#c9a15a'; g.beginPath(); g.moveTo(x - 80, base); g.lineTo(x + 80, base); g.lineTo(x + 92, base + 16); g.lineTo(x - 92, base + 16); g.closePath(); g.fill(); g.strokeStyle = '#7a5a22'; g.lineWidth = 2 * LK; g.stroke(); }
  }
  // spring (a) at its natural length, spring (b) stretched
  line(g, ax, base, ax, base - 8, 3, '#555'); coil(g, ax, base - 8, ta, 17, 9, 2.6);
  line(g, bx, base, bx, base - 8, 3, '#555'); coil(g, bx, base - 8, tb, 17, 9, 2.6);
  if (water) { for (const x of [ax, bx]) { g.fillStyle = '#9aa7b3'; g.beginPath(); g.arc(x, base - 4, 16, Math.PI, 0); g.fill(); } }
  if (water) {                                                   // the block of wood
    g.fillStyle = '#c28b45'; g.strokeStyle = '#7a4c1c'; g.lineWidth = 2.4 * LK; g.beginPath(); g.roundRect(bx - 66, tb - 26, 132, 26, 2); g.fill(); g.stroke();
    for (const k of [-34, 4, 40]) line(g, bx + k, tb - 20, bx + k + 20, tb - 20, 1.2, '#8b5a22');
    sym(g, o, [['m', '']], bx, tb - 46, 28);
  } else {                                                       // the balloon
    const R = 74, cy = tb - R - 14;
    const bg = g.createRadialGradient(bx - R * .3, cy - R * .35, R * .1, bx, cy, R * 1.05); bg.addColorStop(0, '#ff9a86'); bg.addColorStop(.5, '#e5332a'); bg.addColorStop(1, '#a01a14');
    g.fillStyle = bg; g.beginPath(); g.ellipse(bx, cy, R * .96, R, 0, 0, TAU); g.fill();
    g.fillStyle = '#d8382a'; g.beginPath(); g.moveTo(bx - 6, cy + R - 2); g.lineTo(bx + 6, cy + R - 2); g.lineTo(bx, cy + R + 12); g.closePath(); g.fill();
    line(g, bx, cy + R + 8, bx, tb, 2, '#333');
  }
  // the extension
  const lx = water ? 280 : 270, ya = ta, yb = tb;
  g.save(); g.setLineDash([7, 5]);
  line(g, ax, ya, lx + 14, ya, 1.8, o.ink); line(g, bx, yb, lx + 14, yb, 1.8, o.ink);
  g.restore();
  if (ext > 6) {
    arrow(g, lx, (ya + yb) / 2, lx, yb, 2, 10, o.ink); arrow(g, lx, (ya + yb) / 2, lx, ya, 2, 10, o.ink);
    if (ext > 26) sym(g, o, [['Δ'], ['x', '']].map((p) => [p[0], p[1]]), lx - 26, (ya + yb) / 2 + 9, 28);
  }
  sym(g, o, [['k', '']], ax + 40, (base + ta) / 2 + 6, 28);
  sym(g, o, [['k', '']], bx + 40, (base + tb) / 2 + 6, 28);
  kt(g, o, '(أ)', ax, base + (water ? 52 : 56), 24); kt(g, o, '(ب)', bx, base + (water ? 52 : 56), 24);
  g.restore();
}
const drawBalloon = (g, o, tm) => stretchRig(g, o, tm, 'balloon');
const drawBuoy = (g, o, tm) => stretchRig(g, o, tm, 'buoy');

// ---------------------------------------------------------------- registry
export const ANIMS = {
  series:   { W: 560, H: 470, draw: drawSeries, rest: 0, bw: 420 },
  parallel: { W: 560, H: 410, draw: drawParallel, rest: 0, bw: 400 },
  two:      { W: 640, H: 320, draw: drawTwo, rest: 0, bw: 520 },
  covalent: { W: 660, H: 540, draw: drawCovalent, rest: 9.0, bw: 480 },
  boat:     { W: 560, H: 640, draw: drawBoat, rest: 4.8, bw: 420 },
  flow:     { W: 620, H: 520, draw: drawFlow, rest: 0, bw: 480 },
  jack:     { W: 640, H: 430, draw: drawJack, rest: 0, bw: 520 },
  immerse:  { W: 420, H: 790, draw: drawImmerse, rest: 0, bw: 300 },
  balloon:  { W: 560, H: 590, draw: drawBalloon, rest: 9, bw: 380 },
  buoy:     { W: 560, H: 530, draw: drawBuoy, rest: 9, bw: 420 },
};
export const animRest = (k) => ANIMS[k]?.rest || 0;

// paints figure `kind` into the box (X, Y, w, h) of g; o: { ink, paper }
export function drawAnim(kind, g, X, Y, w, h, tm, o = {}) {
  const A = ANIMS[kind];
  if (!A) return;
  const s = Math.min(w / A.W, h / A.H);
  g.save();
  g.translate(X + (w - A.W * s) / 2, Y + (h - A.H * s) / 2);
  g.scale(s, s);
  A.draw(g, { ink: o.ink || '#1c1e2c', paper: o.paper, live: o.live }, tm);
  g.restore();
}

// the block in the booklet: a canvas that moves while it is "on". ctx.still: a picture of the resting frame (the board inks that one)
const sceneKey = (b) => { const key = 'sc:' + b.id; if (!ANIMS[key]) ANIMS[key] = sceneAnim(b.sc, b.w); return key; };
export function mountAnim(el, b, ctx) {
  if (b.sc) b = { ...b, k: sceneKey(b) };                  // a figure made from data (ray diagrams): its drawing is registered under the id of the block
  const A = ANIMS[b.k];
  if (!A) return;
  const S = (ctx.still && ctx.scale) || 2;                 // canvas pixels per unit: sharp on a phone screen (more for print)
  const cv = document.createElement('canvas');
  cv.width = A.W * S; cv.height = A.H * S;
  const g = cv.getContext('2d');
  const paint = (tm, ink) => { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(S, 0, 0, S, 0, 0); drawAnim(b.k, g, 0, 0, A.W, A.H, tm, { ink, live: !ctx.still && ran, paper: ctx.still ? '#fff' : (getComputedStyle(cv).getPropertyValue('--paper2').trim() || undefined) }); };
  if (ctx.still) {                                         // the board: a still picture, its pixels are inked by the pen
    paint(A.rest || 0, '#1c1e2c');
    const im = document.createElement('img');
    im.src = cv.toDataURL('image/png');
    im.alt = b.alt || '';
    im.dataset.anim = b.k;
    el.appendChild(im);
    if (b.cap) { const fc = document.createElement('figcaption'); fc.innerHTML = b.cap; el.appendChild(fc); }
    return;
  }
  cv.className = 'anim-cv';
  cv.setAttribute('role', 'img');
  cv.setAttribute('aria-label', b.alt || 'ئەنیمەیشن');
  el.appendChild(cv);
  let bar = null, bPlay = null;
  if (!b.fx) {                                             // a figure that never moves (b.fx) has no controls
    bar = document.createElement('div');
    bar.className = 'anim-bar';
    bar.innerHTML = '<button type="button" class="ab ab-play"><i class="ab-ic"></i><span class="ab-tx"></span></button><button type="button" class="ab ab-rep" aria-label="دووبارە"><i class="ab-ic ab-ic2"></i><span>دووبارە</span></button>';
    bPlay = bar.querySelector('.ab-play');
    el.appendChild(bar);
  }
  if (b.cap) { const fc = document.createElement('figcaption'); fc.innerHTML = b.cap; el.appendChild(fc); }
  const ink = () => getComputedStyle(cv).getPropertyValue('--ink').trim() || getComputedStyle(cv).color || '#1c1e2c';
  // a figure with an end (rest > 0: the picture is finished at `rest`) plays ONCE and keeps its last picture; it starts again only when «دووبارە» is pressed
  const endT = A.end != null ? A.end : (A.rest > 0 ? A.rest : 0);
  let tm = A.rest || 0, on = false, raf = 0, last = 0, ran = false, done = false;
  const sync = () => {
    el.classList.toggle('on', on);
    if (bPlay) { bPlay.classList.toggle('is-on', on); bPlay.querySelector('.ab-tx').textContent = on ? 'وەستان' : done ? 'جووڵاندن' : ran ? 'بەردەوامبە' : 'جووڵاندن'; }
  };
  const frame = (now) => {
    raf = 0;
    if (!on || !cv.isConnected) { on = false; sync(); return; }
    tm += Math.min(.1, (now - last) / 1000); last = now;
    if (endT && tm >= endT) { tm = endT; done = true; on = false; paint(tm, ink()); sync(); return; }   // finished: stays as it is
    paint(tm, ink());
    raf = requestAnimationFrame(frame);
  };
  const run = () => { on = true; el.classList.add('ran'); last = performance.now(); sync(); if (!raf) raf = requestAnimationFrame(frame); };
  const toggle = () => {
    if (on) { on = false; sync(); return; }
    if (!ran || done) { ran = true; done = false; tm = 0; }   // after the end a new press plays it again from the start
    run();
  };
  const replay = () => { ran = true; done = false; tm = 0; paint(0, ink()); run(); };       // from the very beginning, whether it runs, rests or is paused
  if (!b.fx) cv.addEventListener('click', toggle);
  if (bPlay) { bPlay.addEventListener('click', toggle); bar.querySelector('.ab-rep').addEventListener('click', replay); }
  el._anim = { toggle, replay, isOn: () => on, time: () => tm };      // for tests
  sync();
  paint(tm, ink());
  animFontsReady().then(() => { if (!on) paint(tm, ink()); });
}
