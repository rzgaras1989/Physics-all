// Board page generator: booklet blocks -> handwritten pages.
//   1. lay ALL blocks out once on a 1080 px wide ruled page with handwriting fonts (hidden iframe),
//      fit tables / formulas to the page width
//   2. cut the document into pages (about one screen of the video each, never inside a block)
//   3. per page: snap text lines to the ruled lines, collect where every word / formula part is
//      (writing order = reading order), draw the page to a bitmap
//   4. the worker (shikar-engine.js) works out the pen strokes and timing of every page
import { renderBlock, fitOne, fitTable, fitInline, isGivenBg } from './render.js';
import { mediaUrl, BASE } from './store.js';
import { animFontsReady } from './anim.js';
import { FONT_SETS, DEFAULT_FONT } from './shikar-fonts.js';

export const PAGE_W = 1080;
export const LINE = 64;
export const MAX_PAGES = 120;
const CAP = 1860;                      // usable page height before a new page starts
const AR_RANGE = 'U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC,U+200C-200F';
const LAT_RANGE = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215';
const PPM_RANGE = 'U+0302-0303,U+0305,U+0307-0308,U+0330,U+0391-03A1,U+03A3-03A9,U+03B1-03C9,U+03D1,U+03D5-03D6,U+03F0-03F1,U+03F4-03F5,U+2034-2037,U+2057,U+20D0-20DC,U+20E1,U+20E5-20EF,U+2102,U+210A-210E,U+2110-2112,U+2115,U+2119-211D,U+2124,U+2128,U+212C-212D,U+212F-2131,U+2133-2138,U+213C-2140,U+2145-2149,U+2190,U+2192,U+2194-21EA,U+2200-22FF,U+2300-23FF,U+25A0-25FF,U+27C0-27FF,U+2900-297F,U+2A00-2AFF';
const tick = () => new Promise((r) => setTimeout(r, 16));

const faceCache = new Map();
async function faces(key) {
  if (faceCache.has(key)) return faceCache.get(key);
  const F = FONT_SETS[key];
  const b64 = async (f) => {
    const r = await fetch(BASE + 'assets/fonts/board/' + f);
    if (!r.ok) throw new Error('font ' + f);
    const a = new Uint8Array(await r.arrayBuffer());
    let s = '';
    for (let i = 0; i < a.length; i += 0x8000) s += String.fromCharCode.apply(null, a.subarray(i, i + 0x8000));
    return btoa(s);
  };
  const list = [['AR', F.ar, AR_RANGE], ['LAT', F.lat, LAT_RANGE], ['PPG', 'ppg.woff2', 'U+0370-03FF'], ['PPM', 'ppm.woff2', PPM_RANGE]];
  const out = await Promise.all(list.map(async ([n, f, r]) => `@font-face{font-family:${n};src:url(data:font/woff2;base64,${await b64(f)}) format("woff2");font-weight:100 900;unicode-range:${r}}`));
  const css = out.join('\n');
  faceCache.set(key, css);
  return css;
}

// the given data (known values) are written in a purple, without a box
const GIVEN_INK = '#4a2bc4';
const css = (f, F) => f + `
html,body{margin:0;background:transparent}
.bp,.bp *{box-sizing:border-box}
.bp{display:flow-root;width:${PAGE_W}px;padding:56px 44px 40px 56px;direction:rtl;font-family:AR,LAT,PPG,PPM,sans-serif;font-size:${F.fs || 38}px;line-height:${LINE}px;color:#1c1e2c;font-weight:600;font-synthesis:none}
.bp .blk{margin:0}
.bp p,.bp .b-p{margin:0;text-align:start;overflow-wrap:anywhere}
.bp .c{color:var(--cl,inherit)}
.bp .lt{unicode-bidi:isolate;direction:ltr}
.bp .bdg{padding:0 12px;margin:0 6px;font-weight:700;box-decoration-break:clone;color:var(--tl,#1c1e2c)}
.bp .lab{color:#d11a1a}
.bp .given{color:${GIVEN_INK}}
.bp .bdg.given{padding:0;margin:0;color:${GIVEN_INK}}
.bp .gap{display:inline-block;width:1.4em}
.bp .given .gap{width:2.4em}
.bp .mrun{unicode-bidi:isolate}
.bp .pr{display:inline-block;width:0;height:0;vertical-align:baseline}
.bp math{font-family:AR,LAT,PPG,PPM,serif;font-size:1.04em}
.bp .b-eq{text-align:center;margin:0}
.bp .b-eq math{display:inline math;math-style:normal}
.bp .b-h{margin:0;font-size:${(F.fs || 38) + 6}px;line-height:${LINE}px;font-weight:700}
.bp u{text-decoration:none}
.bp .b-box{border:3px solid var(--bdl,#6b7280);border-radius:16px;padding:6px 18px;margin:10px 0;display:flow-root}
.bp .b-box:not(.has-bd){border-color:#9aa3b2}
.bp .note-box .note-tag{display:none}
.bp .b-img{margin:10px 0;text-align:center}
.bp .vchip,.bp .vold{display:none!important}
.bp .b-img img,.bp .b-img svg{display:inline-block;max-width:100%;height:auto}
.bp .b-img img{max-height:1500px;object-fit:contain}
.bp .b-img figcaption{font-size:28px;line-height:44px}
.bp .b-tw{margin:10px 0}
.bp .b-tbl{border-collapse:collapse;width:100%;font-size:28px;line-height:42px;table-layout:auto}
.bp .b-tbl td{border:3px solid #4b5563;padding:6px 10px;vertical-align:middle;overflow-wrap:anywhere}
.bp .b-tbl td .b-p{line-height:42px}
.bp .b-tbl td.tc{text-align:center}
.bp .b-tbl tr.t-title td,.bp .b-tbl tr.t-head td,.bp .b-tbl tr.t-sub td,.bp .b-tbl td.fc{font-weight:800}
.bp .b-tbl tr.t-title td{border-bottom-width:6px}
.bp .b-hr{border:0;border-top:4px solid #9aa3b2;margin:${LINE / 2 - 2}px 0}
.bp .sol-btn,.bp button{display:none}
.bp .dg{font-family:AR,LAT,PPG,PPM,sans-serif;font-weight:600}
.bp .dg .tx{fill:#1c1e2c}.bp .dg .mt{font-family:LAT,PPG,PPM,serif}.bp .dg .mb{font-weight:700}
.bp .dg .ln{stroke:#1c1e2c}.bp .dg .ln.fl{fill:#1c1e2c;stroke:none}
.bp .dg .pu{stroke:#5b2c8f}.bp .dg .fl.pu{fill:#5b2c8f;stroke:none}
.bp .dg .gr{stroke:#12963b}.bp .dg .fl.gr{fill:#12963b;stroke:none}
.bp .dg .rd{stroke:#c81e1e}.bp .dg .fl.rd{fill:#c81e1e;stroke:none}
.bp .dg .ray{stroke:#a3122a}.bp .dg .fl.ray{fill:#a3122a;stroke:none}
.bp .dg .fbox{fill:#2f4f9e}.bp .dg .wt{fill:#fff}.bp .dg .pbox{fill:#f3e6ef}.bp .dg .gbg{fill:#f5f1de}
.bp .dg .curve{stroke:#e0262b}
.bp .dg .lens{fill:#cfe2f5;stroke:#8fb3d9;stroke-width:1.5;opacity:.9}
.bp .dg .obj,.bp .dg .img{fill:#f0a640;stroke:#9a5a0c;stroke-width:1.2}
.bp .dg .objtip,.bp .dg .imgtip{fill:#f8dcb0;stroke:#9a5a0c;stroke-width:1.2}
.bp .dg .img{fill:#f4c27a}
.bp .dg .vimg,.bp .dg .vimgtip{opacity:.6;stroke-dasharray:4 3}
.bp .dg .hbox-top{fill:#ffc000}.bp .dg .hbox{fill:#4f9a2f}
`;

const hex = (s) => {
  const m = /#([0-9a-f]{6})/i.exec(s || '');
  return m ? [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16)) : null;
};
const hasArabic = (s) => /[\u0600-\u06ff]/.test(s);
const blobToData = (blob) => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = no; r.readAsDataURL(blob); });

// the first line of a solution is often the given data: its label then stands alone on the line above it
const startsWithGiven = (k) => isGivenBg(k.bg) || (k.t === 'p' && /^\s*<span class="bdg"[^>]*--bl:\s*#(f2dbdb|e5b8b7)/i.test(k.h || ''));
// a solution is written out in the page: its label first, then everything inside it
// width (px of the 980 px page) of a picture or figure whose width in the booklet is w0: about 2.4 times as big; not smaller than 480 unless it is tiny
const figW = (w0) => Math.round(Math.min(980, w0 >= 120 ? Math.max(w0 * 2.4, 480) : w0 * 2.4));

export function flatten(blocks) {
  const out = [];
  for (const b of blocks) {
    if (b.t === 'sol') {
      const label = (b.label || (b.kind === 'ans' ? 'وەڵام' : 'شیکار')) + ' /';
      const kids = flatten(b.kids || []);
      if (kids.length && kids[0].t === 'p' && !startsWithGiven(kids[0])) kids[0] = { ...kids[0], h: `<span class="lab">${label}</span> ` + kids[0].h };
      else out.push({ id: (b.id || 'sol') + '-l', t: 'p', h: `<span class="lab">${label}</span>` });
      out.push(...kids);
    } else if (b.t === 'hr' || b.ver === 'old') continue;
    else out.push(b);
  }
  return out;
}

async function inlineImages(el) {
  for (const im of el.querySelectorAll('img[data-m]')) {
    try {
      const u = await mediaUrl(im.dataset.m);
      const blob = await (await fetch(u)).blob();
      im.loading = 'eager';
      im.removeAttribute('loading');
      im.src = await blobToData(blob);
      await Promise.race([im.decode().catch(() => {}), new Promise((r) => setTimeout(r, 8000))]);
    } catch { im.remove(); }
  }
}

// ---------------------------------------------------------------- the whole document, laid out once
async function openSession(blocks, fk, onStage) {
  const F = FONT_SETS[fk];
  onStage('font');
  const f = await faces(fk);
  await animFontsReady();                              // the live drawings (animations) are inked from a picture of their resting frame
  const CSS = css(f, F);
  const fr = document.createElement('iframe');
  fr.setAttribute('aria-hidden', 'true');
  fr.style.cssText = `position:fixed;left:-99999px;top:0;width:${PAGE_W}px;height:4000px;border:0;visibility:hidden`;
  document.body.appendChild(fr);
  try {
    const d = fr.contentDocument;
    d.open();
    d.write(`<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>${CSS}</style></head><body></body></html>`);
    d.close();
    const root = d.createElement('div');
    root.className = 'bp';
    d.body.appendChild(root);
    onStage('layout');
    await tick();
    const flat = flatten(blocks);
    const imgCtx = { loadImage: () => {}, still: true };
    for (const b of flat) {
      const el = renderBlock(b, imgCtx);
      if (!el) continue;
      el.classList.remove('flt', 'ed-new', 'ed-hidden');
      const node = d.importNode(el, true);
      node.removeAttribute('data-edit'); node.removeAttribute('data-rep');
      root.appendChild(node);
    }
    // pictures and figures are drawn much larger than in the booklet, so that the writing inside them can be read on a phone;
    // the figure box gets the same width (the booklet sets its --w to the small size), and it never leaves its container
    for (const fg of root.querySelectorAll('figure.b-img')) {
      const w0 = parseFloat(fg.style.getPropertyValue('--w')) || (fg.classList.contains('b-svg') ? 520 : 300);
      const w = figW(w0);
      fg.style.setProperty('--w', w + 'px');
      const im = fg.querySelector('img'), sv = fg.querySelector('svg');
      if (im) { im.style.width = w + 'px'; im.style.aspectRatio = ''; }
      if (sv) { sv.style.width = w + 'px'; sv.style.height = 'auto'; }
    }
    // no stretched letters (tatweel) in handwriting
    const tw = d.createTreeWalker(root, 4);
    for (let n = tw.nextNode(); n; n = tw.nextNode()) if (n.data.includes('\u0640')) n.data = n.data.replace(/\u0640/g, '');
    // single-letter variables lean like handwriting in the chosen font
    for (const mi of root.querySelectorAll('math mi')) {
      if ([...mi.textContent.trim()].length === 1 && /[A-Za-z\u0370-\u03ff]/.test(mi.textContent)) mi.style.cssText += ';text-transform:none;font-style:italic;font-synthesis:style';
    }
    // dark backgrounds (table headers…): ink that has no colour of its own is white there, like in Word
    for (const e of root.querySelectorAll('[style*="--bgl"]')) {
      const c = hex(e.style.getPropertyValue('--bgl'));
      if (c && 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] < 110) e.style.color = '#fff';
    }
    onStage('images');
    await inlineImages(root);
    await d.fonts.ready;
    await new Promise((r) => setTimeout(r, 120));
    // text lines sit on the ruled lines: first baseline decides the rhythm
    for (const p of root.querySelectorAll('.b-p,.b-h,.b-eq')) {
      const pr = d.createElement('i');
      pr.className = 'pr';
      p.insertBefore(pr, p.firstChild);
    }
    // tables, formulas and paragraphs with long formulas always fit the page
    for (const b of root.querySelectorAll('.b-tw')) { const t = b.firstElementChild; if (t) fitTable(b, t, 0.62); }
    for (const b of root.querySelectorAll('.b-eq')) fitOne(b, b, 0.62);
    for (const b of root.querySelectorAll('.b-p')) if (b.querySelector('math')) fitInline(b, 0.62);
    return { fr, d, root, CSS, count: flat.length, close: () => fr.remove() };
  } catch (e) {
    fr.remove();
    throw e;
  }
}

// text lines of the visible blocks sit on the ruled lines
function snap(S, kids, want) {
  const { root } = S;
  for (const el of kids) el.style.marginTop = '';
  const top = () => root.getBoundingClientRect().top;
  let phase = want == null ? null : want;               // `want`: the ruled lines of this page must run on from the page before
  for (const el of kids) {
    const pr = el.querySelector('.pr');
    if (!pr) continue;
    const y = pr.getBoundingClientRect().bottom - top();
    if (phase === null) phase = ((y % LINE) + LINE) % LINE;
    const want = Math.ceil((y - phase - 0.5) / LINE) * LINE + phase;
    if (want - y > 0.5) el.style.marginTop = want - y + 'px';
  }
  return phase === null ? 46 : phase;
}
// the whole board is one long sheet: the ruled lines of piece i continue those of piece i-1

// pages: lists of child indexes [a, b)
function paginate(S) {
  const { root } = S;
  const kids = [...root.children];
  const n = kids.length;
  if (!n) return { kids, plan: [] };
  const phase0 = snap(S, kids);
  const rt = root.getBoundingClientRect();
  const tops = kids.map((k) => k.getBoundingClientRect().top - rt.top);
  const bottom = rt.height - 40;
  const hh = kids.map((_, i) => (i + 1 < n ? tops[i + 1] : bottom) - tops[i]);
  const isH = (i) => kids[i].classList.contains('b-h');
  const plan = [];
  let a = 0;
  while (a < n) {
    let b = a, used = 96;
    while (b < n && (b === a || used + hh[b] <= CAP)) {
      // a heading that opens a new topic starts a fresh page when this one is already well filled
      if (b > a && isH(b) && used > CAP * 0.78) break;
      used += hh[b]; b++;
    }
    // a heading is never left alone at the bottom of a page
    while (b - a > 1 && b < n && isH(b - 1)) b--;
    // ... and a heading followed by one big block (picture, long table) stays together with it
    if (b - a === 1 && isH(a) && b < n) b++;
    plan.push([a, b]);
    a = b;
  }
  return { kids, plan, phase0 };
}

// ---------------------------------------------------------------- one page
async function pageOf(S, kids, [a, b], { first, last, want }) {
  const { d, root, CSS } = S;
  kids.forEach((el, i) => { el.style.display = i >= a && i < b ? '' : 'none'; });
  const vis = kids.slice(a, b);
  // pieces of one sheet: nothing is left empty at the end of a piece (or the top of the next one)
  root.style.paddingTop = first ? '' : '0px';
  root.style.paddingBottom = last ? '' : '0px';
  const phase = snap(S, vis, first ? null : want);
  const Hraw = Math.ceil(root.getBoundingClientRect().height);
  const H = last ? Math.max(1920, Hraw + 24) : Hraw + 2;
  if (H > 9000) throw new Error('toolong');

  // ---- where is everything
  const rt = root.getBoundingClientRect();
  const R = (r) => [Math.floor(r.left - rt.left), Math.floor(r.top - rt.top), Math.ceil(r.right - rt.left), Math.ceil(r.bottom - rt.top)];
  const leaves = [];
  let blk = 0;
  const push = (o) => { o.blk = blk; leaves.push(o); };
  const words = (n) => {
    const re = /\S+/g;
    let m;
    while ((m = re.exec(n.data))) {
      const rg = d.createRange();
      rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length);
      for (const r of rg.getClientRects()) if (r.width >= 1 && r.height >= 1) push({ k: 'tok', r: R(r), rtl: hasArabic(m[0]), text: true });
    }
  };
  const walkMath = (m) => {
    const rec = (e) => {
      const t = e.localName;
      if (t === 'mi' || t === 'mn' || t === 'mo' || t === 'mtext' || t === 'ms') {
        const r = e.getBoundingClientRect();
        const tx = e.textContent.trim();
        if (tx && r.width >= 1 && r.height >= 1) push({ k: 'tok', r: R(r), rtl: hasArabic(tx), math: true });
        return;
      }
      if (t === 'mspace' || t === 'mphantom') return;
      if (t === 'mfrac') { rec(e.children[0]); push({ k: 'bar', r: R(e.getBoundingClientRect()), math: true }); if (e.children[1]) rec(e.children[1]); return; }
      if (t === 'msqrt' || t === 'mroot' || t === 'menclose') push({ k: 'draw', r: R(e.getBoundingClientRect()), math: true });
      for (const k of e.children) rec(k);
    };
    rec(m);
  };
  const markOf = (el, prop) => hex(el.style.getPropertyValue(prop));
  const walk = (n) => {
    if (n.nodeType === 3) { words(n); return; }
    if (n.nodeType !== 1) return;
    const t = n.localName;
    if (n.classList.contains('pr') || n.classList.contains('vold') || n.classList.contains('vchip')) return;
    if (t === 'math') { walkMath(n); return; }
    if (t === 'svg') { push({ k: 'draw', r: R(n.getBoundingClientRect()) }); return; }
    if (t === 'img') { push({ k: 'pic', r: R(n.getBoundingClientRect()), step: true, ...(n.dataset.anim ? { anim: n.dataset.anim } : {}) }); return; }
    if (t === 'hr') { push({ k: 'draw', r: R(n.getBoundingClientRect()), step: true }); return; }
    if (t === 'table') push({ k: 'draw', box: true, r: R(n.getBoundingClientRect()) });
    if (n.classList.contains('b-box')) {
      const c = markOf(n, '--bgl');
      if (c) push({ k: 'mark', r: R(n.getBoundingClientRect()), c, bands: 3 });
      push({ k: 'draw', box: true, r: R(n.getBoundingClientRect()) });
    } else if (n.classList.contains('has-bg')) {
      const c = markOf(n, '--bgl');
      if (c) for (const r of n.getClientRects()) push({ k: 'mark', r: R(r), c, bands: r.height > 50 ? 2 : 1 });
    }
    if (n.classList.contains('bdg') && !n.classList.contains('given')) {
      const c = markOf(n, '--bl');
      if (c) for (const r of n.getClientRects()) push({ k: 'mark', r: R(r), c, bands: 1 });
    }
    // an underline / overline (a heading's rule, a caption's line) is written after / before its text and never glued to the letters
    let rules = null;
    if (t !== 'td' && t !== 'th' && t !== 'tr' && !n.classList.contains('b-box') && !n.closest('table') && !n.closest('svg')) {
      const cs = d.defaultView.getComputedStyle(n);
      const bw = (side) => (cs['border' + side + 'Style'] !== 'none' && cs['border' + side + 'Style'] !== 'hidden' ? parseFloat(cs['border' + side + 'Width']) || 0 : 0);
      if (bw('Left') < 1 && bw('Right') < 1 && (bw('Bottom') >= 1 || bw('Top') >= 1)) rules = { b: bw('Bottom'), t: bw('Top') };
    }
    const putRules = (top) => {
      const w = top ? rules.t : rules.b;
      if (w < 1) return;
      for (const r of n.getClientRects()) {
        if (r.width < 8) continue;
        const y = top ? r.top : r.bottom;
        push({ k: 'draw', rule: true, r: R({ left: r.left, right: r.right, top: top ? y - 1 : y - w - 1, bottom: top ? y + w + 1 : y + 1 }) });
      }
    };
    if (rules) putRules(true);
    for (const k of n.childNodes) walk(k);
    if (rules) putRules(false);
  };
  const noteBlk = [];                                    // blocks that are a note («تێبینی/ ...»)
  for (const el of vis) { noteBlk[blk] = /^[\s\u200c\u200f]*تێبینی/.test(el.textContent || ''); walk(el); blk++; }
  // pauses: at the end of every block and every line of text
  for (let i = 0; i < leaves.length; i++) {
    const p = leaves[i], q = leaves[i + 1];
    if (!q || q.blk !== p.blk) p.step = noteBlk[p.blk] ? 3 : 2;           // pause points: 1 = line, 2 = block (a step), 3 = note
    else if (p.text && q.text && q.r[1] - p.r[1] > 30) p.step = Math.max(p.step === true ? 2 : p.step || 0, 1);
    else if (p.step === true) p.step = 2;
  }

  // ---- draw it
  const wrap = root.cloneNode(false);
  wrap.style.height = H + 'px';
  for (const el of vis) wrap.appendChild(el.cloneNode(true));
  const xml = new XMLSerializer().serializeToString(wrap);
  const safe = CSS.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${PAGE_W}" height="${H}"><foreignObject x="0" y="0" width="${PAGE_W}" height="${H}"><style xmlns="http://www.w3.org/1999/xhtml">${safe}</style>${xml}</foreignObject></svg>`;
  const im = new Image();
  await new Promise((ok, no) => { im.onload = ok; im.onerror = () => no(new Error('raster')); im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); });
  const cv = document.createElement('canvas');
  cv.width = PAGE_W; cv.height = H;
  const g = cv.getContext('2d', { willReadFrequently: true });
  g.drawImage(im, 0, 0);
  const pix = g.getImageData(0, 0, PAGE_W, H).data;
  return { W: PAGE_W, H, pix, leaves, phase: phase + 6 };
}

// ---------------------------------------------------------------- pen strokes (worker) -> compact page
// the per-pixel time map becomes a list of pixels sorted by time: only the inked pixels are kept
function compact(page, m) {
  const val = m.out.val, ink = new Uint32Array(m.pix.buffer), N = val.length;
  const start = new Uint32Array(65537);
  let n = 0;
  for (let i = 0; i < N; i++) { const v = val[i]; if (v) { start[v + 1]++; n++; } }
  for (let v = 1; v < 65537; v++) start[v] += start[v - 1];
  const pos = start.slice();
  const order = new Uint32Array(n), col = new Uint32Array(n);
  for (let i = 0; i < N; i++) { const v = val[i]; if (v) { const k = pos[v]++; order[k] = i; col[k] = ink[i]; } }
  // live drawings (animations): where they are and when the pen has finished them (from then on they may move)
  const anims = [];
  for (const l of page.leaves) {
    if (!l.anim) continue;
    const [x0, y0, x1, y1] = l.r;
    let v = 0;
    for (let y = Math.max(0, y0); y < Math.min(page.H, y1); y++) for (let x = Math.max(0, x0); x < Math.min(page.W, x1); x++) { const q = val[y * page.W + x]; if (q > v) v = q; }
    anims.push({ k: l.anim, r: l.r.slice(), t1: Math.min(m.out.dur, v / 65533 * m.out.dur + 0.02) });
  }
  return { w: page.W, h: page.H, anims, phase: page.phase, dur: m.out.dur, steps: m.out.steps, stepLv: m.out.stepLv, marks: m.out.marks, toks: m.out.toks, start, order, col };
}

export function runEngine(page, onProgress = () => {}) {
  return new Promise((ok, no) => {
    const w = new Worker(new URL('./shikar-engine.js', import.meta.url));
    w.onmessage = (e) => {
      const m = e.data;
      if (m.type === 'progress') onProgress(m.v);
      else if (m.type === 'error') { w.terminate(); no(new Error(m.message)); }
      else if (m.type === 'done') { w.terminate(); ok(compact(page, m)); }
    };
    w.onerror = (e) => no(new Error(e.message || 'worker'));
    const pix = new Uint8ClampedArray(page.pix);          // own copy (can be transferred)
    w.postMessage({ W: page.W, H: page.H, pix, leaves: page.leaves, rate: 650 }, [pix.buffer]);
  });
}

// blocks -> { font, pages: [page…] }.  onStage(stage, fraction, { i, n })
export async function generate(blocks, { font, onStage = () => {} } = {}) {
  const fk = FONT_SETS[font] ? font : DEFAULT_FONT;
  const S = await openSession(blocks, fk, onStage);
  try {
    onStage('snap');
    await tick();
    const { kids, plan, phase0 } = paginate(S);
    if (!plan.length) throw new Error('empty');
    if (plan.length > MAX_PAGES) { const e = new Error('toomany'); e.pages = plan.length; throw e; }
    const n = plan.length, prog = new Array(n).fill(0);
    const report = (i) => onStage('pen', prog.reduce((s, v) => s + v, 0) / n, { i, n });
    const jobs = [], pages = new Array(n);
    let G = 0, ph0 = phase0;                                 // G: where this piece starts on the sheet
    for (let i = 0; i < n; i++) {
      onStage('raster', i / n, { i, n });
      await tick();
      const pg = await pageOf(S, kids, plan[i], { first: i === 0, last: i === n - 1, want: (((ph0 - G) % LINE) + LINE) % LINE });
      if (i === 0) ph0 = pg.phase - 6;
      G += pg.H;
      if (jobs.length >= 2) await jobs.shift();                // two workers at most, writing + pen overlap
      const j = runEngine(pg, (v) => { prog[i] = v; report(i); }).then((o) => { pages[i] = o; prog[i] = 1; report(i); });
      jobs.push(j);
    }
    await Promise.all(jobs);
    return { font: fk, pages };
  } finally {
    S.close();
  }
}
