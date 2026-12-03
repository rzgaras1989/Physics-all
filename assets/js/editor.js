// Admin content editor: insert / replace / hide blocks anywhere, rich text, equations (MathLive), images.
import { icon } from './icons.js';
import { rpc } from './api.js';
import { $, $$, h, esc, modal, toast, confirmBox, compressImage, darkVariant } from './ui.js';
import { session, fetchEdits, BASE } from './store.js';
import { GRADE_NAMES } from './art.js';

const A = (fn, args = {}) => rpc(fn, { p_token: session.get().token, ...args });
const MATHNS = 'http://www.w3.org/1998/Math/MathML';
const PALETTE = ['#ff0000', '#0070c0', '#00b050', '#7030a0', '#e36c09', '#c00000', '#1f497d', '#000000'];

// ---------------------------------------------------------------- edit mode on the reader
let api = null, bound = false, selected = null;
export function toggleEdit(readerApi, force) {
  api = readerApi;
  const on = force ?? !document.body.classList.contains('editing');
  document.body.classList.toggle('editing', on);
  const el = api.el();
  $('[data-a=edit]', el)?.classList.toggle('on', on);
  if (on) {
    if (!bound) bind();
    decorate(api);
    toast('دۆخی دەستکاری: دەستت لەسەر هەر بەشێک دابنێ بۆ ئامرازەکان', 3500);
  } else {
    $$('.ed-tools, .ed-add-top, .ed-add-end', el).forEach((x) => x.remove());
  }
}

export function decorate(readerApi) {
  api = readerApi;
  const el = api.el();
  const paper = $('.paper', el);
  $$('.ed-tools, .ed-add-top, .ed-add-end', paper).forEach((x) => x.remove());
  const top = h(`<button class="btn sm soft ed-add-top" data-k="addtop">${icon('plus')} زیادکردن لە سەرەتای بەش</button>`);
  paper.prepend(top);
  const end = h(`<button class="btn sm soft ed-add-top ed-add-end" data-k="addend">${icon('plus')} زیادکردن لە کۆتایی بەش</button>`);
  paper.appendChild(end);
  for (const b of $$('.blk', paper)) {
    const id = b.dataset.id;
    if (!id) continue;
    const isNew = !!b.dataset.edit, hid = b.dataset.hid, rep = b.dataset.rep;
    const nested = !!b.parentElement.closest('.blk');
    const t = h(`<div class="ed-tools">
      <button data-k="add" title="زیادکردن لە دوای ئەمە">${icon('plus')}</button>
      ${hid ? '' : `<button data-k="edit" title="دەستکاری">${icon('edit')}</button>`}
      ${isNew ? `<button class="del" data-k="remove" title="سڕینەوە">${icon('trash')}</button>`
        : hid ? `<button data-k="show" title="پیشاندانەوە">${icon('eye')}</button>`
        : `<button class="del" data-k="hide" title="شاردنەوە لە قوتابیان">${icon('eyeoff')}</button>`}
      ${rep ? `<button data-k="revert" title="گەڕاندنەوە بۆ دەقی ڕەسەن">${icon('reset')}</button>` : ''}
      ${nested ? `<button data-k="parent" title="هەڵبژاردنی چوارچێوەی دەرەوە">${icon('up')}</button>` : ''}
    </div>`);
    b.prepend(t);
  }
}

function bind() {
  bound = true;
  const paper = $('.paper', api.el());
  paper.addEventListener('click', async (e) => {
    if (!document.body.classList.contains('editing')) return;
    const btn = e.target.closest('[data-k]');
    if (btn && (btn.closest('.ed-tools') || btn.classList.contains('ed-add-top'))) {
      e.preventDefault(); e.stopPropagation();
      const blk = btn.closest('.blk');
      const k = btn.dataset.k;
      try { await action(k, blk); } catch (ex) { console.error(ex); toast('هەڵە ڕوویدا: ' + (ex.message || '')); }
      return;
    }
    if (e.target.closest('.sol-btn')) return;
    const blk = e.target.closest('.blk');
    if (blk) select(blk);
  }, true);
}
function select(blk) {
  if (selected) $(':scope > .ed-tools', selected)?.classList.remove('show');
  selected = blk;
  $(':scope > .ed-tools', blk)?.classList.add('show');
}

function findBlock(blocks, id) {
  for (const b of blocks || []) {
    if (b.id === id) return b;
    const k = findBlock(b.kids, id);
    if (k) return k;
    if (b.rows) for (const r of b.rows) for (const c of r) { const x = findBlock(c.kids, id); if (x) return x; }
  }
  return null;
}

async function save(op, target, block, editId) {
  await A('pa_admin_edit', { p_section: api.id, p_op: op, p_target: target, p_data: block ? { block } : {}, p_id: editId || null });
  await fetchEdits(true);
  await api.rerender();
  api.rebuildReveal();
}

async function action(k, blk) {
  const id = blk?.dataset.id;
  if (k === 'parent') { const p = blk.parentElement.closest('.blk'); if (p) select(p); return; }
  if (k === 'addtop') return insertDialog('^');
  if (k === 'addend') {
    const tops = [...$('.paper', api.el()).children].filter((x) => x.classList.contains('blk'));
    return insertDialog(tops.length ? tops[tops.length - 1].dataset.id : '^');
  }
  if (k === 'add') return insertDialog(id);
  if (k === 'hide') {
    if (!(await confirmBox('ئەم بەشە لە قوتابیان بشاردرێتەوە؟ (دەتوانیت دواتر بیگەڕێنیتەوە)', { ok: 'شاردنەوە' }))) return;
    await save('del', id, null); toast('شاردرایەوە'); return;
  }
  if (k === 'show') { await A('pa_admin_edit_delete', { p_id: +blk.dataset.hid }); await fetchEdits(true); await api.rerender(); return; }
  if (k === 'revert') {
    if (!(await confirmBox('دەقی ڕەسەن بگەڕێندرێتەوە؟', { ok: 'گەڕاندنەوە' }))) return;
    await A('pa_admin_edit_delete', { p_id: +blk.dataset.rep }); await fetchEdits(true); await api.rerender(); return;
  }
  if (k === 'remove') {
    if (!(await confirmBox('ئەم بەشە زیادکراوە بسڕدرێتەوە؟', { ok: 'سڕینەوە', danger: true }))) return;
    await A('pa_admin_edit_delete', { p_id: +blk.dataset.edit }); await fetchEdits(true); await api.rerender(); return;
  }
  if (k === 'edit') {
    const b = findBlock(api.blocks, id);
    if (!b) return;
    const editId = blk.dataset.edit ? +blk.dataset.edit : null;
    const nb = await blockDialog(b.t === 'note' ? 'note' : b.t, b, editId ? 'دەستکاریی بەشی زیادکراو' : 'دەستکاری');
    if (!nb) return;
    if (editId) await save('ins', null, nb, editId);
    else await save('rep', id, nb);
    toast('پاشەکەوت کرا ✓');
  }
}

// ---------------------------------------------------------------- insert dialog
const TYPES = [
  ['p', 'text', 'دەق'], ['h', 'heading', 'سەردێڕ'], ['qa', 'question', 'پرسیار و شیکار'],
  ['note', 'note', 'تێبینی'], ['box', 'box', 'چوارچێوەی ڕەنگاوڕەنگ'], ['img', 'image', 'وێنە'],
  ['eq', 'sigma', 'هاوکێشە'], ['hr', 'minus', 'هێڵی جیاکەرەوە'],
];
async function insertDialog(target) {
  const body = h(`<div><p class="muted" style="margin:0 0 4px">چی زیاد دەکەیت؟</p><div class="types">${TYPES.map(([k, ic, l]) => `<button data-t="${k}">${icon(ic)}<span>${l}</span></button>`).join('')}</div></div>`);
  const m = modal({ title: 'زیادکردن', body });
  body.addEventListener('click', async (e) => {
    const t = e.target.closest('[data-t]')?.dataset.t;
    if (!t) return;
    m.close();
    const nb = t === 'hr' ? { t: 'hr' } : await blockDialog(t, null, 'زیادکردنی ' + TYPES.find((x) => x[0] === t)[2]);
    if (!nb) return;
    await save('ins', target, nb);
    toast('زیاد کرا ✓');
  });
}

// ---------------------------------------------------------------- block forms
function blockDialog(type, b, title) {
  return new Promise((resolve) => {
    let done = false;
    const form = h('<form class="bform"></form>');
    const m = modal({ title, body: form, wide: true, onClose: () => { if (!done) resolve(null); } });
    const finish = (v) => { done = true; resolve(v); m.close(); };
    const footer = () => {
      const f = h(`<div class="row" style="justify-content:flex-end;margin-top:12px"><button type="button" class="btn ghost sm cancel">پاشگەزبوونەوە</button><button class="btn sm">${icon('check')} پاشەکەوتکردن</button></div>`);
      $('.cancel', f).onclick = () => m.close();
      form.appendChild(f);
    };
    let getter;
    if (type === 'p') {
      const r = rte(b?.h || '');
      const al = segCtl([['', 'ئاسایی'], ['c', 'ناوەڕاست'], ['j', 'ڕێکخراو']], b?.a || '');
      form.append(r.el, labeled('ڕیزبەندی', al.el));
      getter = async () => { const html = r.html(); return html.trim() ? { t: 'p', h: html, ...(al.val() ? { a: al.val() } : {}) } : null; };
      setTimeout(r.focus, 300);
    } else if (type === 'h') {
      const r = rte(b?.h || '', { mini: true });
      const lv = segCtl([['1', 'گەورە'], ['2', 'مامناوەند'], ['3', 'بچووک']], String(b?.lv || 2));
      form.append(r.el, labeled('ئاستی سەردێڕ', lv.el));
      getter = async () => { const html = r.html(); return html.trim() ? { t: 'h', lv: +lv.val(), h: html } : null; };
      setTimeout(r.focus, 300);
    } else if (type === 'qa') {
      const q = rte(''), s = rte('');
      const kind = segCtl([['sol', 'شیکار'], ['ans', 'وەڵام']], 'sol');
      const img = imagePicker(null);
      form.append(labeledBlock('پرسیار', q.el), labeled('جۆری دوگمە', kind.el), labeledBlock('شیکار / وەڵام (تەنها دوای داگرتنی دوگمە دەردەکەوێت)', s.el), labeledBlock('وێنە بۆ شیکار (ئارەزوومەندانە)', img.el));
      getter = async () => {
        const qh = q.html(), sh = s.html();
        if (!qh.trim() && !sh.trim()) return null;
        const solKids = [];
        if (sh.trim()) solKids.push({ t: 'p', h: sh });
        const im = await img.block();
        if (im) solKids.push(im);
        const kids = [];
        if (qh.trim()) kids.push({ t: 'p', h: qh });
        if (solKids.length) kids.push({ t: 'sol', kind: kind.val(), label: kind.val() === 'ans' ? 'وەڵام' : 'شیکار', kids: solKids.map((x, i) => ({ ...x, id: 'q' + Date.now() + i })) });
        return { t: 'seq', kids: kids.map((x, i) => ({ ...x, id: x.id || 'k' + Date.now() + i })) };
      };
      setTimeout(q.focus, 300);
    } else if (type === 'sol') {
      const kind = segCtl([['sol', 'شیکار'], ['ans', 'وەڵام']], b?.kind || 'sol');
      const lab = h(`<input class="inp" value="${esc(b?.label || '')}" placeholder="نووسینی سەر دوگمە">`);
      const s = rte('');
      form.append(labeled('جۆر', kind.el), labeledBlock('نووسینی دوگمە', lab), labeledBlock('زیادکردنی دەق بۆ کۆتایی ئەم شیکارە (ئارەزوومەندانە)', s.el));
      getter = async () => {
        const extra = s.html().trim();
        const kids = [...(b?.kids || [])];
        if (extra) kids.push({ t: 'p', h: extra, id: 'x' + Date.now() });
        return { t: 'sol', kind: kind.val(), label: lab.value.trim() || (kind.val() === 'ans' ? 'وەڵام' : 'شیکار'), kids };
      };
    } else if (type === 'note' || type === 'box') {
      const existing = b ? (b.kids || []).filter((k) => k.t === 'p').map((k) => k.h).join('<br>') + (b.h || '') : '';
      const r = rte(existing);
      const tt = h(`<input class="inp" value="${esc(b?.title || 'تێبینی')}">`);
      const col = segCtl([['#fff2cc', '🟨'], ['#dbeef4', '🟦'], ['#e2f0d9', '🟩'], ['#fde9d9', '🟥'], ['#ede7f6', '🟪']], (b?.bg?.[0]) || '#fff2cc');
      if (type === 'note') form.append(labeledBlock('سەردێڕی تێبینی', tt), labeledBlock('دەقی تێبینی', r.el));
      else form.append(labeledBlock('دەق', r.el), labeled('ڕەنگ', col.el));
      if (b && (b.kids || []).some((k) => k.t !== 'p')) form.append(h('<p class="muted" style="font-size:.85em">وێنە و هاوکێشەکانی ناو ئەم چوارچێوەیە وەک خۆیان دەمێننەوە؛ بۆ گۆڕینیان، ئامرازی ✏️ی سەر هەر یەکێکیان بەکاربهێنە.</p>'));
      getter = async () => {
        const html = r.html();
        if (!html.trim()) return null;
        const others = (b?.kids || []).filter((k) => k.t !== 'p');
        const kids = [{ t: 'p', h: html, id: 'n' + Date.now() }, ...others];
        if (type === 'note') return { t: 'note', title: tt.value.trim() || 'تێبینی', kids };
        const c = col.val();
        return { t: 'box', shape: 'roundRect', bg: [c, darkBg(c)], bd: [shade(c), shade(c)], kids };
      };
      setTimeout(r.focus, 300);
    } else if (type === 'img') {
      const img = imagePicker(b);
      form.append(img.el);
      getter = () => img.block();
    } else if (type === 'eq') {
      const box = h('<div><p class="muted" style="margin:0 0 6px">هاوکێشەکە بنووسە (کیبۆردی بیرکاری لە مۆبایلدا خۆی دەردەکەوێت):</p><div class="mf-host"></div><div class="eq-prev b-eq"></div></div>');
      form.append(box);
      if (b?.h) $('.eq-prev', box).innerHTML = '<small class="muted">ئێستا:</small> ' + b.h;
      let mf = null;
      mathField().then((f) => { mf = f; $('.mf-host', box).appendChild(f); setTimeout(() => f.focus(), 300); });
      getter = async () => {
        if (!mf || !mf.value.trim()) return b ? null : null;
        return { t: 'eq', h: await latexToMathML(mf.value, true), tex: mf.value };
      };
    } else {
      form.append(h('<p class="muted">ئەم جۆرە بەشە ڕاستەوخۆ دەستکاری ناکرێت؛ دەتوانیت بیشاریتەوە و بەشێکی نوێ لە جێگەیدا زیاد بکەیت.</p>'));
      getter = async () => null;
    }
    footer();
    form.onsubmit = async (e) => {
      e.preventDefault();
      const btn = form.querySelector('button:not([type=button])');
      btn.disabled = true; btn.style.opacity = '.6';
      try {
        const v = await getter();
        if (!v) { toast('هیچ شتێک نەنووسراوە'); btn.disabled = false; btn.style.opacity = ''; return; }
        finish(v);
      } catch (ex) { console.error(ex); toast('هەڵە: ' + (ex.message || '')); btn.disabled = false; btn.style.opacity = ''; }
    };
  });
}
function labeled(text, ctl) { const f = h(`<div class="set-row"><div class="lbl">${esc(text)}</div></div>`); f.appendChild(ctl); return f; }
function labeledBlock(text, ctl) { const f = h(`<div class="field"><label>${esc(text)}</label></div>`); f.appendChild(ctl); return f; }
function segCtl(opts, val) {
  const el = h(`<div class="seg">${opts.map(([v, l]) => `<button type="button" data-v="${v}" class="${v === val ? 'on' : ''}">${l}</button>`).join('')}</div>`);
  el.onclick = (e) => { const b = e.target.closest('button'); if (b) $$('button', el).forEach((x) => x.classList.toggle('on', x === b)); };
  return { el, val: () => $('.on', el)?.dataset.v ?? val };
}
function shade(hex) {
  const n = parseInt(hex.slice(1), 16);
  const f = (x) => Math.round(x * 0.62).toString(16).padStart(2, '0');
  return '#' + f(n >> 16) + f((n >> 8) & 255) + f(n & 255);
}
function darkBg(hex) {
  const n = parseInt(hex.slice(1), 16);
  const f = (x) => Math.round(x * 0.22 + 8).toString(16).padStart(2, '0');
  return '#' + f(n >> 16) + f((n >> 8) & 255) + f(n & 255);
}

// ---------------------------------------------------------------- image picker
function imagePicker(b) {
  const el = h(`<div class="imgpick">
    <label class="btn soft sm">${icon('image')} هەڵبژاردنی وێنە<input type="file" accept="image/*" hidden></label>
    <div class="ip-prev"></div>
    <div class="set-row"><div class="lbl">پانی<small>بە پیکسڵ</small></div><input type="range" class="w" min="120" max="900" step="10" value="${b?.w || 420}"><b class="wv" dir="ltr">${b?.w || 420}</b></div>
    <div class="set-row"><div class="lbl">لە تەنیشت دەقەوە<small>وێنەکە لە لای چەپ و دەقەکە لە دەوریدا</small></div><button type="button" class="switch ${b?.f ? 'on' : ''}"></button></div>
  </div>`);
  let pending = null;
  const prev = $('.ip-prev', el), w = $('.w', el), sw = $('.switch', el);
  if (b?.m) { const im = document.createElement('img'); prev.appendChild(im); import('./store.js').then((s) => s.loadImage(im, b.m)); }
  w.oninput = () => { $('.wv', el).textContent = w.value; prev.style.maxWidth = w.value + 'px'; };
  sw.onclick = () => sw.classList.toggle('on');
  $('input[type=file]', el).onchange = async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    pending = await compressImage(f, 1600, 0.86);
    prev.innerHTML = `<img src="${pending.url}" alt="">`;
    if (!b) { w.value = Math.min(pending.w, 520); w.oninput(); }
  };
  return {
    el,
    async block() {
      let m = b?.m, ww = b?.w, hh = b?.hh;
      if (pending) {
        const id = await A('pa_admin_media_put', { p_kind: 'content', p_mime: pending.mime, p_data: pending.b64, p_code: null });
        m = 'db:' + id; ww = pending.w; hh = pending.h;
      }
      if (!m) return null;
      const width = +w.value;
      return { t: 'img', m, w: width, hh: Math.round(width * (hh || 1) / (ww || 1)), ...(sw.classList.contains('on') ? { f: 1 } : {}) };
    },
  };
}

// ---------------------------------------------------------------- rich text editor
function rte(html, { mini = false } = {}) {
  const el = h(`<div class="rte-wrap"><div class="rte-bar">
    <button type="button" data-c="bold" title="ئەستوور">${icon('bold')}</button>
    <button type="button" data-c="underline" title="هێڵ بەژێردا"><u style="font-weight:900">U</u></button>
    ${mini ? '' : `<button type="button" data-c="superscript" title="توان" dir="ltr">x<sup>2</sup></button><button type="button" data-c="subscript" title="ژێرنووس" dir="ltr">x<sub>2</sub></button>`}
    ${PALETTE.map((c) => `<button type="button" class="sw" data-color="${c}" style="background:${c}" title="ڕەنگ"></button>`).join('')}
    <button type="button" data-c="hl" title="نیشانەکردن بە زەرد">${icon('marker')}</button>
    <button type="button" data-c="math" title="هاوکێشەی بیرکاری">${icon('sigma')}</button>
    <button type="button" data-c="clear" title="لابردنی شێواز">${icon('reset')}</button>
  </div><div class="rte b-p" contenteditable="true" dir="rtl"></div></div>`);
  const ed = $('.rte', el);
  ed.innerHTML = html;
  let saved = null;
  const keep = () => { const s = getSelection(); if (s.rangeCount && ed.contains(s.anchorNode)) saved = s.getRangeAt(0).cloneRange(); };
  const restore = () => { ed.focus(); if (saved) { const s = getSelection(); s.removeAllRanges(); s.addRange(saved); } };
  ed.addEventListener('keyup', keep); ed.addEventListener('mouseup', keep); ed.addEventListener('input', keep);
  document.addEventListener('selectionchange', keep);
  $('.rte-bar', el).addEventListener('mousedown', (e) => { if (e.target.closest('button')) e.preventDefault(); });
  $('.rte-bar', el).addEventListener('click', async (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    restore();
    document.execCommand('styleWithCSS', false, true);
    if (b.dataset.color) document.execCommand('foreColor', false, b.dataset.color);
    const c = b.dataset.c;
    if (c === 'hl') document.execCommand('hiliteColor', false, '#fff26a');
    else if (c === 'clear') document.execCommand('removeFormat');
    else if (c === 'math') {
      const mml = await mathDialog();
      if (mml) { restore(); document.execCommand('insertHTML', false, mml + ' '); }
    } else if (c) document.execCommand(c);
    keep();
  });
  ed.addEventListener('paste', (e) => {
    e.preventDefault();
    const t = e.clipboardData.getData('text/plain');
    document.execCommand('insertText', false, t);
  });
  return { el, html: () => clean(ed.innerHTML), focus: () => ed.focus() };
}

const OK_TAGS = new Set(['b', 'strong', 'i', 'em', 'u', 'sup', 'sub', 'span', 'mark', 'br', 'small']);
const OK_STYLE = ['--cl', '--cd', '--bl', '--bd', '--tl', '--td', 'font-size'];
function rgbHex(c) {
  const m = c.match(/\d+/g);
  if (!m) return c.startsWith('#') ? c : '#000000';
  return '#' + m.slice(0, 3).map((x) => (+x).toString(16).padStart(2, '0')).join('');
}
export function clean(html) {
  const t = document.createElement('template');
  t.innerHTML = html;
  const walk = (n) => {
    for (const c of [...n.childNodes]) {
      if (c.nodeType === 3) continue;
      if (c.nodeType !== 1) { c.remove(); continue; }
      if (c.namespaceURI === MATHNS) { scrubMath(c); continue; }
      walk(c);
      let tag = c.tagName.toLowerCase();
      if (tag === 'div' || tag === 'p') { c.after(document.createElement('br')); c.replaceWith(...c.childNodes); continue; }
      if (tag === 'font') {
        const s = document.createElement('span');
        if (c.getAttribute('color')) s.style.color = c.getAttribute('color');
        s.append(...c.childNodes); c.replaceWith(s); continue;
      }
      if (!OK_TAGS.has(tag)) { c.replaceWith(...c.childNodes); continue; }
      const st = c.style;
      const color = st.color, bg = st.backgroundColor, fw = st.fontWeight;
      const keepStyle = OK_STYLE.map((p) => [p, st.getPropertyValue(p)]).filter(([, v]) => v);
      const cls = [...c.classList].filter((x) => ['c', 'bdg', 'lt', 'gap', 'hl', 'mb'].includes(x));
      for (const a of [...c.attributes]) c.removeAttribute(a.name);
      cls.forEach((x) => c.classList.add(x));
      keepStyle.forEach(([p, v]) => c.style.setProperty(p, v));
      if (color) { const hx = rgbHex(color); c.classList.add('c'); c.style.setProperty('--cl', hx); c.style.setProperty('--cd', darkVariant(hx)); }
      if (fw && (+fw >= 600 || fw === 'bold')) { const b = document.createElement('b'); b.append(...c.childNodes); c.appendChild(b); }
      if (bg && bg !== 'transparent' && !c.classList.contains('bdg')) {
        const mk = document.createElement('mark'); mk.className = 'hl'; mk.append(...c.childNodes); c.appendChild(mk);
      }
      if (tag === 'span' && !c.attributes.length) c.replaceWith(...c.childNodes);
    }
  };
  walk(t.content);
  let out = t.innerHTML.replace(/(<br>\s*)+$/, '').replace(/^\s*(<br>\s*)+/, '');
  return out.replace(/&nbsp;/g, ' ').trim();
}
function scrubMath(el) {
  for (const a of [...el.attributes]) if (/^on/i.test(a.name) || /javascript:/i.test(a.value)) el.removeAttribute(a.name);
  for (const k of el.children) scrubMath(k);
}

// ---------------------------------------------------------------- MathLive
let ML = null;
async function mathlive() {
  if (ML) return ML;
  ML = await import(BASE + 'vendor/mathlive/mathlive.min.mjs');
  try {
    ML.MathfieldElement.fontsDirectory = BASE + 'vendor/mathlive/fonts';
    ML.MathfieldElement.soundsDirectory = null;
  } catch {}
  return ML;
}
async function mathField(latex = '') {
  const M = await mathlive();
  const mf = new M.MathfieldElement();
  mf.value = latex;
  mf.setAttribute('math-virtual-keyboard-policy', 'auto');
  mf.smartFence = true;
  return mf;
}
async function latexToMathML(latex, display) {
  const M = await mathlive();
  const inner = M.convertLatexToMathMl(latex);
  return `<math xmlns="${MATHNS}"${display ? ' display="block"' : ''}>${inner}</math>`;
}
function mathDialog() {
  return new Promise(async (resolve) => {
    let done = false;
    const body = h(`<div><div class="mf-host"></div>
      <p class="muted" style="font-size:.85em;line-height:1.8">نموونە: <span dir="ltr">F = m a</span> · بۆ کەرت <b dir="ltr">/</b> · بۆ توان <b dir="ltr">^</b> · بۆ ژێرنووس <b dir="ltr">_</b></p>
      <div class="row" style="justify-content:flex-end"><button class="btn sm ok">${icon('check')} دانان</button></div></div>`);
    const m = modal({ title: 'هاوکێشە', body, onClose: () => { if (!done) resolve(null); } });
    const mf = await mathField();
    $('.mf-host', body).appendChild(mf);
    setTimeout(() => mf.focus(), 300);
    $('.ok', body).onclick = async () => { done = true; const v = mf.value.trim(); resolve(v ? await latexToMathML(v, false) : null); m.close(); };
  });
}

// ---------------------------------------------------------------- sections (chapters)
export async function saveSection(s) {
  const r = await A('pa_admin_section_save', {
    p_id: s.id || '', p_grade: +s.grade || 10, p_num: s.num || '', p_title: s.title || '', p_ord: +s.ord || 100, p_hidden: !!s.hidden,
  });
  await fetchEdits(true);
  return r;
}
export function editSection(s, done) {
  return new Promise((resolve) => {
    const body = h(`<form>
      <div class="field"><label>ناونیشانی بەش</label><input class="inp t" value="${esc(s.title || '')}" placeholder="بۆ نموونە: جووڵە و هێز"></div>
      <div class="row"><div class="field" style="flex:1"><label>ژمارەی بەش</label><input class="inp n" dir="ltr" value="${esc(s.num || '')}" placeholder="1"></div>
      <div class="field" style="flex:1"><label>ڕیزبەندی</label><input class="inp o" type="number" dir="ltr" value="${s.ord ?? 100}"></div></div>
      <div class="field"><label>پۆل</label><div class="seg g">${[10, 11, 12].map((g) => `<button type="button" data-v="${g}" class="${(s.grade || 10) === g ? 'on' : ''}">${GRADE_NAMES[g]}</button>`).join('')}</div></div>
      <div class="set-row"><div class="lbl">شاردنەوە لە قوتابیان</div><button type="button" class="switch hd ${s.hidden ? 'on' : ''}"></button></div>
      <button class="btn" style="width:100%;margin-top:10px">${icon('check')} پاشەکەوتکردن</button></form>`);
    const m = modal({ title: s.id ? 'دەستکاریی بەش' : 'بەشی نوێ', body, onClose: () => resolve() });
    $('.g', body).onclick = (e) => { const b = e.target.closest('button'); if (b) $$('.g button', body).forEach((x) => x.classList.toggle('on', x === b)); };
    $('.hd', body).onclick = (e) => e.currentTarget.classList.toggle('on');
    body.onsubmit = async (e) => {
      e.preventDefault();
      const title = $('.t', body).value.trim();
      if (!title) { toast('ناونیشان بنووسە'); return; }
      try {
        await saveSection({ id: s.id, title, num: $('.n', body).value.trim(), ord: +$('.o', body).value || 100, grade: +$('.g .on', body).dataset.v, hidden: $('.hd', body).classList.contains('on') });
        toast('پاشەکەوت کرا ✓');
        m.close();
        done?.();
      } catch { toast('هەڵە ڕوویدا'); }
    };
  });
}
