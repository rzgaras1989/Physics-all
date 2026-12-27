// Renders structured content blocks into DOM for the reader.
import { icon } from './icons.js';
import { mountAnim } from './anim.js';

const pair = (p, a, b) => p ? `${a}:${p[0]};${b}:${p[1]};` : '';

// ---- tables and equations always fit the page width (like a printed PDF page): if the content is wider
// than the page, the type is shrunk step by step instead of making the box scroll sideways.
// math blocks keep their own box at the container width while the formula inside can be wider, so the real
// width is measured from the elements inside the formula
function contentW(box) {
  let l = Infinity, r = -Infinity;
  for (const m of box.querySelectorAll('math *')) {
    const q = m.getBoundingClientRect();
    if (q.width) { if (q.left < l) l = q.left; if (q.right > r) r = q.right; }
  }
  return r > l ? r - l : 0;
}
function over(box) { return box.scrollWidth > box.clientWidth + 0.5 || contentW(box) > box.clientWidth + 0.5; }
// smallest allowed type size (as a fraction of the box's size): 62% like a printed page, less when the reader chose
// a big font, so that nothing is ever cut off or needs sideways scrolling; never below ~9.5px
export function floorOf(el) {
  const px = parseFloat(getComputedStyle(el).fontSize) || 16;
  return Math.min(0.62, Math.max(0.3, 9.5 / px));
}
// a formula or word that is wider than its table cell must not stick out of the cell: the cell (column) gets the width
// it needs; if the whole table is then too wide, the type shrinks (fitTable)
export function fixCells(table) {
  const cells = [...table.querySelectorAll('td,th')];
  for (const td of cells) td.style.minWidth = '';
  for (let pass = 0; pass < 3; pass++) {
    let changed = false;
    for (const td of cells) {
      const c = td.getBoundingClientRect();
      if (!c.width) continue;
      let need = 0;
      for (const m of td.querySelectorAll('math *,svg,img')) {       // a formula's own box is as wide as the cell; its parts can stick out
        const r = m.getBoundingClientRect();
        if (r.width) need = Math.max(need, c.left - r.left, r.right - c.right);
      }
      const tw = td.ownerDocument.createTreeWalker(td, 4);
      for (let n = tw.nextNode(); n; n = tw.nextNode()) {
        if (!n.data.trim() || n.parentElement.closest('math')) continue;
        const rg = td.ownerDocument.createRange();
        rg.selectNodeContents(n);
        for (const r of rg.getClientRects()) if (r.width) need = Math.max(need, c.left - r.left, r.right - c.right);
      }
      if (need > 1) { td.style.minWidth = Math.ceil(c.width + need + 2) + 'px'; changed = true; }
    }
    if (!changed) break;
  }
}
export function fitTable(box, t, min) { fitOne(box, t, min, () => fixCells(t)); }
export function fitOne(box, target, min, fix) {
  target.style.fontSize = '';
  if (fix) fix();
  if (!box.clientWidth || !over(box)) return;
  if (box.classList.contains('b-eq') && !box.classList.contains('given') && contentW(box) > box.clientWidth / 0.8) {
    // too long to just shrink: break the calculation chain before each = / arrow
    for (const m of [...box.querySelectorAll('math')]) if (m.getBoundingClientRect().width && m.scrollWidth) breakMath(m, 'rel');
    if (!over(box)) return;
  }
  const cw = contentW(box);
  let f = cw > box.clientWidth ? Math.max(min, Math.min(0.96, (box.clientWidth / cw) * 0.98)) : 0.94;
  for (; f >= min - 0.001; f -= 0.03) {
    target.style.fontSize = f.toFixed(2) + 'em';
    if (fix) fix();
    if (!over(box)) return;
  }
  // still too wide at the smallest size: break the formula into lines wherever it is allowed
  if (box.classList.contains('b-eq') && (box._brk || 0) < 3) {
    box._brk = (box._brk || 0) + 1;
    let any = false;
    for (const m of [...box.querySelectorAll('math')]) if (breakMath(m, 'rel') || breakMath(m, 'gap') || breakMath(m, 'op') || breakMath(m, 'grp')) any = true;
    if (any) fitOne(box, target, min);
  }
}
// long formulas are one big formula that cannot wrap; break them into pieces so the line wraps like normal
// text (left-to-right inside, pieces stay in order). "gap": at wide gaps / commas (given data lines);
// "rel": before each = or arrow (long calculation chains).
const SEP = /^[,،;؛]$/;
// the "given data" lines (known values) used to sit in a pink box; now they are plain green writing
const GIVEN_BG = new Set(['#f2dbdb', '#e5b8b7']);
export const isGivenBg = (bg) => !!bg && GIVEN_BG.has(String(bg[0]).toLowerCase());
const isGivenBadge = (s) => { const m = /--bl:\s*(#[0-9a-f]{6})/i.exec(s.getAttribute('style') || ''); return !!m && GIVEN_BG.has(m[1].toLowerCase()); };
const REL = /^[=⟹⇒⟶→≈≅≃≡≠≤≥<>⟺⇔]$/;
const OP = /^[=⟹⇒⟶→≈≅≃≡≠≤≥<>⟺⇔+−]$/;   // last resort: also before + and −
function breakMath(m, mode) {
  if (m.children.length < (mode === 'gap' ? 10 : mode === 'grp' ? 2 : 6)) return false;
  const kids = [...m.children];
  const groups = [[]];
  const cut = (i) => { while (kids[i + 1]?.localName === 'mspace') i++; if (i < kids.length - 1) groups.push([]); return i; };
  for (let i = 0; i < kids.length; i++) {
    const c = kids[i];
    const last = groups[groups.length - 1];
    if (mode === 'grp') {                                   // last resort: "(…)(…)" pieces one under the other
      const f = c.localName === 'mrow' ? c.firstElementChild : null;
      if (f && f.localName === 'mo' && f.textContent.trim() === '(' && last.length) groups.push([]);
      groups[groups.length - 1].push(c);
      continue;
    }
    if (mode === 'rel' || mode === 'op') {
      if (c.localName === 'mo' && (mode === 'op' ? OP : REL).test(c.textContent.trim()) && last.length > 1) groups.push([]);
      groups[groups.length - 1].push(c);
      continue;
    }
    if (c.localName === 'mspace') {
      const w = parseFloat(c.getAttribute('width')) || 0;
      const prev = last[last.length - 1];
      if (last.length && (w >= 1 || ((prev?.localName === 'mo' || prev?.localName === 'mtext') && SEP.test(prev.textContent.trim())))) { i = cut(i); continue; }
    }
    last.push(c);
    if ((c.localName === 'mo' || c.localName === 'mtext') && SEP.test(c.textContent.trim()) && kids[i + 1]?.localName !== 'mspace' && i < kids.length - 1) groups.push([]);
  }
  const parts = groups.filter((g) => g.length);
  if (parts.length < 2) return false;
  const wrap = document.createElement('span');
  wrap.className = 'mrun';
  wrap.dir = 'ltr';
  parts.forEach((g, gi) => {
    const mm = m.cloneNode(false);
    mm.removeAttribute('display');
    g.forEach((c) => mm.appendChild(c));
    if (gi) {
      wrap.appendChild(document.createTextNode(' '));
      if (mode === 'gap') { const gp = document.createElement('span'); gp.className = 'gap'; wrap.appendChild(gp); }   // the pieces stay clearly apart
    }
    wrap.appendChild(mm);
  });
  m.replaceWith(wrap);
  return true;
}
function splitMath(root, block) {
  // stray "&" alignment marks from the source documents are not part of the maths
  for (const o of root.querySelectorAll('math mo')) if (o.textContent.trim() === '&') o.remove();
  for (const m of root.querySelectorAll('math')) {
    // a one-cell table around a formula is only there for centering: use the formula itself so it can be broken
    const t = m.children.length === 1 && m.firstElementChild.localName === 'mtable' ? m.firstElementChild : null;
    if (t && t.children.length === 1 && t.firstElementChild.children.length === 1) {
      const cell = t.firstElementChild.firstElementChild;
      const row = cell.children.length === 1 && cell.firstElementChild.localName === 'mrow' ? cell.firstElementChild : cell;
      m.replaceChildren(...row.children);
    }
    // an aligned block of lines (every row has one cell): one formula per line, each can wrap / shrink on its own
    const t2 = m.children.length === 1 && m.firstElementChild.localName === 'mtable' ? m.firstElementChild : null;
    if (t2 && t2.children.length > 1 && [...t2.children].every((r) => r.localName === 'mtr' && r.children.length === 1)) {
      const lines = [...t2.children].map((r) => {
        const cell = r.firstElementChild;
        const row = cell.children.length === 1 && cell.firstElementChild.localName === 'mrow' ? cell.firstElementChild : cell;
        const mm = m.cloneNode(false);
        mm.replaceChildren(...row.children);
        return mm;
      });
      m.replaceWith(...lines);
      for (const mm of lines) breakMath(mm, 'gap');
      continue;
    }
    if (block !== undefined && (m.getAttribute('display') === 'block') !== !!block) continue;
    breakMath(m, 'gap');
  }
}
// the "given data" line of a solution (R₁ = 4.0 Ω ، R₂ = 8.0 Ω ، …) is ONE row: the whole row shrinks until it fits the width
function fitGivens(p) {
  p.style.fontSize = ''; p.style.whiteSpace = '';
  for (const m of p.querySelectorAll('math')) m.style.fontSize = '';
  const avail = p.clientWidth;
  if (!avail) return true;
  p.style.whiteSpace = 'nowrap';
  const w = p.scrollWidth;
  if (w > avail + 0.5) {
    const f = Math.max(0.5, (avail / w) * 0.985);
    p.style.fontSize = f.toFixed(3) + 'em';
    if (p.scrollWidth > p.clientWidth + 1.5) { p.style.fontSize = ''; p.style.whiteSpace = ''; return false; }   // cannot fit even at the smallest size: wrap as text
  }
  return true;
}
export function fitInline(p, min) {
  if (p.querySelectorAll('.bdg.given').length >= 2 && fitGivens(p)) return;
  const ms = [...p.querySelectorAll('math')];
  ms.forEach((m) => { m.style.fontSize = ''; });
  const avail = p.clientWidth;
  if (!avail) return;
  let again = false;
  // padding / margin of the badges and spans around a formula also use up the line
  const around = (m) => {
    let x = 0;
    for (let e = m.parentElement; e && e !== p; e = e.parentElement) {
      const c = getComputedStyle(e);
      if (c.display === 'inline' || c.display === 'inline-block') x += parseFloat(c.paddingLeft) + parseFloat(c.paddingRight) + parseFloat(c.marginLeft) + parseFloat(c.marginRight) + parseFloat(c.borderLeftWidth) + parseFloat(c.borderRightWidth);
    }
    return x || 0;
  };
  ms.forEach((m) => {
    // the box of a long inline formula can be clamped to the line while its content runs past the end: measure the content too
    const w = m.getAttribute('display') === 'block' ? contentW(m) : Math.max(m.getBoundingClientRect().width, contentW(m));
    const ar = around(m), room = avail - ar - (ar ? 10 : 0);
    if (w <= room + 0.5) return;
    const k = (room / w) * 0.97;
    // too long to shrink to a readable size: break it into pieces so it wraps like text
    if (k < min && (breakMath(m, 'gap') || breakMath(m, 'rel') || breakMath(m, 'op') || breakMath(m, 'grp'))) { again = true; return; }
    m.style.fontSize = (1.04 * Math.max(min, k)).toFixed(3) + 'em';
  });
  if (again) fitInline(p, min);
}
function prepText(el) {
  for (const b of el.querySelectorAll('.bdg')) if (isGivenBadge(b)) b.classList.add('given');
  splitMath(el);
  if (el.querySelector('math')) fitRO?.observe(el);
}
const fitRO = typeof ResizeObserver === 'function' ? new ResizeObserver((ents) => {
  const seen = new Set();
  for (const e of ents) {
    const box = e.target.closest('.b-tw,.b-eq,.b-p');
    if (!box || seen.has(box)) continue;
    seen.add(box);
    if (box.classList.contains('b-tw')) { const t = box.firstElementChild; if (t) fitTable(box, t, floorOf(box)); }
    else if (box.classList.contains('b-eq')) fitOne(box, box, floorOf(box));
    else fitInline(box, floorOf(box));
  }
}) : null;
function watchFit(box, inner) {
  fitRO?.observe(box);
  if (inner) fitRO?.observe(inner);
  const m = box.querySelector('math');   // the formula itself changes size when the maths font arrives
  if (m) for (const c of m.children) fitRO?.observe(c);
}
const refitAll = () => {
  document.querySelectorAll('.b-tw').forEach((b) => { const t = b.firstElementChild; if (t) fitTable(b, t, floorOf(b)); });
  document.querySelectorAll('.b-eq').forEach((b) => fitOne(b, b, floorOf(b)));
  document.querySelectorAll('.b-p').forEach((b) => { if (b.querySelector('math')) fitInline(b, floorOf(b)); });
};
document.fonts?.ready.then(refitAll);
document.fonts?.addEventListener?.('loadingdone', () => setTimeout(refitAll, 50));
let refitQ = 0;
window.addEventListener('pa-settings', () => {
  cancelAnimationFrame(refitQ);
  refitQ = requestAnimationFrame(refitAll);
});

export function renderBlocks(blocks, ctx, out = []) {
  for (const b of blocks) {
    const el = renderBlock(b, ctx);
    if (el) out.push(el);
  }
  return out;
}

function kidsInto(el, kids, ctx) {
  for (const k of renderBlocks(kids || [], ctx)) el.appendChild(k);
  return el;
}

// a small tag on a picture that exists in two versions (the original picture and the redrawn SVG)
function verChip(el, ver, live, photo) {
  el.classList.add(ver === 'old' ? 'vold' : 'vnew');
  const c = document.createElement('span');
  c.className = 'vchip';
  c.textContent = ver === 'old' ? 'وێنەی کۆن' : live ? 'وێنەی نوێ · ئەنیمەیشن' : photo ? 'وێنەی نوێ · باشترکراو' : 'وێنەی نوێ (SVG)';
  el.appendChild(c);
}

const HEAD_ROW = { 's2-0198': 0 };      // tables whose first row is a header although the old table had no colours
export function renderBlock(b, ctx) {
  let el;
  switch (b.t) {
    case 'p': {
      el = document.createElement('p');
      el.className = 'b-p' + (b.a === 'c' ? ' al-c' : b.a === 'j' ? ' al-j' : '') + (b.cls ? ' ' + b.cls : '');
      el.innerHTML = b.h;
      prepText(el);
      if (isGivenBg(b.bg)) el.classList.add('given');
      else if (b.bg) { el.classList.add('has-bg'); el.style.cssText += pair(b.bg, '--bgl', '--bgd'); }
      break;
    }
    case 'h': {
      const lv = Math.min(3, Math.max(1, b.lv || 2));
      el = document.createElement('h' + (lv + 1));
      el.className = 'b-h lv' + lv;
      el.innerHTML = `<span class="h-in">${b.h}</span>`;
      break;
    }
    case 'eq': {
      el = document.createElement('div');
      el.className = 'b-eq' + (isGivenBg(b.bg) ? ' given' : '');
      el.innerHTML = b.h;
      splitMath(el, true);
      watchFit(el);
      break;
    }
    case 'img': {
      el = document.createElement('figure');
      el.className = 'b-img' + (b.f ? ' flt' : '');
      const w = b.w || 300;
      el.style.setProperty('--w', w + 'px');
      const img = document.createElement('img');
      img.alt = b.alt || '';
      img.decoding = 'async';
      img.loading = 'lazy';
      if (b.hh && b.w) img.style.aspectRatio = `${b.w} / ${b.hh}`;
      img.dataset.m = b.m;
      el.appendChild(img);
      if (b.cap) { const fc = document.createElement('figcaption'); fc.innerHTML = b.cap; el.appendChild(fc); }
      ctx.loadImage?.(img, b.m);
      if (b.ver) verChip(el, b.ver, false, true);
      break;
    }
    case 'anim': {
      el = document.createElement('figure');
      el.className = 'b-img b-anim';
      el.style.setProperty('--w', (b.w || 300) + 'px');
      mountAnim(el, b, ctx);
      if (b.ver) verChip(el, b.ver, true);
      break;
    }
    case 'svg': {
      el = document.createElement('figure');
      el.className = 'b-img b-svg' + (b.f ? ' flt' : '');
      el.style.setProperty('--w', (b.w || 520) + 'px');
      el.innerHTML = b.h;
      if (b.ver) verChip(el, b.ver);
      break;
    }
    case 'box': {
      el = document.createElement('div');
      const callout = /Callout/i.test(b.shape || '');
      el.className = 'b-box' + (callout ? ' callout' : '') + (b.shape === 'roundRect' ? ' rounded' : '') + (b.bg ? ' has-bg' : '') + (b.bd ? ' has-bd' : '') + (b.ink ? ' ink' : '');
      el.style.cssText += pair(b.bg, '--bgl', '--bgd') + pair(b.bd, '--bdl', '--bdd');
      kidsInto(el, b.kids, ctx);
      break;
    }
    case 'note': {
      el = document.createElement('div');
      el.className = 'b-box note-box';
      el.innerHTML = b.title === '' ? '' : `<div class="note-tag">${icon('note')}<span>${b.title || 'تێبینی'}</span></div>`;
      kidsInto(el, b.kids, ctx);
      if (b.h) { const p = document.createElement('div'); p.className = 'b-p'; p.innerHTML = b.h; prepText(p); el.appendChild(p); }
      break;
    }
    case 'grp': {
      el = document.createElement('div');
      el.className = 'b-grp' + (b.cls ? ' ' + b.cls : '');
      kidsInto(el, b.kids, ctx);
      break;
    }
    case 'tbl': {
      el = document.createElement('div');
      el.className = 'b-tw';
      const t = document.createElement('table');
      t.className = 'b-tbl';
      const tb = document.createElement('tbody');
      // the table is rebuilt in one design: a title bar, a header row, a first column of labels and quiet stripes; the colours
      // of the old Word tables (every cell in another colour) are not used
      const ncol = Math.max(1, ...b.rows.map((r) => r.reduce((a, c) => a + (c.cs || 1), 0)));
      const colored = (r) => r.filter((c) => c.bg).length * 2 >= r.length;
      const bar = (r) => r.length === 1 && (r[0].cs || 1) >= Math.max(2, ncol);
      let head = -1, zi = 0;
      b.rows.forEach((r, i) => {
        if (head < 0 && i <= 1 && !bar(r) && (colored(r) || HEAD_ROW[b.id] === i) && b.rows.length > 1) head = i;
      });
      b.rows.forEach((r, i) => {
        const tr = document.createElement('tr');
        const kind = i === 0 && bar(r) ? 't-title' : bar(r) ? 't-sub' : i === head ? 't-head' : '';
        if (kind) tr.className = kind; else if (zi++ % 2) tr.className = 'z';
        r.forEach((c, j) => {
          const td = document.createElement('td');
          if (c.cs) td.colSpan = c.cs;
          if (c.rs) td.rowSpan = c.rs;
          kidsInto(td, c.kids, ctx);
          const txt = td.textContent.trim();
          if (kind || (txt.length <= 30 && !td.querySelector('.b-sol,.b-box,figure,ul,ol'))) td.classList.add('tc');
          if (!kind && j === 0 && c.bg && r.length > 1) td.classList.add('fc');
          tr.appendChild(td);
        });
        tb.appendChild(tr);
      });
      t.appendChild(tb);
      el.appendChild(t);
      watchFit(el, t);
      break;
    }
    case 'sol': {
      el = document.createElement('div');
      el.className = 'b-sol kind-' + (b.kind || 'sol');
      const btn = document.createElement('button');
      btn.className = 'sol-btn';
      btn.type = 'button';
      const label = b.label || (b.kind === 'ans' ? 'وەڵام' : 'شیکار');
      btn.innerHTML = `${icon(b.kind === 'ans' ? 'bulb' : 'calc')}<span>${label}</span>${icon('chev', 'chev')}`;
      btn.setAttribute('aria-expanded', 'false');
      const body = document.createElement('div');
      body.className = 'sol-body';
      const inner = document.createElement('div');
      inner.className = 'sol-in';
      kidsInto(inner, b.kids, ctx);
      body.appendChild(inner);
      el.append(btn, body);
      btn.addEventListener('click', () => toggleSol(el));
      break;
    }
    case 'hr': {
      el = document.createElement('hr');
      el.className = 'b-hr';
      break;
    }
    case 'seq': {
      el = document.createElement('div');
      el.className = 'b-seq';
      kidsInto(el, b.kids, ctx);
      break;
    }
    case 'diagram': return null;
    default: return null;
  }
  if (b.id) el.dataset.id = b.id;
  el.classList.add('blk');
  if (b._new) { el.classList.add('ed-new'); el.dataset.edit = b._edit; }
  if (b._rep) el.dataset.rep = b._rep;
  if (b._hidden) { el.classList.add('ed-hidden'); el.dataset.hid = b._hidden; }
  return el;
}

// ---- solution toggle: opening shows the solution block by block (like it is being written out)
const revealTimers = new WeakMap();

function stopReveal(el, finish) {
  const t = revealTimers.get(el);
  if (t) { clearTimeout(t.id); t.off?.(); revealTimers.delete(el); }
  el.classList.remove('revealing');
  const inner = el.querySelector(':scope > .sol-body > .sol-in');
  if (inner) for (const k of inner.children) { k.classList.remove('rv-wait'); if (!finish) k.classList.remove('rv-in'); }
}

function scroller(el) {
  for (let n = el.parentElement; n; n = n.parentElement) {
    const o = getComputedStyle(n).overflowY;
    if ((o === 'auto' || o === 'scroll') && n.scrollHeight > n.clientHeight) return n;
  }
  return null;
}

function delayFor(k) {
  const len = (k.textContent || '').length;
  const base = k.matches('.b-eq,.b-img,.b-svg,.b-tw') ? 650 : 450;
  return Math.min(1400, base + len * 7);
}

function reveal(el) {
  const inner = el.querySelector(':scope > .sol-body > .sol-in');
  const kids = inner ? [...inner.children] : [];
  if (kids.length < 2) { stopReveal(el, true); return; }
  const sc = scroller(el);
  let stopScroll = false;
  const halt = () => { stopScroll = true; };
  sc?.addEventListener('touchstart', halt, { passive: true });
  sc?.addEventListener('wheel', halt, { passive: true });
  const off = () => { sc?.removeEventListener('touchstart', halt); sc?.removeEventListener('wheel', halt); };
  // total time is capped so a long solution never feels slow
  let delays = kids.map(delayFor);
  const sum = delays.reduce((a, b) => a + b, 0);
  const k = sum > 9000 ? 9000 / sum : 1;
  delays = delays.map((d) => d * k);
  kids.forEach((x, i) => { x.classList.remove('rv-in'); if (i) x.classList.add('rv-wait'); });
  kids[0].classList.add('rv-in');
  el.classList.add('revealing');
  let i = 1;
  const state = { id: 0, off };
  revealTimers.set(el, state);
  const step = () => {
    if (i >= kids.length) { stopReveal(el, true); return; }
    const x = kids[i];
    x.classList.remove('rv-wait');
    x.classList.add('rv-in');
    if (sc && !stopScroll) {
      const r = x.getBoundingClientRect(), sr = sc.getBoundingClientRect();
      const limit = sr.bottom - 110;
      if (r.bottom > limit) sc.scrollBy({ top: Math.min(r.bottom - limit, r.height + 40), behavior: 'smooth' });
    }
    state.id = setTimeout(step, delays[i]);
    i++;
  };
  state.id = setTimeout(step, delays[0]);
}

export function toggleSol(el, force, opts = {}) {
  const open = force ?? !el.classList.contains('open');
  const was = el.classList.contains('open');
  stopReveal(el, false);
  el.classList.toggle('open', open);
  el.querySelector(':scope > .sol-btn')?.setAttribute('aria-expanded', String(open));
  if (open && !was && !opts.instant) reveal(el);
  el.dispatchEvent(new CustomEvent('solchange', { bubbles: true }));
}
