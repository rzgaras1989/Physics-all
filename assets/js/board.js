// Whiteboard: a panel that drops down under the top bar. Resizable (drag the handle or S/M/L/full),
// pen with pressure + smoothing, highlighter, eraser, colours, widths, undo/redo, clear, 3 backgrounds, save PNG.
// Strokes are stored normalised to the board width so they survive resizing; kept in localStorage.
import { icon } from './icons.js';
import { h, $, $$, toast } from './ui.js';

const KEY = 'pa.board';
const BGS = { white: '#ffffff', black: '#101318', green: '#123b2c' };
const PENS = {
  white: ['#111827', '#e11d48', '#2563eb', '#16a34a', '#f97316', '#7c3aed'],
  black: ['#ffffff', '#facc15', '#38bdf8', '#4ade80', '#fb7185', '#c084fc'],
  green: ['#ffffff', '#fde047', '#7dd3fc', '#fca5a5', '#bbf7d0', '#fdba74'],
};
const WIDTHS = [2, 4, 7, 12];
const SIZES = { s: 0.3, m: 0.5, l: 0.72 };

function load() {
  try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; }
}

export class Board {
  constructor(anchor) {
    const st = load();
    this.bg = BGS[st.bg] ? st.bg : 'white';
    this.strokes = Array.isArray(st.strokes) ? st.strokes : [];
    this.redo = [];
    this.tool = 'pen';
    this.color = st.color || PENS[this.bg][0];
    this.customColor = !PENS[this.bg].includes(this.color);
    this.width = WIDTHS.includes(st.width) ? st.width : 4;
    this.hFrac = typeof st.h === 'number' ? st.h : SIZES.m;
    this.full = false;
    this.anchor = anchor;
    this.el = h(`<section class="board" aria-label="بۆرد" hidden>
      <div class="bd-tools">
        <div class="bd-grp">
          <button data-t="pen" title="قەڵەم">${icon('pen')}</button>
          <button data-t="hl" title="هایلایت">${icon('marker')}</button>
          <button data-t="er" title="سڕەر">${icon('eraser')}</button>
        </div>
        <div class="bd-grp">
          <button data-a="undo" title="گەڕانەوە">${icon('undo')}</button>
          <button data-a="redo" title="دووبارەکردنەوە">${icon('redo')}</button>
          <button data-a="clear" title="سڕینەوەی هەموو">${icon('trash')}</button>
        </div>
        <div class="bd-grp">
          <button data-a="bg" title="ڕەنگی بۆرد: سپی / ڕەش / سەوز"><i class="bd-sw"></i></button>
          <button data-a="png" title="پاشەکەوتکردن وەک وێنە">${icon('download')}</button>
          <button data-a="size" title="شاشەی پڕ / بچووککردنەوە">${icon('fullscreen')}</button>
          <button data-a="close" class="bd-x" title="داخستنی بۆرد">${icon('close')}</button>
        </div>
        <i class="bd-br"></i>
        <div class="bd-grp bd-cols"></div>
        <div class="bd-grp bd-w">${WIDTHS.map((w) => `<button data-w="${w}" title="ئەستووری ${w}"><i style="--w:${Math.min(w, 12) + 2}px"></i></button>`).join('')}</div>
      </div>
      <div class="bd-stage"><canvas></canvas></div>
      <div class="bd-grip" title="ڕایبکێشە بۆ گەورە و بچووککردن"><i></i></div>
    </section>`);
    document.body.appendChild(this.el);
    this.cv = $('canvas', this.el);
    this.ctx = this.cv.getContext('2d');
    this.stage = $('.bd-stage', this.el);
    this.paintTools();
    this.bindTools();
    this.bindDraw();
    this.bindGrip();
    this.ro = new ResizeObserver(() => this.fit());
    this.ro.observe(this.stage);
  }
  get open() { return !this.el.hidden; }
  save() {
    try {
      localStorage.setItem(KEY, JSON.stringify({ bg: this.bg, strokes: this.strokes.slice(-600), color: this.color, width: this.width, h: this.hFrac }));
    } catch { /* storage full: keep drawing in memory */ }
  }
  toggle(v = !this.open) {
    this.el.hidden = !v;
    document.body.classList.toggle('board-on', v);
    if (v) { this.place(); this.fit(); }
    this.onToggle?.(v);
    return v;
  }
  place() {
    const top = this.anchor ? this.anchor.offsetHeight : 0;
    this.el.style.top = (this.full ? 0 : top) + 'px';
    const avail = innerHeight - (this.full ? 0 : top);
    const hh = this.full ? avail : Math.max(150, Math.min(avail - 20, innerHeight * this.hFrac));
    this.el.style.height = hh + 'px';
    this.el.classList.toggle('full', this.full);
    const sb = $('[data-a=size]', this.el);
    if (sb) sb.innerHTML = icon(this.full ? 'shrink' : 'fullscreen');
  }
  setSize(k) {
    if (k === 'full') this.full = !this.full;
    else { this.full = false; this.hFrac = SIZES[k]; }
    this.place(); this.save();
  }
  fit() {
    const r = this.stage.getBoundingClientRect();
    if (!r.width || !r.height) return;
    const dpr = Math.min(3, devicePixelRatio || 1);
    this.W = r.width; this.H = r.height;
    this.cv.width = Math.round(r.width * dpr); this.cv.height = Math.round(r.height * dpr);
    this.cv.style.width = r.width + 'px'; this.cv.style.height = r.height + 'px';
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    this.redraw();
  }
  buildCols() {
    const pens = PENS[this.bg];
    if (!pens.includes(this.color) && !this.customColor) this.color = pens[0];
    $('.bd-cols', this.el).innerHTML = pens.map((c) => `<button data-c="${c}" style="--c:${c}" title="${c}"></button>`).join('')
      + `<label class="bd-custom" title="ڕەنگی تر">${icon('palette')}<input type="color" value="${/^#[0-9a-f]{6}$/i.test(this.color) ? this.color : '#e11d48'}"></label>`;
  }
  paintTools() {
    this.el.dataset.bg = this.bg;
    this.stage.style.background = BGS[this.bg];
    $('.bd-sw', this.el).style.background = BGS[this.bg];
    if (this._bgBuilt !== this.bg) { this.buildCols(); this._bgBuilt = this.bg; }
    $$('[data-t]', this.el).forEach((b) => b.classList.toggle('on', b.dataset.t === this.tool));
    $$('[data-c]', this.el).forEach((b) => b.classList.toggle('on', b.dataset.c === this.color && !this.customColor));
    $('.bd-custom', this.el).classList.toggle('on', !!this.customColor);
    $('.bd-custom', this.el).style.setProperty('--c', this.color);
    $$('[data-w]', this.el).forEach((b) => b.classList.toggle('on', +b.dataset.w === this.width));
    $('[data-a=undo]', this.el).disabled = !this.strokes.length && !this.cleared;
    $('[data-a=redo]', this.el).disabled = !this.redo.length;
    this.stage.dataset.tool = this.tool;
  }
  bindTools() {
    const bar = $('.bd-tools', this.el);
    bar.addEventListener('click', async (e) => {
      const b = e.target.closest('button');
      if (!b) return;
      if (b.dataset.t) { this.tool = b.dataset.t; }
      else if (b.dataset.c) { this.color = b.dataset.c; this.customColor = false; if (this.tool === 'er') this.tool = 'pen'; }
      else if (b.dataset.w) { this.width = +b.dataset.w; }
      else {
        const a = b.dataset.a;
        if (a === 'undo') {
          if (this.strokes.length) this.redo.push(this.strokes.pop());
          else if (this.cleared) { this.strokes = this.cleared; this.cleared = null; }
          this.redraw();
        }
        else if (a === 'redo' && this.redo.length) { this.strokes.push(this.redo.pop()); this.redraw(); }
        else if (a === 'clear') {
          if (!this.strokes.length) return;
          this.cleared = this.strokes; this.strokes = []; this.redo = []; this.redraw();
          toast('بۆرد پاک کرایەوە — بۆ گەڕانەوە ↶ دابگرە');
        }
        else if (a === 'bg') { const ks = Object.keys(BGS); this.bg = ks[(ks.indexOf(this.bg) + 1) % ks.length]; this.color = PENS[this.bg][0]; this.customColor = false; this.redraw(); }
        else if (a === 'png') this.exportPNG();
        else if (a === 'size') this.setSize('full');
        else if (a === 'close') this.toggle(false);
      }
      this.paintTools(); this.save();
    });
    bar.addEventListener('input', (e) => {
      if (e.target.type !== 'color') return;
      this.color = e.target.value; this.customColor = true;
      if (this.tool === 'er') this.tool = 'pen';
      this.paintTools(); this.save();
    });
    // double-tap the grip cycles S → M → L
    $('.bd-grip', this.el).addEventListener('dblclick', () => {
      const order = ['s', 'm', 'l'];
      const cur = order.reduce((best, k) => Math.abs(SIZES[k] - this.hFrac) < Math.abs(SIZES[best] - this.hFrac) ? k : best, 'm');
      this.setSize(order[(order.indexOf(cur) + 1) % 3]);
    });
    addEventListener('resize', () => { if (this.open) this.place(); });
  }
  bindGrip() {
    const g = $('.bd-grip', this.el);
    let id = null, y0 = 0, h0 = 0;
    g.addEventListener('pointerdown', (e) => {
      e.preventDefault(); id = e.pointerId; g.setPointerCapture(id);
      y0 = e.clientY; h0 = this.el.getBoundingClientRect().height; this.full = false;
      this.el.classList.add('resizing');
    });
    g.addEventListener('pointermove', (e) => {
      if (e.pointerId !== id) return;
      const top = this.el.getBoundingClientRect().top;
      const hh = Math.max(150, Math.min(innerHeight - top - 8, h0 + e.clientY - y0));
      this.el.style.height = hh + 'px';
      this.hFrac = hh / innerHeight;
    });
    const end = (e) => { if (e.pointerId !== id) return; id = null; this.el.classList.remove('resizing'); this.el.classList.remove('full'); this.fit(); this.save(); };
    g.addEventListener('pointerup', end); g.addEventListener('pointercancel', end);
  }
  // ---------------------------------------------------------- drawing
  bindDraw() {
    const cv = this.cv;
    let cur = null, pid = null;
    const pt = (e) => {
      const r = cv.getBoundingClientRect();
      const pr = e.pointerType === 'pen' ? (e.pressure || 0.5) : e.pointerType === 'touch' && e.pressure > 0 && e.pressure !== 0.5 ? e.pressure : 0.5;
      return [(e.clientX - r.left) / this.W, (e.clientY - r.top) / this.W, +pr.toFixed(2)];
    };
    cv.addEventListener('pointerdown', (e) => {
      if (pid != null) return;
      e.preventDefault(); pid = e.pointerId; cv.setPointerCapture(pid);
      if (this.tool === 'er') { cur = { er: true }; this.eraseAt(pt(e)); return; }
      cur = { c: this.color, w: this.width / 380, hl: this.tool === 'hl' ? 1 : 0, p: [pt(e)] };
      this.strokes.push(cur); this.redo = []; this.cleared = null;
      this.redraw();
    });
    cv.addEventListener('pointermove', (e) => {
      if (e.pointerId !== pid || !cur) return;
      const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [e];
      if (cur.er) { for (const ev of evs) this.eraseAt(pt(ev)); return; }
      for (const ev of evs) {
        const p = pt(ev), q = cur.p[cur.p.length - 1];
        if (Math.hypot(p[0] - q[0], p[1] - q[1]) * this.W < 1.2) continue;
        cur.p.push(p);
      }
      this.redraw();
    });
    const end = (e) => {
      if (e.pointerId !== pid) return;
      pid = null;
      if (cur && !cur.er) cur.p = cur.p.map((p) => [+p[0].toFixed(4), +p[1].toFixed(4), p[2]]);
      cur = null; this.paintTools(); this.save();
    };
    cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end);
  }
  eraseAt([x, y]) {
    const rad = 14 / this.W;
    const before = this.strokes.length;
    const hit = (s) => s.p.some((p, i) => {
      if (Math.hypot(p[0] - x, p[1] - y) < rad + s.w) return true;
      const q = s.p[i + 1];
      if (!q) return false;
      const dx = q[0] - p[0], dy = q[1] - p[1], L = dx * dx + dy * dy || 1e-9;
      const t = Math.max(0, Math.min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / L));
      return Math.hypot(p[0] + t * dx - x, p[1] + t * dy - y) < rad + s.w;
    });
    const gone = this.strokes.filter(hit);
    if (!gone.length) return;
    this.strokes = this.strokes.filter((s) => !gone.includes(s));
    this.redo = [];
    if (this.strokes.length !== before) this.redraw();
  }
  drawStroke(ctx, s, W) {
    const pts = s.p;
    if (!pts.length) return;
    ctx.save();
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.strokeStyle = s.c; ctx.fillStyle = s.c;
    if (s.hl) { ctx.globalAlpha = 0.33; ctx.lineCap = 'butt'; }
    const base = s.w * W * (s.hl ? 3.2 : 1);
    if (pts.length === 1) {
      ctx.beginPath(); ctx.arc(pts[0][0] * W, pts[0][1] * W, Math.max(0.8, base * (0.5 + pts[0][2]) / 2), 0, Math.PI * 2); ctx.fill();
      ctx.restore(); return;
    }
    if (s.hl) {
      ctx.lineWidth = base;
      ctx.beginPath(); ctx.moveTo(pts[0][0] * W, pts[0][1] * W);
      for (let i = 1; i < pts.length - 1; i++) {
        const mx = (pts[i][0] + pts[i + 1][0]) / 2 * W, my = (pts[i][1] + pts[i + 1][1]) / 2 * W;
        ctx.quadraticCurveTo(pts[i][0] * W, pts[i][1] * W, mx, my);
      }
      const l = pts[pts.length - 1]; ctx.lineTo(l[0] * W, l[1] * W); ctx.stroke();
      ctx.restore(); return;
    }
    // variable width: draw short smoothed segments, width follows pressure
    let px = pts[0][0] * W, py = pts[0][1] * W;
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i];
      const mx = (a[0] + b[0]) / 2 * W, my = (a[1] + b[1]) / 2 * W;
      ctx.lineWidth = Math.max(0.8, base * (0.55 + (a[2] + b[2]) / 2 * 0.9));
      ctx.beginPath(); ctx.moveTo(px, py); ctx.quadraticCurveTo(a[0] * W, a[1] * W, mx, my); ctx.stroke();
      px = mx; py = my;
    }
    const l = pts[pts.length - 1];
    ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(l[0] * W, l[1] * W); ctx.stroke();
    ctx.restore();
  }
  redraw() {
    if (!this.W) return;
    const ctx = this.ctx;
    ctx.clearRect(0, 0, this.W, this.H);
    for (const s of this.strokes) this.drawStroke(ctx, s, this.W);
  }
  exportPNG() {
    const scale = 2, W = this.W, H = this.H;
    const c = document.createElement('canvas');
    c.width = W * scale; c.height = H * scale;
    const x = c.getContext('2d');
    x.setTransform(scale, 0, 0, scale, 0, 0);
    x.fillStyle = BGS[this.bg]; x.fillRect(0, 0, W, H);
    for (const s of this.strokes) this.drawStroke(x, s, W);
    c.toBlob((b) => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(b);
      const d = new Date();
      a.download = `board-${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, '0')}${String(d.getDate()).padStart(2, '0')}-${String(d.getHours()).padStart(2, '0')}${String(d.getMinutes()).padStart(2, '0')}.png`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
      toast('وێنەی بۆرد پاشەکەوت کرا ✓');
    }, 'image/png');
  }
}
