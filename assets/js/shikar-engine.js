// Handwriting engine: turns a rasterised page (ink on transparent) plus the boxes of its words / formula
// parts into a timed pen animation. Runs inside a Web Worker (also loadable from Node for tests).
//
// input  : { W, H, pix (RGBA), leaves[], rate }
//   leaf = { k:'tok'|'bar'|'draw'|'pic'|'mark', r:[x0,y0,x1,y1], rtl, step, c:[r,g,b], bands }
//          tok  = a word or one piece of a formula   bar  = a fraction bar   draw = lines / diagrams
//          pic  = a picture (outlined first, then filled)   mark = a highlighter band behind text
// output : { val:Uint16Array(W*H), toks, steps, marks, dur }
'use strict';
(function (root) {
const TH = 40;          // alpha that counts as ink
const SK = 90;          // alpha used to find the skeleton (the pen line)

// ---------------------------------------------------------------- thinning (Zhang-Suen)
function thin(m, w, h) {
  const rm = [];
  let changed = true;
  while (changed) {
    changed = false;
    for (let pass = 0; pass < 2; pass++) {
      rm.length = 0;
      for (let y = 1; y < h - 1; y++) {
        for (let x = 1; x < w - 1; x++) {
          const i = y * w + x;
          if (!m[i]) continue;
          const p2 = m[i - w], p3 = m[i - w + 1], p4 = m[i + 1], p5 = m[i + w + 1];
          const p6 = m[i + w], p7 = m[i + w - 1], p8 = m[i - 1], p9 = m[i - w - 1];
          const B = p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9;
          if (B < 2 || B > 6) continue;
          const A = (!p2 && p3) + (!p3 && p4) + (!p4 && p5) + (!p5 && p6) + (!p6 && p7) + (!p7 && p8) + (!p8 && p9) + (!p9 && p2);
          if (A !== 1) continue;
          if (pass === 0) { if (p2 * p4 * p6 || p4 * p6 * p8) continue; }
          else if (p2 * p4 * p8 || p2 * p6 * p8) continue;
          rm.push(i);
        }
      }
      for (let k = 0; k < rm.length; k++) m[rm[k]] = 0;
      if (rm.length) changed = true;
    }
  }
}

// pen order of a skeleton: start at an end point (reading side first), keep going straight when it forks
function order(sk, w, h, rtl) {
  const pts = [];
  for (let i = 0; i < sk.length; i++) if (sk[i]) pts.push(i);
  if (!pts.length) return [];
  const X = (i) => i % w, Y = (i) => (i / w) | 0;
  const cmp = rtl ? (a, b) => (X(b) - X(a)) || (Y(a) - Y(b)) : (a, b) => (X(a) - X(b)) || (Y(a) - Y(b));
  const OFF = [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]];
  const nbs = (i) => {
    const x = X(i), y = Y(i), r = [];
    for (const [dx, dy] of OFF) {
      const nx = x + dx, ny = y + dy;
      if (nx >= 0 && ny >= 0 && nx < w && ny < h && sk[ny * w + nx]) r.push(ny * w + nx);
    }
    return r;
  };
  const ends = pts.filter((i) => nbs(i).length === 1).sort(cmp);
  const all = pts.slice().sort(cmp);
  const seen = new Uint8Array(sk.length), out = [];
  for (const st of ends.concat(all)) {
    if (seen[st]) continue;
    const stack = [[st, 0, 0]];
    while (stack.length) {
      const [p, dx, dy] = stack.pop();
      if (seen[p]) continue;
      seen[p] = 1;
      out.push(p);
      const px = X(p), py = Y(p);
      const n = nbs(p).filter((q) => !seen[q]);
      n.sort((a, b) => ((X(a) - px) * dx + (Y(a) - py) * dy) - ((X(b) - px) * dx + (Y(b) - py) * dy));
      for (const q of n) stack.push([q, X(q) - px, Y(q) - py]);
    }
  }
  return out;
}

const area = (r) => (r[2] - r[0]) * (r[3] - r[1]);
const hasArabic = (s) => /[\u0600-\u06ff]/.test(s);

// ---------------------------------------------------------------- main
function run(inp, progress = () => {}) {
  const { W, H, pix, leaves } = inp;
  const RATE = inp.rate || 650;               // pen units per second
  const N = W * H;
  const alpha = new Uint8Array(N);
  for (let i = 0; i < N; i++) alpha[i] = pix[i * 4 + 3];

  // pictures: white paper inside a photo is not ink
  const isPic = new Uint8Array(N);
  let hasPic = false;
  for (const lf of leaves) {
    if (lf.k !== 'pic') continue;
    hasPic = true;
    const [x0, y0, x1, y1] = lf.r.map((v, i) => Math.max(0, Math.min(i % 2 ? H : W, v)));
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
      const p = y * W + x;
      isPic[p] = 1;
      if (Math.min(pix[p * 4], pix[p * 4 + 1], pix[p * 4 + 2]) >= 238) { alpha[p] = 0; pix[p * 4 + 3] = 0; }
    }
  }

  // underlines / rules: the ink inside such a band is a stroke of its own, so it never glues the letters above it together
  const grp = new Uint16Array(N);
  leaves.forEach((lf, i) => {
    if (!lf.rule) return;
    const [x0, y0, x1, y1] = lf.r.map((v, k) => Math.max(0, Math.min(k % 2 ? H : W, v)));
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) grp[y * W + x] = i + 1;
  });

  // ---- connected pieces of ink
  progress(0.05);
  const lab = new Int32Array(N);
  const cgrp = [0];
  const cx0 = [0], cy0 = [0], cx1 = [0], cy1 = [0], ccount = [0];
  const stack = new Int32Array(N > 4e6 ? 4e6 : N + 8);
  let nc = 0;
  for (let s = 0; s < N; s++) {
    if (alpha[s] <= TH || lab[s] || isPic[s]) continue;
    nc++;
    const gs = grp[s];
    cgrp.push(gs);
    let sp = 0, x0 = W, y0 = H, x1 = 0, y1 = 0, cnt = 0;
    stack[sp++] = s; lab[s] = nc;
    while (sp) {
      const p = stack[--sp], x = p % W, y = (p / W) | 0;
      cnt++;
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      for (let dy = -1; dy <= 1; dy++) {
        const ny = y + dy; if (ny < 0 || ny >= H) continue;
        for (let dx = -1; dx <= 1; dx++) {
          if (!dx && !dy) continue;
          const nx = x + dx; if (nx < 0 || nx >= W) continue;
          const q = ny * W + nx;
          if (lab[q] || alpha[q] <= TH || isPic[q] || grp[q] !== gs) continue;
          lab[q] = nc; if (sp < stack.length) stack[sp++] = q;
        }
      }
    }
    cx0.push(x0); cy0.push(y0); cx1.push(x1); cy1.push(y1); ccount.push(cnt);
  }
  // faint anti-aliasing pixels belong to the ink beside them
  for (let rep = 0; rep < 2; rep++) {
    const add = [];
    for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
      const p = y * W + x;
      if (lab[p] || !alpha[p] || isPic[p]) continue;
      let o = 0;
      for (let dy = -1; dy <= 1 && !o; dy++) for (let dx = -1; dx <= 1; dx++) { const l = lab[p + dy * W + dx]; if (l && grp[p + dy * W + dx] === grp[p]) { o = l; break; } }
      if (o) add.push(p, o);
    }
    for (let k = 0; k < add.length; k += 2) lab[add[k]] = add[k + 1];
  }

  // ---- which leaf does each piece of ink belong to?
  progress(0.2);
  const CELL = 32, gw = Math.ceil(W / CELL), gh = Math.ceil(H / CELL);
  const grid = new Array(gw * gh);
  const toks = [];
  leaves.forEach((lf, i) => { if (lf.k === 'tok') toks.push(i); });
  for (const i of toks) {
    const [x0, y0, x1, y1] = leaves[i].r;
    for (let gy = Math.max(0, (y0 - 1) / CELL | 0); gy <= Math.min(gh - 1, (y1 + 1) / CELL | 0); gy++)
      for (let gx = Math.max(0, (x0 - 1) / CELL | 0); gx <= Math.min(gw - 1, (x1 + 1) / CELL | 0); gx++) (grid[gy * gw + gx] ||= []).push(i);
  }
  const votes = new Map();
  const L1 = leaves.length + 1;
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const p = y * W + x, l = lab[p];
      if (!l || alpha[p] <= TH) continue;
      const cand = grid[((y / CELL) | 0) * gw + ((x / CELL) | 0)];
      if (!cand) continue;
      let best = -1, ba = Infinity;
      for (const i of cand) {
        const r = leaves[i].r;
        if (x >= r[0] - 1 && x <= r[2] + 1 && y >= r[1] - 1 && y <= r[3] + 1) { const a = area(r); if (a < ba) { ba = a; best = i; } }
      }
      if (best >= 0) { const key = l * L1 + best; votes.set(key, (votes.get(key) || 0) + 1); }
    }
  }
  const bestVote = new Int32Array(nc + 1).fill(-1), bestCnt = new Int32Array(nc + 1);
  for (const [key, v] of votes) {
    const l = Math.floor(key / L1), lf = key - l * L1;
    if (v > bestCnt[l]) { bestCnt[l] = v; bestVote[l] = lf; }
  }
  const pseudo = { bar: [], draw: [] };
  leaves.forEach((lf, i) => { if (lf.k === 'bar') pseudo.bar.push(i); else if (lf.k === 'draw') pseudo.draw.push(i); });
  const inside = (r, x, y) => x >= r[0] - 2 && x <= r[2] + 2 && y >= r[1] - 2 && y <= r[3] + 2;
  const smallest = (list, x, y, ok) => {
    let b = -1, ba = Infinity;
    for (const i of list) { const r = leaves[i].r; if (inside(r, x, y) && (!ok || ok(r)) && area(r) < ba) { ba = area(r); b = i; } }
    return b;
  };
  const dist = (r, x0, y0, x1, y1) => Math.hypot(Math.max(r[0] - x1, x0 - r[2], 0), Math.max(r[1] - y1, y0 - r[3], 0));
  const compLeaf = new Int32Array(nc + 1).fill(-1);
  const extra = [];                              // leaves created for ink nobody claimed
  for (let c = 1; c <= nc; c++) {
    if (cgrp[c]) { compLeaf[c] = cgrp[c] - 1; continue; }                // ink of an underline / rule: its own leaf
    const w = cx1[c] - cx0[c] + 1, hh = cy1[c] - cy0[c] + 1, mx = (cx0[c] + cx1[c]) / 2, my = (cy0[c] + cy1[c]) / 2;
    const line = (hh <= 7 && w >= 22) || (w <= 7 && hh >= 22);
    let t = -1;
    const wideBar = (r) => w >= (r[2] - r[0]) * 0.6 && hh <= 8;
    const tokVote = bestVote[c] >= 0 && bestCnt[c] >= ccount[c] * 0.5;
    if (line) {
      t = smallest(pseudo.bar, mx, my, wideBar);
      if (t < 0) {
        // a long dash is a line of a drawing only when it belongs to it: a radical's overline, a frame, a table rule.
        // A minus / equals sign that sits inside a boxed callout is written together with its own symbol.
        const dr = smallest(pseudo.draw, mx, my);
        if (dr >= 0) {
          const r = leaves[dr].r;
          const spans = w >= (r[2] - r[0]) * 0.5 || hh >= (r[3] - r[1]) * 0.5;
          if (!tokVote || (leaves[dr].math && spans)) t = dr;
        }
      }
    }
    if (t < 0 && tokVote) t = bestVote[c];
    // a short fraction bar (d/2) lies between its numerator and denominator, inside no word: it is the bar's own ink
    if (t < 0 && hh <= 8) t = smallest(pseudo.bar, mx, my, wideBar);
    // a dot / mark a hair outside the word's box (the dots under Kurdish letters, a full stop) belongs to the nearest word,
    // not to the frame or table around it - otherwise it would appear before the text
    if (t < 0 && w <= 14 && hh <= 14 && ccount[c] < 90) {
      const dr = smallest(pseudo.draw, mx, my);
      if (dr < 0 || leaves[dr].box) {
        let b = -1, bd = 8;
        for (const i of toks) { const d = dist(leaves[i].r, cx0[c], cy0[c], cx1[c], cy1[c]); if (d < bd) { bd = d; b = i; } }
        if (b >= 0) t = b;
      }
    }
    if (t < 0) t = smallest(pseudo.draw, mx, my);
    if (t < 0) t = smallest(pseudo.bar, mx, my);
    if (t < 0 && bestVote[c] >= 0) t = bestVote[c];
    if (t < 0) {
      let b = -1, bd = 40;
      for (const i of toks) { const d = dist(leaves[i].r, cx0[c], cy0[c], cx1[c], cy1[c]); if (d < bd) { bd = d; b = i; } }
      t = b;
    }
    if (t < 0) {                                  // nothing near: write it as a leaf of its own, in reading position
      extra.push({ k: 'tok', r: [cx0[c], cy0[c], cx1[c], cy1[c]], rtl: false, after: -1 });
      t = leaves.length + extra.length - 1;
    }
    compLeaf[c] = t;
  }
  const all = leaves.concat(extra);
  const members = all.map(() => []);
  for (let c = 1; c <= nc; c++) members[compLeaf[c]].push(c);

  // ---- write order inside each leaf: skeleton -> pen path, every pixel gets the time of its nearest pen point
  const frac = new Float32Array(N);
  const done = all.map(() => null);
  const OFF8 = [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]];
  for (let li = 0; li < all.length; li++) {
    if (li % 40 === 0) progress(0.3 + 0.55 * li / all.length);
    const lf = all[li];
    if (lf.k === 'pic' || lf.k === 'mark') continue;
    const cs = members[li];
    if (!cs.length) continue;
    // order the pieces
    const info = cs.map((c) => ({ c, x0: cx0[c], x1: cx1[c], y0: cy0[c], y1: cy1[c], n: ccount[c] }));
    const rtl = !!lf.rtl;
    // Kurdish / Arabic letters: the dots belong to the letter they sit under or over. They are not strokes of their own
    // (the pen would write them before or after the whole word); they appear when the pen passes their letter.
    let seqOrder, dotsOf = null;
    if (rtl) {
      const big = Math.max(...info.map((o) => o.n));
      const lim = Math.min(130, big * 0.5);
      const main = info.filter((o) => o.n >= lim), dots = info.filter((o) => o.n < lim);
      if (!main.length) seqOrder = info.sort((a, b) => b.x1 - a.x1);
      else {
        main.sort((a, b) => b.x1 - a.x1);
        dotsOf = new Map(main.map((o) => [o, []]));
        for (const d of dots) {
          const mx = (d.x0 + d.x1) / 2;
          let b = main[0], bd = Infinity;
          for (const m of main) { const dd = Math.max(m.x0 - mx, mx - m.x1, 0); if (dd < bd) { bd = dd; b = m; } }
          dotsOf.get(b).push(d);
        }
        seqOrder = main;
      }
    } else {
      seqOrder = info.slice().sort((a, b) => (lf.k === 'draw' ? (a.y0 - b.y0 || a.x0 - b.x0) : (a.x0 - b.x0) || (a.y0 - b.y0)));
    }
    const mkPart = (o) => {
      const c = o.c, x0 = o.x0 - 1, y0 = o.y0 - 1, w = o.x1 - o.x0 + 3, h = o.y1 - o.y0 + 3;
      const m = new Uint8Array(w * h), own = new Uint8Array(w * h);
      let strong = 0;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const gx = x0 + x, gy = y0 + y;
        if (gx < 0 || gy < 0 || gx >= W || gy >= H) continue;
        const p = gy * W + gx;
        if (lab[p] !== c) continue;
        own[y * w + x] = 1;
        if (alpha[p] > SK) { m[y * w + x] = 1; strong++; }
      }
      if (!strong) for (let i = 0; i < m.length; i++) m[i] = own[i];
      const sk = m.slice();
      thin(sk, w, h);
      let seq = order(sk, w, h, rtl);
      if (!seq.length) seq = order(m, w, h, rtl);
      if (!seq.length) return null;
      // nearest pen point (along the path) for every pixel of the piece
      const tm = new Int32Array(w * h).fill(-1);
      const q = new Int32Array(w * h);
      let qh = 0, qt = 0;
      for (let k = 0; k < seq.length; k++) { tm[seq[k]] = k; q[qt++] = seq[k]; }
      while (qh < qt) {
        const p = q[qh++], x = p % w, y = (p / w) | 0;
        for (const [dx, dy] of OFF8) {
          const nx = x + dx, ny = y + dy;
          if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
          const r = ny * w + nx;
          if (tm[r] >= 0 || !own[r]) continue;
          tm[r] = tm[p]; q[qt++] = r;
        }
      }
      return { x0, y0, w, h, tm, seq, o };
    };
    const parts = [], partOf = new Map(), loose = [];
    for (const o of seqOrder) {
      const pt = mkPart(o);
      if (pt) { parts.push(pt); partOf.set(o, pt); }
      else if (dotsOf) loose.push(...dotsOf.get(o));                 // a letter without a skeleton: its dots are written as strokes
    }
    for (const d of loose) { const pt = mkPart(d); if (pt) parts.push(pt); }
    if (dotsOf && !parts.length) for (const o of seqOrder) for (const d of dotsOf.get(o)) { const pt = mkPart(d); if (pt) parts.push(pt); }
    if (!parts.length) continue;
    let total = 0;
    for (const o of parts) total += o.seq.length;
    let off = 0;
    const path = [];
    for (const o of parts) {
      for (let y = 0; y < o.h; y++) for (let x = 0; x < o.w; x++) {
        const t = o.tm[y * o.w + x];
        if (t < 0) continue;
        const gx = o.x0 + x, gy = o.y0 + y;
        if (gx < 0 || gy < 0 || gx >= W || gy >= H) continue;
        frac[gy * W + gx] = (off + t) / total;
      }
      for (const i of o.seq) path.push(o.x0 + (i % o.w), o.y0 + ((i / o.w) | 0));
      // the dots of this letter: they appear at the moment the pen is next to them
      const ds = dotsOf && o.o ? dotsOf.get(o.o) : null;
      if (ds && ds.length) for (const d of ds) {
        if (!partOf.has(o.o) || partOf.get(o.o) !== o) continue;
        const dx = (d.x0 + d.x1) / 2, dy = (d.y0 + d.y1) / 2;
        let bk = 0, bd = Infinity;
        for (let k = 0; k < o.seq.length; k++) {
          const i = o.seq[k], ex = o.x0 + (i % o.w) - dx, ey = o.y0 + ((i / o.w) | 0) - dy, dd = ex * ex + ey * ey;
          if (dd < bd) { bd = dd; bk = k; }
        }
        const f = (off + bk) / total;
        for (let y = d.y0 - 2; y <= d.y1 + 2; y++) for (let x = d.x0 - 2; x <= d.x1 + 2; x++) {
          if (x < 0 || y < 0 || x >= W || y >= H) continue;
          if (lab[y * W + x] === d.c) frac[y * W + x] = f;
        }
      }
      off += o.seq.length;
    }
    done[li] = { len: total, path };
  }

  // ---- pictures: outline first, then filled in diagonal bands
  const picT = new Float32Array(N);
  for (let li = 0; li < all.length; li++) {
    const lf = all[li];
    if (lf.k !== 'pic') continue;
    const [x0, y0, x1, y1] = lf.r.map((v, i) => Math.max(0, Math.min(i % 2 ? H : W, Math.round(v))));
    const w = x1 - x0, h = y1 - y0, cxm = (x0 + x1) / 2, cym = (y0 + y1) / 2;
    const gray = (p) => (pix[p * 4] * 0.299 + pix[p * 4 + 1] * 0.587 + pix[p * 4 + 2] * 0.114);
    const pts = [];
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
      const p = y * W + x;
      if (alpha[p] <= 8) continue;
      let t;
      const gxv = x + 1 < x1 ? gray(p + 1) - gray(p) : 0, gyv = y + 1 < y1 ? gray(p + W) - gray(p) : 0;
      if (Math.hypot(gxv, gyv) > 38) t = ((Math.atan2(y - cym, x - cxm) + Math.PI) / (2 * Math.PI)) * 0.5;
      else {
        const band = Math.floor((x - x0 + y - y0) / 22), u = (((x - y) % 400) + 400) % 400 / 400;
        const nb = Math.floor((w + h) / 22) + 1;
        t = 0.5 + 0.499 * ((band + (band % 2 === 0 ? u : 1 - u)) / nb);
      }
      picT[p] = t; lab[p] = -(li + 1);
      pts.push([t, x, y]);
    }
    if (!pts.length) continue;
    pts.sort((a, b) => a[0] - b[0]);
    const path = [];
    for (let k = 0; k < 500; k++) { const q = pts[Math.min(pts.length - 1, Math.floor(k * (pts.length - 1) / 499))]; path.push(q[1], q[2]); }
    done[li] = { len: 1300 + (w * h) / 150, path, pic: true };
  }

  // ---- timeline
  progress(0.9);
  const tl = [];
  let t = 0.5, prev = null, lastReal = -1;
  const steps = new Map();                      // pause point (seconds) -> level: 1 line, 2 block, 3 note
  const addStep = (x, lv) => { const k = +x.toFixed(3); steps.set(k, Math.max(steps.get(k) || 0, lv === true ? 2 : lv || 0)); };
  const marks = [], penToks = [];
  const secs = (u) => u / RATE;
  const MAX_DRAW = 3;                           // a frame, table, figure or picture is never drawn for longer than 3 seconds
  for (let li = 0; li < all.length; li++) {
    const lf = all[li];
    if (lf.k === 'mark') {
      const e0 = t + secs(250);
      marks.push({ s: +t.toFixed(3), e: +e0.toFixed(3), r: lf.r.slice(), c: `rgb(${lf.c[0]},${lf.c[1]},${lf.c[2]})`, bands: lf.bands || 1 });
      t = e0; continue;
    }
    const d = done[li];
    if (!d) { if (lf.step && lastReal >= 0) addStep(tl[lastReal].e + 0.02, lf.step); continue; }
    const first = [d.path[0], d.path[1]];
    const gap = prev ? Math.min(90, Math.hypot(first[0] - prev[0], first[1] - prev[1]) * 0.12) : 0;
    t += secs(gap);
    const s = t, w = Math.min(d.pic ? d.len : d.len + 22, lf.k === 'draw' || lf.k === 'pic' ? MAX_DRAW * RATE : Infinity);
    t += secs(w);
    tl.push({ li, s, e: t });
    d.s = s; d.e = t;
    prev = [d.path[d.path.length - 2], d.path[d.path.length - 1]];
    lastReal = tl.length - 1;
    if (lf.step) addStep(t + 0.02, lf.step);
  }
  const D = (tl.length ? tl[tl.length - 1].e : t) + 0.3;
  addStep(D, 3);
  for (const o of tl) {
    const d = done[o.li];
    const n = Math.min(d.path.length / 2, Math.max(2, Math.floor((d.pic ? 1300 : d.len + 22) / 14)), 48);
    const pts = [];
    for (let k = 0; k < n; k++) { const j = Math.min(d.path.length / 2 - 1, Math.round(k * (d.path.length / 2 - 1) / Math.max(1, n - 1))); pts.push(d.path[2 * j], d.path[2 * j + 1]); }
    penToks.push([+o.s.toFixed(3), +o.e.toFixed(3), pts]);
  }

  // ---- per-pixel time (16 bit)
  const val = new Uint16Array(N);
  const sOf = new Float32Array(all.length), eOf = new Float32Array(all.length);
  for (const o of tl) { sOf[o.li] = o.s; eOf[o.li] = o.e; }
  for (let p = 0; p < N; p++) {
    const l = lab[p];
    if (!l || !alpha[p]) continue;
    let li, f;
    if (l < 0) { li = -l - 1; f = picT[p]; } else { li = compLeaf[l]; f = frac[p]; }
    if (!done[li]) continue;
    const abs = sOf[li] + f * (eOf[li] - sOf[li]);
    val[p] = Math.max(1, Math.min(65534, Math.round(abs / D * 65533) + 1));
  }
  progress(1);
  if (inp.debug) return { val, dbg: { nc, cx0, cy0, cx1, cy1, ccount, compLeaf: Array.from(compLeaf), leaves: all, s: Array.from(sOf), e: Array.from(eOf) }, toks: penToks, steps: [], marks, dur: +D.toFixed(3) };
  const stepT = [...steps.keys()].sort((a, b) => a - b);
  return { val, toks: penToks, steps: stepT, stepLv: stepT.map((k) => steps.get(k)), marks, dur: +D.toFixed(3) };
}

if (typeof module !== 'undefined' && module.exports) module.exports = { run };
else if (typeof self !== 'undefined') {
  self.onmessage = (e) => {
    try {
      const out = run(e.data, (v) => self.postMessage({ type: 'progress', v }));
      self.postMessage({ type: 'done', out, pix: e.data.pix }, [out.val.buffer, e.data.pix.buffer]);
    } catch (err) { self.postMessage({ type: 'error', message: String(err && err.stack || err) }); }
  };
}
})(typeof self !== 'undefined' ? self : this);
