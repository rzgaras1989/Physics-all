// تەختەی شیکار — reader integration (teacher only): pick a block range, one tap «تەختە» per question.
import { icon } from './icons.js';
import { $, $$, h, toast } from './ui.js';
import { getFont, setFont, fontChips } from './shikar-fonts.js';

function css() {
  if (document.getElementById('sk-css')) return;
  document.head.appendChild(Object.assign(document.createElement('link'), { id: 'sk-css', rel: 'stylesheet', href: new URL('../css/shikar.css', import.meta.url).href }));
}

const isQ = (b) => b?.t === 'p' && /class="bdg"/.test(b.h || '');
const MAX_AUTO = 60;

// question block -> [first, last] : the question itself and everything up to the next question / heading
export function autoRange(blocks, qi) {
  let end = qi;
  for (let i = qi + 1; i < blocks.length && i <= qi + MAX_AUTO; i++) {
    const b = blocks[i];
    if (b.t === 'h' || isQ(b)) break;
    if (b.t !== 'hr') end = i;
  }
  return [qi, end];
}

// heading -> [heading, last block of its topic] (up to the next heading of the same or a higher level)
export function topicRange(blocks, hi) {
  const lv = blocks[hi].lv || 2;
  let end = hi;
  for (let i = hi + 1; i < blocks.length; i++) {
    const b = blocks[i];
    if (b.t === 'h' && (b.lv || 2) <= lv) break;
    if (b.t !== 'hr') end = i;
  }
  return [hi, end];
}
// the topic that block i belongs to: nearest heading above it
function topicOf(blocks, i) {
  for (let k = i; k >= 0; k--) if (blocks[k].t === 'h') return topicRange(blocks, k);
  const nh = blocks.findIndex((b, k) => k > i && b.t === 'h');
  return [0, nh < 0 ? blocks.length - 1 : nh - 1];
}

let st = null;   // pick mode state

const paperOf = (api) => $('.paper', api.el());
const blkEl = (api, id) => paperOf(api).querySelector(`:scope > .blk[data-id="${CSS.escape(id)}"]`);
const preview = (api, b) => {
  const el = blkEl(api, b.id);
  let t = '';
  if (el) {
    const c = el.cloneNode(true);
    c.querySelectorAll('.ed-tools,.sk-q,.sol-btn,math,svg,img').forEach((x) => x.remove());
    t = c.textContent;
  }
  t = t.replace(/\s+/g, ' ').trim();
  return (t.length > 34 ? t.slice(0, 34) + '…' : t) || ({ eq: 'هاوکێشە', img: 'وێنە', svg: 'وێنە', sol: 'شیکار', tbl: 'خشتە' }[b.t] || b.t);
};

function paint() {
  const { api, a, b } = st;
  const blocks = api.blocks;
  $$('.blk.sk-sel, .blk.sk-first, .blk.sk-last', paperOf(api)).forEach((x) => x.classList.remove('sk-sel', 'sk-first', 'sk-last'));
  for (let i = a; i <= b; i++) {
    const el = blkEl(api, blocks[i].id);
    if (!el) continue;
    el.classList.add('sk-sel');
    if (i === a) el.classList.add('sk-first');
    if (i === b) el.classList.add('sk-last');
  }
  const bar = st.bar;
  $('.spb-n', bar).textContent = (b - a + 1) + ' بلۆک';
  $('.spb-a', bar).textContent = preview(api, blocks[a]);
  $('.spb-b', bar).textContent = preview(api, blocks[b]);
  $('[data-k="a-"]', bar).disabled = a <= 0;
  $('[data-k="b+"]', bar).disabled = b >= blocks.length - 1;
}

function pick(idx) {
  if (st.a == null) { st.a = st.b = idx; }
  else if (idx < st.a) st.a = idx;
  else if (idx > st.b) st.b = idx;
  else if (idx - st.a <= st.b - idx) st.a = idx;
  else st.b = idx;
  paint();
}

export function startPick(api, range) {
  css();
  stopPick();
  const blocks = api.blocks || [];
  if (!blocks.length) { toast('ئەم بەشە بەتاڵە'); return; }
  const bar = h(`<div class="sk-pickbar" dir="rtl">
    <div class="spb-top"><b class="spb-n">دیاری بکە</b><small>پەنجە لەسەر بلۆکێک دابنێ بۆ سنوورەکان</small></div>
    <div class="spb-r"><span>لە</span><em class="spb-a">—</em><button data-k="a-" aria-label="یەک بلۆک بەرەو سەرەوە">${icon('up')}</button><button data-k="a+" aria-label="یەک بلۆک بەرەو خوارەوە">${icon('down')}</button></div>
    <div class="spb-r"><span>تا</span><em class="spb-b">—</em><button data-k="b-" aria-label="یەک بلۆک بەرەو سەرەوە">${icon('up')}</button><button data-k="b+" aria-label="یەک بلۆک بەرەو خوارەوە">${icon('down')}</button></div>
    <div class="spb-q"><button data-q="topic">ئەم بابەتە</button><button data-q="end">تا کۆتایی</button><button data-q="all">هەموو بەشەکە</button></div>
    <div class="spb-f" hidden>${fontChips(getFont())}</div>
    <div class="spb-act"><button class="btn sm ghost spb-fb" aria-label="فۆنت">Aa فۆنت</button><button class="btn sm ghost spb-x">هەڵوەشاندنەوە</button><button class="btn sm spb-go">${icon('pen')} دروستکردنی تەختە</button></div>
  </div>`);
  api.el().appendChild(bar);
  st = { api, bar, a: null, b: null };
  document.body.classList.add('sk-picking');

  const bounds = (i) => Math.max(0, Math.min(blocks.length - 1, i));
  bar.addEventListener('click', (e) => {
    const fc = e.target.closest('.fchip');
    if (fc) { setFont(fc.dataset.font); $$('.fchip', bar).forEach((o) => o.classList.toggle('on', o === fc)); return; }
    const qk = e.target.closest('[data-q]')?.dataset.q;
    if (qk) {
      if (qk === 'all') { st.a = 0; st.b = blocks.length - 1; }
      else if (st.a == null) { toast('سەرەتا بلۆکێک هەڵبژێرە', 3000); return; }
      else if (qk === 'topic') { const [x, y] = topicOf(blocks, st.a); st.a = x; st.b = y; }
      else if (qk === 'end') st.b = blocks.length - 1;
      paint();
      blkEl(api, blocks[st.a].id)?.scrollIntoView({ block: 'start', behavior: 'smooth' });
      return;
    }
    const k = e.target.closest('[data-k]')?.dataset.k;
    if (!k || st.a == null) return;
    if (k === 'a-') st.a = bounds(st.a - 1);
    else if (k === 'a+') st.a = Math.min(st.b, st.a + 1);
    else if (k === 'b-') st.b = Math.max(st.a, st.b - 1);
    else if (k === 'b+') st.b = bounds(st.b + 1);
    paint();
    blkEl(api, blocks[k[0] === 'a' ? st.a : st.b].id)?.scrollIntoView({ block: 'center', behavior: 'smooth' });
  });
  $('.spb-x', bar).onclick = stopPick;
  $('.spb-fb', bar).onclick = () => { const f = $('.spb-f', bar); f.hidden = !f.hidden; };
  $('.spb-go', bar).onclick = () => {
    if (st.a == null) { toast('سەرەتا بلۆکێک هەڵبژێرە'); return; }
    const part = blocks.slice(st.a, st.b + 1);
    const q = part.find(isQ);
    const hd = part.find((x) => x.t === 'h');
    const label = q ? (q.h.match(/class="bdg"[^>]*>([^<]*)</)?.[1] || '').replace(/[-\s]/g, '') : '';
    const words = hd ? (hd.h || '').replace(/<[^>]*>/g, '').replace(/\s+/g, ' ').trim().slice(0, 40) : '';
    const title = hd && part[0] === hd ? words || 'تەختە' : 'شیکار' + (label ? '-' + label : '');
    stopPick();
    import('./shikar.js').then((m) => m.openBoard(part, { title }));
  };
  paperOf(api).addEventListener('click', onPaperClick, true);

  if (range) {
    st.a = range[0]; st.b = range[1];
    paint();
    blkEl(api, blocks[range[0]].id)?.scrollIntoView({ block: 'start', behavior: 'smooth' });
  } else {
    toast('بلۆکی سەرەتا دیاری بکە، پاشان بلۆکی کۆتایی', 4000);
  }
}

function onPaperClick(e) {
  if (!st) return;
  if (e.target.closest('.sol-btn, .sk-q, a')) return;
  const el = e.target.closest('.paper > .blk');
  if (!el) return;
  e.preventDefault(); e.stopPropagation();
  const i = st.api.blocks.findIndex((b) => b.id === el.dataset.id);
  if (i >= 0) pick(i);
}

export function stopPick() {
  if (!st) return;
  paperOf(st.api).removeEventListener('click', onPaperClick, true);
  $$('.blk.sk-sel, .blk.sk-first, .blk.sk-last', paperOf(st.api)).forEach((x) => x.classList.remove('sk-sel', 'sk-first', 'sk-last'));
  st.bar.remove();
  document.body.classList.remove('sk-picking');
  st = null;
}

// a small «تەختە» button beside every question, heading and picture (admin only):
//   question -> the question + its solutions;  heading -> the whole topic;  picture -> that picture
export function decorateQuestions(api) {
  css();
  const paper = paperOf(api);
  $$('.sk-q', paper).forEach((x) => x.remove());
  const blocks = api.blocks || [];
  blocks.forEach((b, i) => {
    const el = blkEl(api, b.id);
    if (!el) return;
    let host = null, kind = '';
    if (isQ(b)) { host = el.matches('.b-p') ? el : $('.b-p', el); kind = 'q'; }
    else if (b.t === 'h') { host = $('.h-in', el) || el; kind = 'h'; }
    else if (b.t === 'img' || b.t === 'svg') { host = el; kind = 'i'; }
    if (!host) return;
    const btn = h(`<button class="sk-q sk-${kind}" type="button" title="تەختەی شیکار" aria-label="تەختە" data-q="${i}" data-kind="${kind}">${icon('pen')}</button>`);
    host.prepend(btn);
  });
  if (!paper._skBound) {
    paper._skBound = true;
    paper.addEventListener('click', (e) => {
      const b = e.target.closest('.sk-q');
      if (!b) return;
      e.preventDefault(); e.stopPropagation();
      const i = Number(b.dataset.q), k = b.dataset.kind;
      startPick(api, k === 'h' ? topicRange(api.blocks, i) : k === 'i' ? [i, i] : autoRange(api.blocks, i));
    }, true);
  }
}
