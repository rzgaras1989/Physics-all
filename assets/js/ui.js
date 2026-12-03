// Small UI helpers: toasts, modals, confirm, image compression, lightbox.
import { icon } from './icons.js';

export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export function h(html) { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; }

let toastEl, toastT;
export function toast(msg, ms = 2600) {
  if (!toastEl) { toastEl = h('<div class="toast glass"></div>'); document.body.appendChild(toastEl); }
  toastEl.textContent = msg;
  toastEl.classList.add('on');
  clearTimeout(toastT);
  toastT = setTimeout(() => toastEl.classList.remove('on'), ms);
}

export function modal({ title = '', body, wide = false, onClose } = {}) {
  const m = h(`<div class="modal"><div class="sheet ${wide ? 'wide' : ''}" role="dialog"><div class="sheet-h"><h3>${esc(title)}</h3><button class="ibtn x" aria-label="داخستن">${icon('close')}</button></div><div class="sheet-b"></div></div></div>`);
  const b = m.querySelector('.sheet-b');
  if (typeof body === 'string') b.innerHTML = body; else if (body) b.appendChild(body);
  document.body.appendChild(m);
  requestAnimationFrame(() => m.classList.add('on'));
  const close = () => {
    m.classList.remove('on');
    setTimeout(() => m.remove(), 300);
    onClose?.();
    document.removeEventListener('keydown', onKey);
  };
  const onKey = (e) => { if (e.key === 'Escape') close(); };
  document.addEventListener('keydown', onKey);
  m.querySelector('.x').onclick = close;
  m.addEventListener('pointerdown', (e) => { if (e.target === m) m._down = true; });
  m.addEventListener('click', (e) => { if (e.target === m && m._down) close(); m._down = false; });
  return { el: m, body: b, close };
}

export function confirmBox(text, { ok = 'بەڵێ', danger = false } = {}) {
  return new Promise((res) => {
    const body = h(`<div><p style="line-height:2">${esc(text)}</p><div class="row" style="justify-content:flex-end;margin-top:8px"><button class="btn ghost sm no">نەخێر</button><button class="btn sm ${danger ? 'danger' : ''} yes">${esc(ok)}</button></div></div>`);
    const m = modal({ title: '', body, onClose: () => res(false) });
    body.querySelector('.no').onclick = () => { m.close(); };
    body.querySelector('.yes').onclick = () => { res(true); m.close(); };
  });
}

export function promptBox(title, value = '', { placeholder = '', multiline = false } = {}) {
  return new Promise((res) => {
    const body = h(`<div><div class="field">${multiline ? `<textarea class="inp" rows="3" placeholder="${esc(placeholder)}"></textarea>` : `<input class="inp" placeholder="${esc(placeholder)}">`}</div><div class="row" style="justify-content:flex-end"><button class="btn sm ok">پاشەکەوت</button></div></div>`);
    const inp = body.querySelector('.inp');
    inp.value = value;
    let done = false;
    const m = modal({ title, body, onClose: () => { if (!done) res(null); } });
    body.querySelector('.ok').onclick = () => { done = true; res(inp.value); m.close(); };
    setTimeout(() => inp.focus(), 250);
  });
}

// Compress an image file to WebP (falls back to JPEG) and return {mime, b64, url}
export async function compressImage(file, max = 1400, q = 0.82) {
  const bmp = await createImageBitmap(file).catch(async () => {
    const u = URL.createObjectURL(file);
    const im = new Image(); im.src = u; await im.decode(); return im;
  });
  const w = bmp.width, hgt = bmp.height;
  const s = Math.min(1, max / Math.max(w, hgt));
  const c = document.createElement('canvas');
  c.width = Math.round(w * s); c.height = Math.round(hgt * s);
  const g = c.getContext('2d');
  g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
  g.drawImage(bmp, 0, 0, c.width, c.height);
  let mime = 'image/webp';
  let url = c.toDataURL(mime, q);
  if (!url.startsWith('data:image/webp')) { mime = 'image/jpeg'; url = c.toDataURL(mime, q); }
  return { mime, b64: url.split(',')[1], url, w: c.width, h: c.height };
}

export function fmtTime(iso) {
  try {
    const d = new Date(iso);
    const now = new Date();
    const hm = d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
    if (d.toDateString() === now.toDateString()) return hm;
    return d.toLocaleDateString('en-GB', { day: '2-digit', month: '2-digit', year: '2-digit' }) + ' ' + hm;
  } catch { return ''; }
}

// ---------------------------------------------------------------- lightbox with pinch zoom
let lb;
export function lightbox(src) {
  if (!lb) {
    lb = h(`<div class="lightbox"><img alt=""><button class="ibtn">${icon('close')}</button></div>`);
    document.body.appendChild(lb);
    const img = lb.querySelector('img');
    let sc = 1, tx = 0, ty = 0, pts = new Map(), start = null;
    const apply = () => { img.style.transform = `translate(calc(-50% + ${tx}px), calc(-50% + ${ty}px)) scale(${sc})`; };
    lb._reset = () => { sc = 1; tx = 0; ty = 0; apply(); };
    lb.querySelector('.ibtn').onclick = () => lb.classList.remove('on');
    lb.addEventListener('pointerdown', (e) => { pts.set(e.pointerId, e); lb.setPointerCapture(e.pointerId); start = { sc, tx, ty, pts: new Map(pts) }; });
    lb.addEventListener('pointermove', (e) => {
      if (!pts.has(e.pointerId) || !start) return;
      pts.set(e.pointerId, e);
      const arr = [...pts.values()], s0 = [...start.pts.values()];
      if (arr.length >= 2 && s0.length >= 2) {
        const d = Math.hypot(arr[0].clientX - arr[1].clientX, arr[0].clientY - arr[1].clientY);
        const d0 = Math.hypot(s0[0].clientX - s0[1].clientX, s0[0].clientY - s0[1].clientY) || 1;
        sc = Math.max(1, Math.min(6, start.sc * d / d0));
      } else if (arr.length === 1 && s0.length >= 1) {
        tx = start.tx + (arr[0].clientX - s0[0].clientX);
        ty = start.ty + (arr[0].clientY - s0[0].clientY);
      }
      apply();
    });
    const up = (e) => { pts.delete(e.pointerId); start = { sc, tx, ty, pts: new Map(pts) }; };
    lb.addEventListener('pointerup', up); lb.addEventListener('pointercancel', up);
    lb.addEventListener('wheel', (e) => { e.preventDefault(); sc = Math.max(1, Math.min(6, sc * (e.deltaY < 0 ? 1.12 : 0.89))); apply(); }, { passive: false });
    lb.addEventListener('dblclick', () => { sc = sc > 1 ? 1 : 2.5; tx = ty = 0; apply(); });
    lb.addEventListener('click', (e) => { if (e.target === lb && sc === 1) lb.classList.remove('on'); });
  }
  lb.querySelector('img').src = src;
  lb._reset();
  lb.classList.add('on');
}

// derive a dark-mode variant for a colour (#rrggbb)
export function darkVariant(hex) {
  const n = parseInt(hex.slice(1), 16);
  let r = (n >> 16) / 255, g = ((n >> 8) & 255) / 255, b = (n & 255) / 255;
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
  let hh = 0, s = 0, l = (mx + mn) / 2;
  if (mx !== mn) {
    const d = mx - mn;
    s = l > .5 ? d / (2 - mx - mn) : d / (mx + mn);
    hh = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    hh /= 6;
  }
  l = Math.max(l, 0.72);
  const q = l < .5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q;
  const f = (t) => { t < 0 && (t += 1); t > 1 && (t -= 1); return t < 1 / 6 ? p + (q - p) * 6 * t : t < 1 / 2 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p; };
  const to = (x) => Math.round(x * 255).toString(16).padStart(2, '0');
  return '#' + to(f(hh + 1 / 3)) + to(f(hh)) + to(f(hh - 1 / 3));
}
