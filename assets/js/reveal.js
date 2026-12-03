// "Mouse" reveal mode: every line stays hidden until the (real or virtual) mouse passes over it.
// Lines are revealed right-to-left following the pointer (RTL reading), or whole-line in 'line' mode.
import { icon } from './icons.js';

const LINE_SEL = '.b-p, .b-h, .b-eq, .b-img, .b-tbl tr, .sol-btn, .b-hr, .note-tag';

export class Reveal {
  constructor(doc, scroller, { mode = 'wipe' } = {}) {
    this.doc = doc; this.scroller = scroller; this.mode = mode;
    this.on = false; this.covers = []; this.state = new Map(); this.history = [];
    this.layer = document.createElement('div');
    this.layer.className = 'rv-layer';
    this.cursor = document.createElement('div');
    this.cursor.className = 'vcursor';
    this.cursor.innerHTML = `<svg viewBox="0 0 48 48"><defs><linearGradient id="vcg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#34d399"/><stop offset="1" stop-color="#7c6cff"/></linearGradient></defs><path d="M6 4 L40 22 L25 26 L33 42 L26 45 L18 29 L8 38 Z" fill="url(#vcg)" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/></svg>`;
    this.pad = document.createElement('div');
    this.pad.className = 'rv-pad glass';
    this.pad.innerHTML = `<button class="ibtn" data-k="up" title="دێڕی پێشوو">${icon('up')}</button><button class="ibtn" data-k="down" title="دێڕی دواتر">${icon('down')}</button><button class="ibtn" data-k="reset" title="شاردنەوەی هەموو">${icon('reset')}</button>`;
    document.body.append(this.cursor, this.pad);
    this.pad.addEventListener('click', (e) => {
      const k = e.target.closest('button')?.dataset.k;
      if (k === 'down') this.step(1); else if (k === 'up') this.step(-1); else if (k === 'reset') this.reset();
    });
    this._onMove = (e) => { if (e.pointerType === 'mouse' || e.buttons) this.at(e.clientX, e.clientY); };
    this._onKey = (e) => {
      if (!this.on) return;
      if (e.key === 'ArrowDown' || e.key === 'PageDown' || e.key === ' ') { e.preventDefault(); this.step(1); }
      if (e.key === 'ArrowUp' || e.key === 'PageUp') { e.preventDefault(); this.step(-1); }
    };
    this._onTap = (e) => {
      if (!this.on) return;
      const c = this.hit(e.clientX, e.clientY);
      if (c && c.frac < 0.999) { e.preventDefault(); e.stopPropagation(); this.setFrac(c, 1); }
    };
    this._onSol = () => { if (this.on) this.build(); };
    this._relayout = () => { if (this.on) { clearTimeout(this._rt); this._rt = setTimeout(() => this.build(), 120); } };
    this.ro = new ResizeObserver(this._relayout);
    this.initCursor();
  }

  enable(on = !this.on) {
    this.on = on;
    this.cursor.classList.toggle('on', on);
    this.pad.classList.toggle('on', on);
    if (on) {
      if (!this.layer.isConnected) this.doc.appendChild(this.layer);
      this.scroller.addEventListener('pointermove', this._onMove);
      this.scroller.addEventListener('click', this._onTap, true);
      document.addEventListener('keydown', this._onKey);
      this.doc.addEventListener('solchange', this._onSol);
      this.doc.classList.add('rv-on');
      this.ro.observe(this.doc);
      const r = this.scroller.getBoundingClientRect();
      this.placeCursor(r.left + r.width * 0.75, r.top + 90);
      this.build();
      // lines above the current viewport count as already read
      const top = r.top - this.doc.getBoundingClientRect().top;
      for (const c of this.covers) if (c.bottom < top + 4) { c.frac = 1; this.state.set(c.key, 1); this.paint(c); }
    } else {
      this.layer.remove();
      this.scroller.removeEventListener('pointermove', this._onMove);
      this.scroller.removeEventListener('click', this._onTap, true);
      document.removeEventListener('keydown', this._onKey);
      this.doc.removeEventListener('solchange', this._onSol);
      this.doc.classList.remove('rv-on');
      this.ro.disconnect();
    }
    return on;
  }

  destroy() { this.enable(false); this.cursor.remove(); this.pad.remove(); }

  // ---------------------------------------------------------------- geometry
  lineRects(el) {
    const tag = el.tagName;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) return [];
    if (tag === 'TR' || el.classList.contains('b-img') || el.classList.contains('b-eq') || el.classList.contains('sol-btn') || tag === 'HR')
      return [{ top: r.top, bottom: r.bottom, left: r.left, right: r.right }];
    const range = document.createRange();
    range.selectNodeContents(el);
    const rects = [...range.getClientRects()].filter(x => x.width > 0.5 && x.height > 2);
    if (!rects.length) return [{ top: r.top, bottom: r.bottom, left: r.left, right: r.right }];
    rects.sort((a, b) => a.top - b.top);
    const lines = [];
    for (const x of rects) {
      const mid = (x.top + x.bottom) / 2;
      const L = lines.find(l => mid > l.top && mid < l.bottom);
      if (L) { L.top = Math.min(L.top, x.top); L.bottom = Math.max(L.bottom, x.bottom); L.left = Math.min(L.left, x.left); L.right = Math.max(L.right, x.right); }
      else lines.push({ top: x.top, bottom: x.bottom, left: x.left, right: x.right });
    }
    // stretch to block width so covers look tidy and fully hide the line
    for (const l of lines) { l.left = Math.min(l.left, r.left); l.right = Math.max(l.right, r.right); }
    // remove gaps between consecutive lines
    for (let i = 1; i < lines.length; i++) {
      const gap = lines[i].top - lines[i - 1].bottom;
      if (gap > 0 && gap < 14) { lines[i - 1].bottom += gap / 2; lines[i].top -= gap / 2; }
    }
    return lines;
  }

  build() {
    const base = this.doc.getBoundingClientRect();
    const els = [...this.doc.querySelectorAll(LINE_SEL)].filter(el => {
      if (el.closest('.rv-layer')) return false;
      if (el.matches('.b-p, .b-h') && el.parentElement?.closest('.b-tbl')) return false; // table rows are lines
      const sb = el.closest('.sol-body');
      if (sb && !sb.parentElement.classList.contains('open')) return false;
      return true;
    });
    const frag = document.createDocumentFragment();
    this.covers = [];
    for (const el of els) {
      const id = (el.closest('[data-id]')?.dataset.id || '') + ':' + (el.tagName === 'TR' ? [...el.parentElement.children].indexOf(el) : el.className);
      const lines = this.lineRects(el);
      lines.forEach((l, i) => {
        const key = id + ':' + i;
        const c = {
          key,
          top: l.top - base.top, bottom: l.bottom - base.top,
          left: l.left - base.left - 3, right: l.right - base.left + 3,
          frac: this.state.get(key) || 0, el: document.createElement('div'),
        };
        c.el.className = 'rv-cover';
        frag.appendChild(c.el);
        this.covers.push(c);
        this.paint(c);
      });
    }
    this.covers.sort((a, b) => a.top - b.top || b.right - a.right);
    this.layer.replaceChildren(frag);
  }

  paint(c) {
    const w = c.right - c.left;
    const hidden = Math.max(0, w * (1 - c.frac));
    const s = c.el.style;
    s.top = c.top + 'px'; s.height = (c.bottom - c.top) + 'px';
    s.left = c.left + 'px'; s.width = hidden + 'px';
    s.opacity = c.frac >= 0.999 ? '0' : '1';
  }

  setFrac(c, f) {
    if (f <= c.frac) return;
    if (c.frac === 0) this.history.push(c);
    c.frac = Math.min(1, f);
    this.state.set(c.key, c.frac);
    this.paint(c);
  }

  hit(x, y) {
    const base = this.doc.getBoundingClientRect();
    const dy = y - base.top, dx = x - base.left;
    return this.covers.find(c => dy >= c.top - 1 && dy <= c.bottom + 1 && dx >= c.left - 30 && dx <= c.right + 30) || null;
  }

  at(x, y) {
    if (!this.on) return;
    const c = this.hit(x, y);
    if (!c) return;
    if (this.mode === 'line') { this.setFrac(c, 1); return; }
    const base = this.doc.getBoundingClientRect();
    const dx = x - base.left;
    const f = (c.right - dx) / (c.right - c.left);
    this.setFrac(c, f > 0.92 ? 1 : f);
  }

  step(dir) {
    if (dir > 0) {
      const c = this.covers.find(c => c.frac < 0.999);
      if (!c) return;
      this.setFrac(c, 1);
      this.ensureVisible(c);
    } else {
      const c = this.history.pop();
      if (!c) return;
      c.frac = 0; this.state.delete(c.key); this.paint(c);
      this.ensureVisible(c);
    }
  }

  ensureVisible(c) {
    const base = this.doc.getBoundingClientRect();
    const sr = this.scroller.getBoundingClientRect();
    const y = base.top + c.bottom;
    if (y > sr.bottom - 60) this.scroller.scrollBy({ top: y - sr.bottom + sr.height * 0.4, behavior: 'smooth' });
    if (base.top + c.top < sr.top + 20) this.scroller.scrollBy({ top: base.top + c.top - sr.top - 80, behavior: 'smooth' });
  }

  reset() { this.state.clear(); this.history = []; this.build(); }

  // ---------------------------------------------------------------- virtual mouse
  placeCursor(x, y) {
    this.cx = Math.max(0, Math.min(innerWidth - 20, x));
    this.cy = Math.max(0, Math.min(innerHeight - 20, y));
    this.cursor.style.transform = `translate(${this.cx - 6}px, ${this.cy - 4}px)`;
  }

  initCursor() {
    const cur = this.cursor;
    cur.style.left = '0'; cur.style.top = '0';
    let drag = null, raf = 0;
    const loop = () => {
      if (!drag) return;
      const sr = this.scroller.getBoundingClientRect();
      const edge = 46;
      let v = 0;
      if (this.cy > sr.bottom - edge) v = (this.cy - (sr.bottom - edge)) / 3;
      else if (this.cy < sr.top + edge) v = -((sr.top + edge) - this.cy) / 3;
      if (v) { this.scroller.scrollTop += v; this.at(this.cx, this.cy); }
      raf = requestAnimationFrame(loop);
    };
    cur.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      cur.setPointerCapture(e.pointerId);
      drag = { dx: e.clientX - this.cx, dy: e.clientY - this.cy };
      cur.style.cursor = 'grabbing';
      raf = requestAnimationFrame(loop);
    });
    cur.addEventListener('pointermove', (e) => {
      if (!drag) return;
      this.placeCursor(e.clientX - drag.dx, e.clientY - drag.dy);
      this.at(this.cx, this.cy);
    });
    const end = () => { drag = null; cancelAnimationFrame(raf); cur.style.cursor = ''; };
    cur.addEventListener('pointerup', end);
    cur.addEventListener('pointercancel', end);
  }
}
