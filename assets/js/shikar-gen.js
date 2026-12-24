// Board page generator: booklet blocks -> handwriting page.
//   1. lay the blocks out on a 1080 px wide ruled page with handwriting fonts (in a hidden iframe)
//   2. fit tables / formulas to the page, snap text lines to the ruled lines
//   3. collect where every word and formula part is (the writing order = reading order of the document)
//   4. draw the page to a bitmap, then the worker (shikar-engine.js) works out the pen strokes and the timing
import { renderBlock, fitOne, fitInline } from './render.js';
import { mediaUrl, BASE } from './store.js';

export const PAGE_W = 1080;
export const LINE = 64;
const FONTS = [
  ['PPA', 'assets/fonts/board/ppa.woff2', 'U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC,U+200C-200F'],
  ['PPL', 'assets/fonts/board/ppl.woff2', 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215'],
  ['PPG', 'assets/fonts/board/ppg.woff2', 'U+0370-03FF'],
  ['PPM', 'assets/fonts/board/ppm.woff2', 'U+0302-0303,U+0305,U+0307-0308,U+0330,U+0391-03A1,U+03A3-03A9,U+03B1-03C9,U+03D1,U+03D5-03D6,U+03F0-03F1,U+03F4-03F5,U+2034-2037,U+2057,U+20D0-20DC,U+20E1,U+20E5-20EF,U+2102,U+210A-210E,U+2110-2112,U+2115,U+2119-211D,U+2124,U+2128,U+212C-212D,U+212F-2131,U+2133-2138,U+213C-2140,U+2145-2149,U+2190,U+2192,U+2194-21EA,U+2200-22FF,U+2300-23FF,U+25A0-25FF,U+27C0-27FF,U+2900-297F,U+2A00-2AFF'],
];
let faceCache = null;
async function faces() {
  if (faceCache) return faceCache;
  const b64 = async (u) => {
    const r = await fetch(BASE + u);
    if (!r.ok) throw new Error('font ' + u);
    const a = new Uint8Array(await r.arrayBuffer());
    let s = '';
    for (let i = 0; i < a.length; i += 0x8000) s += String.fromCharCode.apply(null, a.subarray(i, i + 0x8000));
    return btoa(s);
  };
  const out = await Promise.all(FONTS.map(async ([n, u, r]) => `@font-face{font-family:${n};src:url(data:font/woff2;base64,${await b64(u)}) format("woff2");font-weight:100 900;unicode-range:${r}}`));
  faceCache = out.join('\n');
  return faceCache;
}

const css = (f) => f + `
html,body{margin:0;background:transparent}
.bp,.bp *{box-sizing:border-box}
.bp{width:${PAGE_W}px;padding:56px 44px 40px 56px;direction:rtl;font-family:PPA,PPL,PPG,PPM,sans-serif;font-size:38px;line-height:${LINE}px;color:#1c1e2c;font-weight:600;font-synthesis:none}
.bp .blk{margin:0}
.bp p,.bp .b-p{margin:0;text-align:start;overflow-wrap:anywhere}
.bp .c{color:var(--cl,inherit)}
.bp .lt{unicode-bidi:isolate;direction:ltr}
.bp .bdg{padding:0 12px;margin:0 6px;font-weight:700;box-decoration-break:clone;color:var(--tl,#1c1e2c)}
.bp .lab{color:#d11a1a}
.bp .mrun{unicode-bidi:isolate}
.bp .pr{display:inline-block;width:0;height:0;vertical-align:baseline}
.bp math{font-family:PPL,PPG,PPM,serif;font-size:1.04em}
.bp .b-eq{text-align:center;margin:0}
.bp .b-eq math{display:inline math;math-style:normal}
.bp .b-h{margin:0;font-size:44px;line-height:${LINE}px;font-weight:700}
.bp .b-h .h-in{border-bottom:4px solid #2d5be3}
.bp .b-box{border:3px solid var(--bdl,#6b7280);border-radius:16px;padding:6px 18px;margin:10px 0;display:flow-root}
.bp .b-box:not(.has-bd){border-color:#9aa3b2}
.bp .note-box .note-tag{display:none}
.bp .b-img{margin:10px 0;text-align:center}
.bp .b-img img,.bp .b-img svg{display:inline-block;max-width:100%;height:auto}
.bp .b-img figcaption{font-size:28px;line-height:44px}
.bp .b-tw{margin:10px 0}
.bp .b-tbl{border-collapse:collapse;width:100%;font-size:28px;line-height:42px;table-layout:auto}
.bp .b-tbl td{border:3px solid #4b5563;padding:6px 10px;vertical-align:middle;overflow-wrap:anywhere}
.bp .b-tbl td .b-p{line-height:42px}
.bp .b-hr{border:0;border-top:4px solid #9aa3b2;margin:${LINE / 2 - 2}px 0}
.bp .sol-btn,.bp button{display:none}
.bp .dg{font-family:PPA,PPL,PPG,PPM,sans-serif;font-weight:600}
.bp .dg .tx{fill:#1c1e2c}.bp .dg .mt{font-family:PPL,PPG,PPM,serif}.bp .dg .mb{font-weight:700}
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

// a solution is written out in the page: its label first, then everything inside it
export function flatten(blocks) {
  const out = [];
  for (const b of blocks) {
    if (b.t === 'sol') {
      const label = (b.label || (b.kind === 'ans' ? 'وەڵام' : 'شیکار')) + ' /';
      const kids = flatten(b.kids || []);
      if (kids.length && kids[0].t === 'p') kids[0] = { ...kids[0], h: `<span class="lab">${label}</span> ` + kids[0].h };
      else out.push({ id: (b.id || 'sol') + '-l', t: 'p', h: `<span class="lab">${label}</span>` });
      out.push(...kids);
    } else if (b.t === 'hr') continue;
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

export async function layoutPage(blocks, onStage = () => {}) {
  onStage('font');
  const f = await faces();
  const CSS = css(f);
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
    const flat = flatten(blocks);
    const imgCtx = { loadImage: () => {} };
    for (const b of flat) {
      const el = renderBlock(b, imgCtx);
      if (!el) continue;
      el.classList.remove('flt', 'ed-new', 'ed-hidden');
      const node = d.importNode(el, true);
      node.removeAttribute('data-edit'); node.removeAttribute('data-rep');
      root.appendChild(node);
      if (node.classList.contains('b-img') && !node.classList.contains('b-svg')) {
        const im = node.querySelector('img');
        if (im && b.m) {
          im.dataset.m = b.m;
          const w = Math.min(980, Math.round((b.w || 300) * 1.3));
          node.querySelector('img').style.width = w + 'px';
          node.querySelector('img').style.aspectRatio = '';
        }
      } else if (node.classList.contains('b-svg')) {
        const sv = node.querySelector('svg');
        if (sv) { sv.style.width = Math.min(980, Math.round((b.w || 520) * 1.3)) + 'px'; sv.style.height = 'auto'; }
      }
    }
    // dark backgrounds (table headers…): ink that has no colour of its own is white there, like in Word
    for (const e of root.querySelectorAll('[style*="--bgl"]')) {
      const c = hex(e.style.getPropertyValue('--bgl'));
      if (c && 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] < 110) e.style.color = '#fff';
    }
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
    for (const b of root.querySelectorAll('.b-tw')) { const t = b.firstElementChild; if (t) fitOne(b, t, 0.62); }
    for (const b of root.querySelectorAll('.b-eq')) fitOne(b, b, 0.62);
    for (const b of root.querySelectorAll('.b-p')) if (b.querySelector('math')) fitInline(b, 0.62);
    onStage('snap');
    const top = () => root.getBoundingClientRect().top;
    let phase = null;
    for (const el of root.children) {
      const pr = el.querySelector('.pr');
      if (!pr) continue;
      const y = pr.getBoundingClientRect().bottom - top();
      if (phase === null) phase = ((y % LINE) + LINE) % LINE;
      const want = Math.ceil((y - phase - 0.5) / LINE) * LINE + phase;
      if (want - y > 0.5) el.style.marginTop = want - y + 'px';
    }
    if (phase === null) phase = 46;
    const Hraw = Math.ceil(root.getBoundingClientRect().height);
    const H = Math.max(1920, Hraw + 24);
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
      if (n.classList.contains('pr')) return;
      if (t === 'math') { walkMath(n); return; }
      if (t === 'svg') { push({ k: 'draw', r: R(n.getBoundingClientRect()) }); return; }
      if (t === 'img') { push({ k: 'pic', r: R(n.getBoundingClientRect()), step: true }); return; }
      if (t === 'hr') { push({ k: 'draw', r: R(n.getBoundingClientRect()), step: true }); return; }
      if (t === 'table') push({ k: 'draw', r: R(n.getBoundingClientRect()) });
      if (n.classList.contains('b-box')) {
        const c = markOf(n, '--bgl');
        if (c) push({ k: 'mark', r: R(n.getBoundingClientRect()), c, bands: 3 });
        push({ k: 'draw', r: R(n.getBoundingClientRect()) });
      } else if (n.classList.contains('has-bg')) {
        const c = markOf(n, '--bgl');
        if (c) for (const r of n.getClientRects()) push({ k: 'mark', r: R(r), c, bands: r.height > 50 ? 2 : 1 });
      }
      if (n.classList.contains('bdg')) {
        const c = markOf(n, '--bl');
        if (c) for (const r of n.getClientRects()) push({ k: 'mark', r: R(r), c, bands: 1 });
      }
      for (const k of n.childNodes) walk(k);
    };
    for (const el of root.children) { walk(el); blk++; }
    // pauses: at the end of every block and every line of text
    for (let i = 0; i < leaves.length; i++) {
      const a = leaves[i], b = leaves[i + 1];
      if (!b || b.blk !== a.blk) a.step = true;
      else if (a.text && b.text && b.r[1] - a.r[1] > 30) a.step = true;
    }

    // ---- draw it
    onStage('raster');
    root.style.height = H + 'px';
    const xml = new XMLSerializer().serializeToString(root);
    const safe = CSS.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${PAGE_W}" height="${H}"><foreignObject x="0" y="0" width="${PAGE_W}" height="${H}"><style xmlns="http://www.w3.org/1999/xhtml">${safe}</style>${xml}</foreignObject></svg>`;
    const im = new Image();
    await new Promise((ok, no) => { im.onload = ok; im.onerror = () => no(new Error('raster')); im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); });
    const cv = document.createElement('canvas');
    cv.width = PAGE_W; cv.height = H;
    const g = cv.getContext('2d', { willReadFrequently: true });
    g.drawImage(im, 0, 0);
    const pix = g.getImageData(0, 0, PAGE_W, H).data;
    return { W: PAGE_W, H, pix, leaves, phase: phase + 6, count: flat.length };
  } finally {
    fr.remove();
  }
}

export function runEngine(page, onProgress = () => {}) {
  return new Promise((ok, no) => {
    const w = new Worker(new URL('./shikar-engine.js', import.meta.url));
    w.onmessage = (e) => {
      const m = e.data;
      if (m.type === 'progress') onProgress(m.v);
      else if (m.type === 'error') { w.terminate(); no(new Error(m.message)); }
      else if (m.type === 'done') {
        w.terminate();
        ok({
          w: page.W, h: page.H, phase: page.phase,
          dur: m.out.dur, steps: m.out.steps, marks: m.out.marks, toks: m.out.toks,
          val: m.out.val, ink: new Uint32Array(m.pix.buffer),
        });
      }
    };
    w.onerror = (e) => no(new Error(e.message || 'worker'));
    const pix = new Uint8ClampedArray(page.pix);          // own copy (can be transferred)
    w.postMessage({ W: page.W, H: page.H, pix, leaves: page.leaves, rate: 650 }, [pix.buffer]);
  });
}

export async function generate(blocks, onStage = () => {}) {
  const page = await layoutPage(blocks, onStage);
  onStage('pen');
  return runEngine(page, (v) => onStage('pen', v));
}
