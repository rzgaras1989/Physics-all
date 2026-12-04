// Teaching pointer: a coloured arrow you drag (or tap the text) to place on any word.
// It lives inside the document, so it stays on the same word while the page scrolls.
import { icon } from './icons.js';
import { settings } from './store.js';
import { h, $, $$ } from './ui.js';

export const PTR_COLORS = ['#e11d48', '#f97316', '#facc15', '#22c55e', '#06b6d4', '#2563eb', '#7c3aed', '#ec4899', '#111827', '#ffffff'];
export const PTR_SIZES = { s: 30, m: 42, l: 58 };
const SIZE_NAMES = { s: 'بچووک', m: 'مامناوەند', l: 'گەورە' };

function lum(hex) {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex || '');
  if (!m) return 0;
  const n = parseInt(m[1], 16);
  const c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
}
export function arrowSVG(color) {
  const edge = lum(color) > 0.45 ? '#111827' : '#ffffff';
  // tip of the arrow is at (4,2) in a 32x32 box
  return `<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M4 2 L4 25.5 L10.2 19.8 L14.6 29.4 L19.6 27.2 L15.3 17.8 L23.8 17.8 Z" fill="${color}" stroke="${edge}" stroke-width="2.1" stroke-linejoin="round"/></svg>`;
}

export class Pointer {
  constructor(host, scroller) {
    this.host = host; // positioned container that scrolls with the text
    this.sc = scroller;
    this.on = false;
    this.x = null; this.y = null;
    this.el = h(`<div class="ptr" role="img" aria-label="ماوس"><i class="halo"></i><span class="arrow"></span></div>`);
    this.bar = h(`<div class="ptr-bar">
      <button class="pb-col" title="ڕەنگی ماوس"><i></i></button>
      <button class="pb-size" title="قەبارەی ماوس">${icon('move')}<b></b></button>
      <button class="pb-x" title="داخستنی ماوس">${icon('close')}</button>
      <div class="pb-pal" hidden>${PTR_COLORS.map((c) => `<button data-c="${c}" style="--c:${c}" title="${c}"></button>`).join('')}<label class="pb-custom" title="ڕەنگی تر">${icon('palette')}<input type="color"></label></div>
    </div>`);
    host.appendChild(this.el);
    document.body.appendChild(this.bar);
    this.style();
    this.bindDrag();
    this.bindBar();
    this.onTap = (e) => {
      if (!this.on || document.body.classList.contains('editing')) return;
      if (e.target.closest('button,a,input,.ptr,.sol-btn,.ed-tools')) return;
      const r = this.host.getBoundingClientRect();
      this.place(e.clientX - r.left, e.clientY - r.top, true);
    };
    host.addEventListener('click', this.onTap);
    this.onKey = (e) => {
      if (!this.on || e.target.closest('input,textarea,[contenteditable],math-field')) return;
      const d = e.shiftKey ? 30 : 6;
      const mv = { ArrowLeft: [-d, 0], ArrowRight: [d, 0], ArrowUp: [0, -d], ArrowDown: [0, d] }[e.key];
      if (!mv) return;
      e.preventDefault();
      this.place(this.x + mv[0], this.y + mv[1]);
      this.keepVisible();
    };
    document.addEventListener('keydown', this.onKey);
  }
  style() {
    const s = settings.all();
    const px = PTR_SIZES[s.ptrSize] || PTR_SIZES.m;
    this.px = px;
    this.el.style.setProperty('--ps', px + 'px');
    this.el.style.setProperty('--pc', s.ptrColor);
    $('.arrow', this.el).innerHTML = arrowSVG(s.ptrColor);
    $('.pb-col i', this.bar).style.background = s.ptrColor;
    $('.pb-size b', this.bar).textContent = SIZE_NAMES[s.ptrSize] || SIZE_NAMES.m;
    $('.pb-custom input', this.bar).value = /^#[0-9a-f]{6}$/i.test(s.ptrColor) ? s.ptrColor : '#e11d48';
    $$('.pb-pal [data-c]', this.bar).forEach((b) => b.classList.toggle('on', b.dataset.c.toLowerCase() === String(s.ptrColor).toLowerCase()));
    if (this.x != null) this.paint();
  }
  tip() { return { dx: (4 / 32) * this.px, dy: (2 / 32) * this.px }; }
  paint() {
    const { dx, dy } = this.tip();
    this.el.style.transform = `translate(${this.x - dx}px, ${this.y - dy}px)`;
  }
  place(x, y, animate = false) {
    const w = this.host.clientWidth, hgt = this.host.scrollHeight;
    this.x = Math.max(0, Math.min(w - 4, x));
    this.y = Math.max(0, Math.min(hgt - 4, y));
    this.el.classList.toggle('anim', animate);
    this.paint();
    if (animate) setTimeout(() => this.el.classList.remove('anim'), 260);
  }
  center() {
    const hr = this.host.getBoundingClientRect(), sr = this.sc.getBoundingClientRect();
    this.place(hr.width / 2, sr.top + sr.height * 0.42 - hr.top);
  }
  keepVisible() {
    const sr = this.sc.getBoundingClientRect(), hr = this.host.getBoundingClientRect();
    const yv = hr.top + this.y;
    if (yv < sr.top + 70) this.sc.scrollBy({ top: yv - sr.top - 70 });
    else if (yv > sr.bottom - 70) this.sc.scrollBy({ top: yv - sr.bottom + 70 });
  }
  enable(v = !this.on) {
    this.on = v;
    this.el.classList.toggle('on', v);
    this.bar.classList.toggle('on', v);
    $('.pb-pal', this.bar).hidden = true;
    if (v) {
      const sr = this.sc.getBoundingClientRect(), hr = this.host.getBoundingClientRect();
      const yv = this.y == null ? null : hr.top + this.y;
      if (yv == null || yv < sr.top || yv > sr.bottom) this.center();
      else this.paint();
    }
    return v;
  }
  bindDrag() {
    let id = null, offX = 0, offY = 0, lastY = 0, raf = 0;
    const loop = () => {
      if (id == null) return;
      const sr = this.sc.getBoundingClientRect();
      const edge = 60;
      let v = 0;
      if (lastY < sr.top + edge) v = -Math.ceil((sr.top + edge - lastY) / 6);
      else if (lastY > sr.bottom - edge) v = Math.ceil((lastY - sr.bottom + edge) / 6);
      if (v) { this.sc.scrollTop += v; this.place(this.x, this.y + v); }
      raf = requestAnimationFrame(loop);
    };
    this.el.addEventListener('pointerdown', (e) => {
      if (!this.on) return;
      e.preventDefault(); e.stopPropagation();
      id = e.pointerId;
      this.el.setPointerCapture(id);
      const r = this.host.getBoundingClientRect();
      offX = e.clientX - r.left - this.x; offY = e.clientY - r.top - this.y;
      lastY = e.clientY;
      this.el.classList.add('drag');
      cancelAnimationFrame(raf); raf = requestAnimationFrame(loop);
    });
    this.el.addEventListener('pointermove', (e) => {
      if (e.pointerId !== id) return;
      const r = this.host.getBoundingClientRect();
      lastY = e.clientY;
      this.place(e.clientX - r.left - offX, e.clientY - r.top - offY);
    });
    const end = (e) => {
      if (e.pointerId !== id) return;
      id = null; cancelAnimationFrame(raf);
      this.el.classList.remove('drag');
    };
    this.el.addEventListener('pointerup', end);
    this.el.addEventListener('pointercancel', end);
    this.el.addEventListener('click', (e) => e.stopPropagation());
  }
  bindBar() {
    const pal = $('.pb-pal', this.bar);
    $('.pb-col', this.bar).onclick = () => { pal.hidden = !pal.hidden; };
    pal.addEventListener('click', (e) => {
      const c = e.target.closest('[data-c]')?.dataset.c;
      if (!c) return;
      settings.set('ptrColor', c); this.style(); pal.hidden = true;
    });
    $('.pb-custom input', this.bar).addEventListener('input', (e) => { settings.set('ptrColor', e.target.value); this.style(); });
    $('.pb-size', this.bar).onclick = () => {
      const order = ['s', 'm', 'l'];
      const cur = settings.get('ptrSize');
      settings.set('ptrSize', order[(order.indexOf(cur) + 1) % 3]);
      this.style();
    };
    $('.pb-x', this.bar).onclick = () => { this.enable(false); this.onClose?.(); };
  }
  destroy() {
    this.host.removeEventListener('click', this.onTap);
    document.removeEventListener('keydown', this.onKey);
    this.el.remove(); this.bar.remove();
  }
}
