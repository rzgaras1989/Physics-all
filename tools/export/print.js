import { renderBlocks, renderBlock } from '/physics-all/assets/js/render.js';
import { animFontsReady } from '/physics-all/assets/js/anim.js';
const q = new URLSearchParams(location.search);
const sec = q.get('sec') || 's1', grade = q.get('grade') || '10';
const THEME = {                                   // light colours (print well): [accent text, accent line, soft tint]; one family per grade
  '10': ['#2a74b8', '#4aa3df', '#e3f1fb'],
  '11': ['#1f8a5b', '#3dbb85', '#def4e9'],
};
const d = await (await fetch(`/export/data/${grade === '11' ? 'g11_' : ''}${sec}.json`)).json();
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
if (q.get('z')) doc.style.zoom = q.get('z');          // overall text scale (keeps the page count under the limits)
const from = +(q.get('from') || 0), to = q.has('to') ? +q.get('to') : d.blocks.length;
const items = d.blocks.slice(from, to).map((b) => ({ b, el: renderBlock(b, ctx) })).filter((x) => x.el);
const els = items.map((x) => x.el);
for (const e of els) doc.appendChild(e);
for (const x of items) { if (x.b.pb) x.el.classList.add('pbk'); if (x.b.keep) x.el.classList.add('kt'); }      // layout flags (layout11.py): new page before / keep together
// Sarchia Jihad (his book font) is used when the font file is there: body 13 pt, headings 15 pt
try { const r = await fetch('/export/fonts/SarchiaJihad.ttf', { method: 'HEAD' }); if (r.ok) { root.classList.add('sj'); await document.fonts.load('13px "S Jihad"'); } } catch (e) { /* font file not supplied yet */ }
if (q.get('sj') === '1') root.classList.add('sj');            // layout test with another font
doc.querySelectorAll('.b-sol').forEach((s) => s.classList.add('open'));
// the title box of the part and the lesson headings begin a new page
if (els[0] && from === 0) els[0].classList.add('sec-title');
await document.fonts.ready;
document.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; i.decoding = 'sync'; });
await Promise.all([...document.images].map((i) => i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; })));
await new Promise((r) => setTimeout(r, 600));
document.querySelectorAll('.b-sol').forEach((s) => { if (s.offsetHeight < 300) s.classList.add('keep'); });
flow(items);
// invisible markers (found again in the PDF text) tell build_pdf.py on which page every lesson begins
[...document.querySelectorAll('.b-h.lv1')].forEach((h, i) => h.insertAdjacentHTML('afterbegin', `<span class="mk">zqL${from + i}zq</span>`));
window.READY = 1;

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
      nodes.push({ el: row, b: { t: 'row', h: T(it.b.kids[1] || {}) } });
      continue;
    }
    if (!small(fig)) { nodes.push({ el: it.el, b: it.b }); continue; }
    const nx = items[i + 1], pv = items[i - 1];
    let members = null, figFirst = true;
    if (nx && nx.b.t === 'p' && T(nx.b)) members = [i + 1];
    else if (pv && pv.b.t === 'p' && T(pv.b) && !used.has(i - 1) && nodes.length && nodes[nodes.length - 1].el === pv.el) { members = [i - 1]; figFirst = false; }
    if (!members) { nodes.push({ el: it.el, b: it.b }); continue; }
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
      while (items[k] && items[k].b.t === 'p' && T(items[k].b) && cnt < 4) {
        if (cnt > 0 && (STRONG.test(T(items[k].b)) || tx.offsetHeight >= hf - 6)) break;
        tx.appendChild(items[k].el); if (cnt === 0) first = T(items[k].b); used.add(k); k++; cnt++;
      }
    } else {
      nodes.pop(); tx.appendChild(pv.el); first = T(pv.b); fg.appendChild(it.el);
    }
    nodes.push({ el: row, b: { t: 'row', h: first || '' } });
  }
  // ---- 2. a question unit = the question (and its picture) + its answer box
  const ATT = new Set(['p', 'eq', 'img', 'svg', 'anim', 'tbl', 'row']);
  for (let k = 0; k < nodes.length; k++) {
    if (nodes[k].b.t !== 'sol') continue;
    let start = k, strong = false;
    for (let j = k - 1; j >= 0 && k - j <= 7; j--) {
      if (!ATT.has(nodes[j].b.t) || nodes[j].inUnit) break;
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
