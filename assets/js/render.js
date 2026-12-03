// Renders structured content blocks into DOM for the reader.
import { icon } from './icons.js';

const pair = (p, a, b) => p ? `${a}:${p[0]};${b}:${p[1]};` : '';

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

export function renderBlock(b, ctx) {
  let el;
  switch (b.t) {
    case 'p': {
      el = document.createElement('p');
      el.className = 'b-p' + (b.a === 'c' ? ' al-c' : b.a === 'j' ? ' al-j' : '');
      el.innerHTML = b.h;
      if (b.bg) { el.classList.add('has-bg'); el.style.cssText += pair(b.bg, '--bgl', '--bgd'); }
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
      el.className = 'b-eq';
      el.innerHTML = b.h;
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
      break;
    }
    case 'svg': {
      el = document.createElement('figure');
      el.className = 'b-img b-svg' + (b.f ? ' flt' : '');
      el.style.setProperty('--w', (b.w || 520) + 'px');
      el.innerHTML = b.h;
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
      el.innerHTML = `<div class="note-tag">${icon('note')}<span>${b.title || 'تێبینی'}</span></div>`;
      kidsInto(el, b.kids, ctx);
      if (b.h) { const p = document.createElement('div'); p.className = 'b-p'; p.innerHTML = b.h; el.appendChild(p); }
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
      for (const r of b.rows) {
        const tr = document.createElement('tr');
        for (const c of r) {
          const td = document.createElement('td');
          if (c.cs) td.colSpan = c.cs;
          if (c.rs) td.rowSpan = c.rs;
          if (c.bg) { td.classList.add('has-bg'); td.style.cssText = pair(c.bg, '--bgl', '--bgd'); }
          kidsInto(td, c.kids, ctx);
          tr.appendChild(td);
        }
        tb.appendChild(tr);
      }
      t.appendChild(tb);
      el.appendChild(t);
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

export function toggleSol(el, force) {
  const open = force ?? !el.classList.contains('open');
  el.classList.toggle('open', open);
  el.querySelector(':scope > .sol-btn')?.setAttribute('aria-expanded', String(open));
  el.dispatchEvent(new CustomEvent('solchange', { bubbles: true }));
}
