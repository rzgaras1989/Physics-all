import { renderBlocks } from '/physics-all/assets/js/render.js';
import { animFontsReady } from '/physics-all/assets/js/anim.js';
const q = new URLSearchParams(location.search);
const sec = q.get('sec') || 's1', grade = q.get('grade') || '10';
const THEME = {                                   // one colour family for every part of the book
  s1: ['#13306d', '#2f6fbf', '#e8f0fc'], s2: ['#0d4a47', '#1f9a8a', '#e3f5f2'], s3: ['#35541a', '#6b9a3a', '#eef5e2'],
  s4: ['#7a3a0c', '#d9782b', '#fdf0e3'], s5: ['#47196b', '#8a4fc4', '#f2e9fb'], s6: ['#0c3d6b', '#2a8fd0', '#e4f2fb'], s7: ['#6b1130', '#c23b62', '#fbe8ee'],
  g11: ['#0f2a4a', '#1f6f8b', '#eaf2f6'],
};
const d = await (await fetch(`/export/data/${grade === '11' ? 'g11_' : ''}${sec}.json`)).json();
const th = THEME[grade === '11' ? 'g11' : sec] || THEME.s1;
const root = document.documentElement;
if (grade === '11') { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/export/print11.css'; document.head.appendChild(l); await new Promise((r) => { l.onload = l.onerror = r; }); }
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
window.READY = 1;
