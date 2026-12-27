import { renderBlocks, renderBlock } from '/physics-all/assets/js/render.js';
import { animFontsReady } from '/physics-all/assets/js/anim.js';
const q = new URLSearchParams(location.search);
const sec = q.get('sec') || 's1', grade = q.get('grade') || '10';
const THEME = {                                   // light colours (print well): [accent text, accent line, soft tint]; one family per grade
  '10': ['#2a74b8', '#4aa3df', '#e3f1fb'],
  '11': ['#1f8a5b', '#3dbb85', '#def4e9'],
};
const d = await (await fetch(`/export/data/${grade === '11' ? 'g11_' : ''}${sec}.json`)).json();
// pagemap (pagemap/pm<grade>.json): the first block of every page of the reference book carries `pg` (its page number there)
if (q.get('nopm') !== '1') {
  try {
    const r = await fetch(`/export/pagemap/pm${grade}.json`);
    if (r.ok) { const pm = await r.json(); const st = new Map(pm.starts.map((x) => [x.id, x.pg])); for (const b of d.blocks) if (st.has(b.id)) b.pg = st.get(b.id); }
  } catch (e) { /* no map: the old layout */ }
}
const th = q.get('pa') ? ['#' + q.get('pa'), '#' + q.get('pb'), '#' + q.get('ps')] : (THEME[grade] || THEME['10']);     // per-part colour family
const root = document.documentElement;
root.classList.add(`g${grade}-${sec}`);
root.style.setProperty('--hd-a', th[0]); root.style.setProperty('--hd-b', th[1]); root.style.setProperty('--hd-soft', th[2]);
root.style.setProperty('--hd-ink', th[0]); root.style.setProperty('--sec-a', th[0]); root.style.setProperty('--sec-b', th[1]);
const txt = (h) => (h || '').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').replace(/ـ+/g, '').trim();
const first = d.blocks[0];
const kick = first.t === 'box' ? txt(first.kids[0].h) : '';
const gname = grade === '11' ? 'پۆلی یازدەیەمی زانستی' : 'پۆلی دەیەمی زانستی';
await animFontsReady(); await document.fonts.ready;
const JL = new Set(await (await fetch('/export/media_jpg/list.json')).json());
const ctx = { still: true, scale: 2.4, loadImage: (img, m) => { img.src = JL.has(m) ? `/export/media_jpg/${m}.jpg` : `/build/out/media/${m}.webp`; } };
const doc = document.getElementById('doc');
doc.style.width = '181mm'; doc.style.margin = '0 auto';       // the print column (A4 minus the @page margins), so the screen layout measures like the printed page
if (q.get('z')) doc.style.zoom = q.get('z');          // overall text scale (keeps the page count under the limits)
const from = +(q.get('from') || 0), to = q.has('to') ? +q.get('to') : d.blocks.length;
const items = d.blocks.slice(from, to).map((b) => ({ b, el: renderBlock(b, ctx) })).filter((x) => x.el);
// pagemap: every block with `pg` begins a unit = one page of the reference book (pagemap_apply.py); a unit is fitted to ONE page below
{ let u = -1; for (const x of items) { if (x.b.pg !== undefined) u++; x.u = Math.max(u, 0); x.el.dataset.u = x.u; } }
const els = items.map((x) => x.el);
for (const e of els) doc.appendChild(e);
for (const x of items) { if (x.b.pb && !items.some((y) => y.b.pg !== undefined)) x.el.classList.add('pbk'); if (x.b.keep) x.el.classList.add('kt'); }      // layout flags (layout11.py): new page before / keep together
// Sarchia Jihad (his book font) is used when the font file is there: body 14 pt, headings 16 pt
try { const r = await fetch('/export/fonts/SarchiaJihad.ttf', { method: 'HEAD' }); if (r.ok) { root.classList.add('sj'); await document.fonts.load('14px "S Jihad"'); } } catch (e) { /* font file not supplied yet */ }
if (q.get('sj') === '1') root.classList.add('sj');            // layout test with another font
markUnits(doc);
doc.querySelectorAll('.b-sol').forEach((s) => s.classList.add('open'));
// the title box of the part and the lesson headings begin a new page
if (els[0] && from === 0) els[0].classList.add('sec-title');
await document.fonts.ready;
document.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; i.decoding = 'sync'; });
await Promise.all([...document.images].map((i) => i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; })));
await new Promise((r) => setTimeout(r, 600));
document.querySelectorAll('.b-sol').forEach((s) => { if (s.offsetHeight < 300) s.classList.add('keep'); });
flow(items);
const UNITS = fitUnits(items);
window.UNITS = UNITS;
// invisible markers (found again in the PDF text) tell build_pdf.py on which page every lesson begins
[...document.querySelectorAll('.b-h.lv1')].forEach((h, i) => h.insertAdjacentHTML('afterbegin', `<span class="mk">zqL${from + i}zq</span>`));
window.READY = 1;

// his book: units (kg, m, N, J/kg.degC ...) stand upright, only the letters of quantities are slanted (same rule as make_docx.py mark_units)
function markUnits(root) {
  const U1 = new Set('m s g N J W K C A V T Ω'.split(' '));
  const UM = new Set('kg cm mm km mg ms mol Pa Hz eV cal kW MJ kJ mL nm μm µm ml cd min rad Wb Bq Gy kPa atm kN μF mF μC mC nC pF μs ns kV mV mA μA kΩ MΩ mT μT μg ng dm pm fm kHz MHz GHz kWh'.split(' '));
  const LINKS = new Set([...'°℃·⋅∙./']);
  const tx = (e) => (e.textContent || '').trim();
  const isU = (x) => U1.has(x) || UM.has(x);
  const unitTree = (e) => { const mis = [...e.querySelectorAll('mi')]; return mis.length > 0 && !e.querySelector('mn') && mis.every((x) => isU(tx(x))); };
  const unwrap = (e) => { while (e && e.localName === 'mrow' && e.children.length === 1) e = e.firstElementChild; return e; };
  const chainOf = (parent, chain) => {
    const kids = [...parent.children];
    let i = 0;
    while (i < kids.length) {
      const k = kids[i], t = k.localName; let step = 1;
      if (t === 'mn') chain = true;
      else if (t === 'mspace') { /* keeps the chain */ }
      else if (t === 'mo') chain = chain && (LINKS.has(tx(k)) || tx(k) === '');
      else if (t === 'mi') {
        const x = tx(k); let done = false;
        if (chain) for (const L of [3, 2]) {                 // k g -> kg, P a -> Pa, H z -> Hz (the units are stored letter by letter)
          const seq = kids.slice(i, i + L);
          if (seq.length === L && seq.every((c) => c.localName === 'mi' && tx(c).length === 1) && UM.has(seq.map(tx).join(''))) { seq.forEach((c) => c.setAttribute('mathvariant', 'normal')); step = L; done = true; break; }
        }
        if (!done) {
          const nx = kids[i + 1];
          const lone = U1.has(x) && !(nx && nx.localName === 'mi' && !isU(tx(nx)));
          if (chain && (lone || UM.has(x))) k.setAttribute('mathvariant', 'normal'); else chain = false;
        }
      } else if (t === 'msup' || t === 'msub' || t === 'msubsup') {
        const base = unwrap(k.firstElementChild);
        if (!base) chain = false;
        else if (base.localName === 'mi' && chain && isU(tx(base))) base.setAttribute('mathvariant', 'normal');
        else if (base.localName === 'mn' || (base.localName === 'mrow' && base.querySelector(':scope > mn'))) chain = true;
        else chain = false;
      } else if (t === 'mfrac') {
        if (chain && unitTree(k)) k.querySelectorAll('mi').forEach((x) => x.setAttribute('mathvariant', 'normal')); else chain = false;
      } else if (t === 'mrow') chain = chainOf(k, chain);
      else chain = false;
      i += step;
    }
    return chain;
  };
  root.querySelectorAll('math').forEach((m) => chainOf(m, false));
}

// ------------------------------------------------------------------------------------------------ layout logic
// 1. a small picture stands to the LEFT of the text it belongs to (the text on the right); a big picture takes the whole width
// 2. a question with its picture and its answer box is never cut between two pages: it moves as one piece to the next page
function flow(items) {
  const FIG = new Set(['img', 'svg', 'anim']);
  const small = (b) => FIG.has(b.t) && b.w > 0 && (b.w <= 400 || (b.f && b.w <= 450));
  const T = (b) => (b.h || '').replace(/<[^>]+>/g, ' ').replace(/&[a-z#0-9]+;/gi, ' ').replace(/\s+/g, ' ').trim();
  const STRONG = /^[\s\u200f\u200e]*(?:[\d\u0660-\u0669]+\s*[-\u2013\u2212.)\/]|[\d\u0660-\u0669]+\s|\u067e[\d\u0660-\u0669]*\s*\/|\u0646\u0645\u0648\u0648\u0646\u06d5|\u0695\u0627\u0647\u06ce\u0646\u0627\u0646)/;
  const docW = doc.clientWidth;
  // ---- 1. picture rows
  const nodes = [];
  const used = new Set();
  for (let i = 0; i < items.length; i++) {
    if (used.has(i)) continue;
    const it = items[i];
    const fig = it.b;
    if (it.b.t === 'seq' && it.b.side) {              // a picture to the left of the text blocks that follow it in the same group
      const ks = [...it.el.children], f0 = it.b.kids[0];
      const row = document.createElement('div'); row.className = 'frow';
      const tx = document.createElement('div'); tx.className = 'ftxt';
      const fg = document.createElement('div'); fg.className = 'ffig';
      fg.style.width = Math.round(Math.min((f0.w || 300) * 0.75, docW * (it.b.side > 0 && it.b.side < 1 ? it.b.side : 0.44))) + 'px';
      it.el.parentNode.insertBefore(row, it.el);
      row.appendChild(tx); row.appendChild(fg);
      fg.appendChild(ks[0]); ks.slice(1).forEach((k) => tx.appendChild(k));
      it.el.remove();
      nodes.push({ el: row, b: { t: 'row', h: T(it.b.kids[1] || {}) }, u: it.u });
      continue;
    }
    if (!small(fig)) { nodes.push({ el: it.el, b: it.b, u: it.u }); continue; }
    const nx = items[i + 1] && items[i + 1].u === it.u ? items[i + 1] : null, pv = items[i - 1] && items[i - 1].u === it.u ? items[i - 1] : null;
    let members = null, figFirst = true;
    if (nx && nx.b.t === 'p' && T(nx.b)) members = [i + 1];
    else if (pv && pv.b.t === 'p' && T(pv.b) && !used.has(i - 1) && nodes.length && nodes[nodes.length - 1].el === pv.el) { members = [i - 1]; figFirst = false; }
    if (!members) { nodes.push({ el: it.el, b: it.b, u: it.u }); continue; }
    const row = document.createElement('div'); row.className = 'frow';
    const tx = document.createElement('div'); tx.className = 'ftxt';
    const fg = document.createElement('div'); fg.className = 'ffig';
    fg.style.width = Math.round(Math.min(fig.w * 0.75, docW * 0.44)) + 'px';
    it.el.parentNode.insertBefore(row, figFirst ? it.el : pv.el);
    row.appendChild(tx); row.appendChild(fg);
    let first = null;
    if (figFirst) {
      fg.appendChild(it.el);
      const hf = fg.offsetHeight;
      let k = i + 1, cnt = 0;
      while (items[k] && items[k].u === it.u && items[k].b.t === 'p' && T(items[k].b) && cnt < 4) {
        if (cnt > 0 && (STRONG.test(T(items[k].b)) || tx.offsetHeight >= hf - 6)) break;
        tx.appendChild(items[k].el); if (cnt === 0) first = T(items[k].b); used.add(k); k++; cnt++;
      }
    } else {
      nodes.pop(); tx.appendChild(pv.el); first = T(pv.b); fg.appendChild(it.el);
    }
    nodes.push({ el: row, b: { t: 'row', h: first || '' }, u: it.u });
  }
  // ---- 2. a question unit = the question (and its picture) + its answer box
  const ATT = new Set(['p', 'eq', 'img', 'svg', 'anim', 'tbl', 'row']);
  for (let k = 0; k < nodes.length; k++) {
    if (nodes[k].b.t !== 'sol') continue;
    let start = k, strong = false;
    for (let j = k - 1; j >= 0 && k - j <= 7; j--) {
      if (!ATT.has(nodes[j].b.t) || nodes[j].inUnit || nodes[j].u !== nodes[k].u) break;
      start = j;
      if (nodes[j].b.t === 'p' || nodes[j].b.t === 'row') { if (STRONG.test(T(nodes[j].b))) { strong = true; break; } }
    }
    if (!strong && k - start > 4) start = k - 2;
    if (start === k) continue;
    const u = document.createElement('div'); u.className = 'qunit';
    nodes[start].el.parentNode.insertBefore(u, nodes[start].el);
    for (let j = start; j <= k; j++) { u.appendChild(nodes[j].el); nodes[j].inUnit = true; }
  }
  // ---- 3. a short paragraph is never cut between two pages
  doc.querySelectorAll('.b-p').forEach((p) => { if (p.offsetHeight < 230) p.classList.add('nb'); });
}

// ------------------------------------------------------------------------------------------------ one unit = one page
// every unit (the blocks between two `pg` marks) is wrapped, begins a new page, and is scaled with CSS zoom until it fits the page's text area
function fitUnits(items) {
  if (!items.some((x) => x.b.pg !== undefined)) return [];
  const HMAX = 262.3 * 96 / 25.4 - 18;                       // text area of the A4 page (17.5 + 17.2 mm margins) in CSS px, minus a little reserve
  const ZMIN = 0.42;
  const unitOf = (el) => { if (el.dataset && el.dataset.u !== undefined) return +el.dataset.u; const c = el.querySelector('[data-u]'); return c ? +c.dataset.u : null; };
  const groups = [];
  for (const el of [...doc.children]) {
    if (el.classList.contains('mk')) continue;
    const u = unitOf(el);
    if (u === null) { if (groups.length) groups[groups.length - 1].els.push(el); continue; }
    if (!groups.length || groups[groups.length - 1].u !== u) groups.push({ u, els: [] });
    groups[groups.length - 1].els.push(el);
  }
  const pgOf = {}; for (const x of items) if (x.b.pg !== undefined) pgOf[x.u] = x.b.pg;
  const out = [];
  groups.forEach((g, gi) => {
    const w = document.createElement('div'); w.className = 'pgu'; if (gi) w.classList.add('pgu-n');
    g.els[0].parentNode.insertBefore(w, g.els[0]);
    for (const e of g.els) w.appendChild(e);
    const fit = () => {
      w.style.zoom = 1;
      const h = w.getBoundingClientRect().height;
      if (h <= HMAX) return { z: 1, h };
      let lo = ZMIN, hi = 1;
      for (let i = 0; i < 10; i++) { const m = (lo + hi) / 2; w.style.zoom = m; if (w.getBoundingClientRect().height <= HMAX) lo = m; else hi = m; }
      w.style.zoom = lo;
      return { z: lo, h };
    };
    // his rule: the text stays at 14 pt.  First tighter spacing, then smaller pictures (down to 50 %), and only if that is still not enough the text shrinks a little
    let r = fit(), fz = 1;
    if (r.z < 1) {
      w.classList.add('tight');
      r = fit();
      if (r.z < 1) {
        w.classList.add('figs');
        for (const f of [0.9, 0.8, 0.7, 0.6, 0.5]) {
          w.style.setProperty('--fz', f); fz = f;
          r = fit();
          if (r.z >= 1) break;
        }
      }
    }
    const h = r.h, z = r.z;
    const h2 = w.getBoundingClientRect().height;
    out.push({ pg: pgOf[g.u] === undefined ? null : pgOf[g.u], u: g.u, z: Math.round(z * 1000) / 1000, fz, tight: w.classList.contains('tight'), h0: Math.round(h), h: Math.round(h2), ok: h2 <= HMAX + 10 });
  });
  return out;
}
