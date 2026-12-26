import { renderBlocks } from '/physics-all/assets/js/render.js';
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
const els = renderBlocks(d.blocks.slice(from, to), ctx);
for (const e of els) doc.appendChild(e);
doc.querySelectorAll('.b-sol').forEach((s) => s.classList.add('open'));
// the title box of the part and the lesson headings begin a new page
if (els[0] && from === 0) els[0].classList.add('sec-title');
await document.fonts.ready;
document.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; i.decoding = 'sync'; });
await Promise.all([...document.images].map((i) => i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; })));
await new Promise((r) => setTimeout(r, 600));
document.querySelectorAll('.b-sol').forEach((s) => { if (s.offsetHeight < 300) s.classList.add('keep'); });
// invisible markers (found again in the PDF text) tell build_pdf.py on which page every lesson begins
[...document.querySelectorAll('.b-h.lv1')].forEach((h, i) => h.insertAdjacentHTML('afterbegin', `<span class="mk">zqL${from + i}zq</span>`));
window.READY = 1;
