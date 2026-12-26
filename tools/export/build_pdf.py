"""print the booklet: every part is flowed as a transparent content PDF (print.html), a template PDF (frame, header, footer, page number)
is made for every page, and both are merged page by page.  ONE design for both grades -- only the colours differ.
the whole book (no --nocover) = page 1 cover, page 2 contents (پێڕست), then the parts.
usage: build_pdf.py <grade 10|11> [sections s1 s2 ...] [--out file.pdf] [--nocover] [--from n --to m]"""
import sys, asyncio, json, re, os, html, subprocess
from playwright.async_api import async_playwright
from pypdf import PdfReader, PdfWriter, Transformation
import partpal
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 'http://localhost:8765'
# light colours only (dark fills print badly): a = accent text, b = accent line, soft = tint, soft2 = lighter tint
PAL = {'10': dict(a='#2a74b8', b='#4aa3df', soft='#e3f1fb', soft2='#f4f9fe', gold='#f2b632', ink='#1d5f9a'),
       '11': dict(a='#1f8a5b', b='#3dbb85', soft='#def4e9', soft2='#f3fbf7', gold='#f2b632', ink='#1f8a5b')}
args = [a for a in sys.argv[1:]]
grade = args.pop(0)
out = None
if '--out' in args:
    i = args.index('--out'); out = args[i + 1]; del args[i:i + 2]
RFROM, RTO, NOCOVER = None, None, False
if '--from' in args:
    i = args.index('--from'); RFROM = args[i + 1]; del args[i:i + 2]
if '--to' in args:
    i = args.index('--to'); RTO = args[i + 1]; del args[i:i + 2]
if '--nocover' in args:
    args.remove('--nocover'); NOCOVER = True
secs = args or ([f'k{i}' for i in range(1, 9)] if grade == '11' else [f's{i}' for i in range(1, 8)])
GN = {'10': 'پۆلی دەیەمی زانستی', '11': 'پۆلی یازدەیەمی زانستی'}[grade]
P = PAL[grade]
out = out or f'{HERE}/out/physics_grade{grade}.pdf'
ZOOM = os.environ.get('PRINT_Z', '1.0' if os.path.exists(f'{HERE}/fonts/SarchiaJihad.ttf') else '0.975')      # Sarchia Jihad: body 13 pt, headings 15 pt, no extra scaling
PHONE = '07702111022'
# print-safe geometry (mm).  Text margins: OUT = the free edge, INN = the binding (spiral) edge.  Booklets are RTL, so the spine is on the RIGHT of
# odd pages (recto) and on the LEFT of even pages (verso); BIND=left flips it.  The frame stays >= 7 mm from the paper edge on the free side
# (printers cannot print the last ~4-5 mm) and >= 14 mm on the spine side (spiral holes).
OUT_M, INN_M = 11.0, 18.0
BIND = os.environ.get('BIND', 'right')
SHIFT = (INN_M - OUT_M) / 2                              # the flowed column has equal margins (OUT+INN)/2; each page is slid by +-SHIFT
def margins(pno):
    """(text margin left, text margin right) of page number pno"""
    spine_right = (pno % 2 == 1) == (BIND == 'right')
    return (OUT_M, INN_M) if spine_right else (INN_M, OUT_M)
TAG = os.path.basename(out).replace('.pdf', '').replace(' ', '_')

# the same footer on both grades: only the two institutes that exist today
FT = 'ئامادەیی هەڵگورد ...... پەیمانگای (ژیوا) ...... پەیمانگای (میلان)'
SECNAME = {1: 'یەکەم', 2: 'دووەم', 3: 'سێیەم', 4: 'چوارەم', 5: 'پێنجەم', 6: 'شەشەم', 7: 'حەوتەم', 8: 'هەشتەم'}

def txt(h):
    return re.sub(r'\s+', ' ', re.sub(r'ـ+', '', re.sub(r'<[^>]+>', '', h or ''))).strip()

def load(sid):
    return json.load(open(f'{HERE}/data/{"g11_" if grade == "11" else ""}{sid}.json'))['blocks']

def kick_of(sid):
    f = load(sid)[0]
    return (txt(f['kids'][0]['h']) if f.get('t') == 'box' else ''), (txt(f['kids'][1]['h']) if f.get('t') == 'box' and len(f['kids']) > 1 else '')

def lessons_of(sid):
    """[(number text, title)] of the lv1 headings of a part"""
    d = load(sid)
    res = []
    for i, b in enumerate(d):
        if b['t'] == 'h' and b.get('lv') == 1:
            t = txt(b['h']).replace('−', '-')
            m = re.match(r'^(?:بەندی)\s*\(?\s*([\d٠-٩]+\s*-\s*[\d٠-٩]+)\s*\)?\s*(.*)$', t)
            num, title = (m.group(1).replace(' ', ''), m.group(2).strip()) if m else ('', t)
            if not title:                                    # a lesson whose title is missing in the source: take the first highlighted term
                for x in d[i + 1:i + 4]:
                    mm = re.search(r'class="c"[^>]*>([^<]{2,40}?)\s*[:/]?\s*</span>', x.get('h') or '')
                    if x['t'] == 'p' and mm:
                        title = txt(mm.group(1)); break
            res.append((num, title))
    return res

INTRO = {'10': ['خوێندکاری ئازیز ، بەخێربێیت بۆ قۆناغی ئامادەیی.', 'پۆلی دەیەم یەکێکە لە گرنگترین قۆناغەکانی خوێندن.',
  'لە پۆلی دەیەمەوە خوێندکار ئەتوانێت بناغەیەکی باش بۆ خۆی دروست بکات کە لە ئاستەکانی دواتری خوێندن سودی لێوەرگرێت.',
  'ئەم مەلزەمەیە (پەرتووک) لە بەردەستی تۆدایە بە شێوەیەکی زۆر ئاسان و کاریگەر داڕێژراوە بۆ ئەوەی خوێندکار بنچینەیەکی زۆر باش لە وانەی «فیزیا» دروست بکات و زۆرترین سودی لێوەرگرێت.'],
  '11': ['خوێندکاری ئازیز ، بەخێربێیت بۆ پۆلی یازدەیەمی زانستی.', 'ئەم مەلزەمەیە (پەرتووک) بە شێوەیەکی ئاسان و کاریگەر داڕێژراوە بۆ ئەوەی بنچینەیەکی زۆر باش لە وانەی «فیزیا» دروست بکەیت و زۆرترین سودی لێوەرگرێت.']}

VARS = f'--a:{P["a"]};--b:{P["b"]};--soft:{P["soft"]};--soft2:{P["soft2"]};--gold:{P["gold"]};--ink:{P["ink"]}'
BASECSS = '''@page{size:A4;margin:0}*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html,body{margin:0;padding:0;font-family:"S Jihad","Vazirmatn","Naskh",sans-serif}'''

# ----------------------------------------------------------------------------------------------- cover (the same layout for both grades)
ICO = {
 'fb': '<circle cx="20" cy="20" r="19" fill="#1877f2"/><path d="M21.6 33V21.6h3.7l.6-4.3h-4.3v-2.7c0-1.2.4-2.1 2.1-2.1H26V8.7c-.4 0-1.7-.2-3.2-.2-3.2 0-5.4 2-5.4 5.5v3.3h-3.6v4.3h3.6V33z" fill="#fff"/>',
 'sn': '<circle cx="20" cy="20" r="19" fill="#fffc00" stroke="#e5c800" stroke-width="1"/><path d="M20 9c-3.6 0-6 2.6-6 6v2.6c-1.2.3-2.4.6-2.4 1.5 0 .7 1.1 1 2 1.2-.4 1.1-1.4 2-2.8 2.5 0 1 1.9 1.1 2.9 1.3.4.6.6 1.3 1.9 1 1.7-.5 2.4-1.3 4.4-1.3s2.7.8 4.4 1.3c1.3.3 1.5-.4 1.9-1 1-.2 2.9-.3 2.9-1.3-1.4-.5-2.4-1.4-2.8-2.5.9-.2 2-.5 2-1.2 0-.9-1.2-1.2-2.4-1.5V15c0-3.4-2.4-6-6-6z" fill="#fff" stroke="#222" stroke-width="1.3" stroke-linejoin="round"/>',
 'wa': '<circle cx="20" cy="20" r="19" fill="#25d366"/><path d="M11 29l1.5-4.6A9 9 0 1 1 15.8 28z" fill="none" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/><path d="M16.3 15.2c-.5 2.6 2.7 7.2 7 8l1.5-1.5-2-1.3-1 .9c-1-.5-2.5-1.9-2.9-2.9l.9-1-1.2-2z" fill="#fff"/>',
 'tg': '<circle cx="20" cy="20" r="19" fill="#2aabee"/><path d="M9.5 19.6l20-7.7-3.3 16.4-5.4-4-2.8 2.7v-4.9l9-8.2-11.8 7.2z" fill="#fff"/>',
 'vb': '<circle cx="20" cy="20" r="19" fill="#7360f2"/><path d="M13 12.5c.9-.8 2-.7 2.6.2l1.1 1.6c.4.7.3 1.2-.3 1.8l-.6.6c.8 2.2 2.7 4 4.8 4.9l.7-.7c.5-.5 1.1-.5 1.7-.2l1.8 1.2c.8.6.9 1.6.2 2.5-1 1.1-2.4 1.6-3.9 1-4.4-1.6-8.6-5.8-9.9-10-.4-1.4.2-2.4 1.8-2.9z" fill="#fff"/><path d="M21 11.6a8 8 0 0 1 7.4 7.3M21.2 14.6a5.2 5.2 0 0 1 4.6 4.5" fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round"/>'}
def ico(k, s=46):
    return f'<svg viewBox="0 0 40 40" width="{s}" height="{s}">{ICO[k]}</svg>'

COVER = '''<!doctype html><html lang="ckb" dir="rtl"><head><meta charset="utf-8"><style>
@@BASE@@
.c{@@VARS@@;position:relative;width:210mm;height:297mm;overflow:hidden;background:linear-gradient(170deg,#fff 0%,var(--soft2) 55%,var(--soft) 100%);color:#17233d}
.fr{position:absolute;inset:10mm;border:2pt solid var(--b);border-radius:6mm}
.fr2{position:absolute;inset:12.2mm;border:.6pt solid var(--a);border-radius:4.6mm}
.atom{position:absolute;left:-30mm;top:-24mm;width:150mm;height:150mm;opacity:.9}
.atom2{position:absolute;right:-34mm;bottom:40mm;width:120mm;height:120mm;opacity:.55}
.top{position:absolute;top:19mm;left:20mm;right:20mm;height:150mm;border-radius:10mm;background:linear-gradient(180deg,#fff,var(--soft));border:2.4pt solid var(--b);box-shadow:0 0 0 2.2mm #fff,0 0 0 2.9mm var(--gold);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:6mm 14mm;overflow:hidden}
.top h1{margin:0;font-size:96px;font-weight:900;color:var(--a);line-height:1.15;letter-spacing:1px;text-shadow:0 2px 0 #fff}
.top h2{margin:.1em 0 .45em;font-size:30px;font-weight:900;color:#17233d;background:var(--gold);padding:.08em 1.3em;border-radius:99px}
.top p{margin:.26em 0;font-size:16.5px;font-weight:700;line-height:1.8;color:#24304c;position:relative}
.top p.w{color:var(--a);font-weight:900;font-size:20px;margin-top:.7em}
.who{position:absolute;top:179mm;left:20mm;right:20mm;height:56mm;border-radius:8mm;background:#fff;border:1.6pt solid var(--b);display:flex;align-items:center;padding:0 9mm;gap:8mm}
.who .nm{flex:1.35;text-align:center;border-inline-start:2pt dashed var(--b);padding-inline-start:6mm}
.who .nm small{display:block;font-size:19px;font-weight:800;color:var(--a);margin-bottom:.2em}
.who .nm b{display:inline-block;white-space:nowrap;font-size:40px;font-weight:900;color:var(--a);line-height:1.4;padding:0 .25em .02em;border-bottom:4px solid var(--b);border-radius:3px}
.who ul{list-style:none;margin:0;padding:0;flex:1;font-size:19px;font-weight:800;line-height:2;color:#24304c}
.who li:before{content:"";display:inline-block;width:.55em;height:.55em;border-radius:50%;background:var(--b);margin-inline-end:.55em;box-shadow:0 0 0 2px var(--soft)}
.soc{position:absolute;left:20mm;right:20mm;bottom:19mm;display:flex;flex-direction:column;gap:3.6mm}
.row{display:flex;gap:3.6mm}
.pill{flex:1;display:flex;align-items:center;gap:3mm;height:15mm;border-radius:99px;background:#fff;border:1.4pt solid var(--b);padding:0 2.6mm;font:800 19px "Vazirmatn",sans-serif;color:#17233d;direction:ltr;white-space:nowrap}
.pill small{font-weight:700;font-size:14px;color:#55627f;margin-left:.3em}
.pill.ph{justify-content:space-between;padding:0 6mm 0 3mm;font-size:31px;letter-spacing:1px;background:linear-gradient(90deg,var(--soft),#fff);color:var(--a)}
.pill.ph .ic{display:flex;gap:2.4mm;align-items:center}
.pill.ph .ic span{font:700 11px "Vazirmatn",sans-serif;color:#55627f;display:flex;flex-direction:column;align-items:center;gap:.3mm}
</style></head><body><div class="c"><div class="fr"></div><div class="fr2"></div>
<svg class="atom" viewBox="-100 -100 200 200" fill="none" stroke="var(--b)" stroke-width="1.1"><ellipse rx="92" ry="34"/><ellipse rx="92" ry="34" transform="rotate(60)"/><ellipse rx="92" ry="34" transform="rotate(120)"/><circle r="8" fill="var(--gold)" stroke="none"/><circle cx="92" r="5" fill="var(--a)" stroke="none"/><circle cx="-46" cy="-79.7" r="5" fill="var(--a)" stroke="none"/><circle cx="-46" cy="79.7" r="5" fill="var(--a)" stroke="none"/></svg>
<svg class="atom2" viewBox="-100 -100 200 200" fill="none" stroke="var(--b)" stroke-width="1.2"><ellipse rx="92" ry="34"/><ellipse rx="92" ry="34" transform="rotate(60)"/><ellipse rx="92" ry="34" transform="rotate(120)"/><circle r="7" fill="var(--gold)" stroke="none"/></svg>
<div class="top"><h1>فیزیا</h1><h2>@@GN@@</h2>@@P@@</div>
<div class="who"><ul><li>ئامادەیی هەڵگورد</li><li>پەیمانگای (ژیوا)</li><li>پەیمانگای (میلان)</li></ul><div class="nm"><small>مامۆستا</small><b>م. ڕزگار سعید</b></div></div>
<div class="soc"><div class="row"><div class="pill">@@FB@@ Rzgar Saeed</div><div class="pill">@@SN@@ Rzgar Saeed <small>(rzgarfizia)</small></div></div>
<div class="row"><div class="pill ph"><span class="ic"><span>@@WA@@</span><span>@@TG@@</span><span>@@VB@@</span></span><span>@@PHONE@@</span></div></div></div>
</div></body></html>'''

# ----------------------------------------------------------------------------------------------- contents page (page 2)
TOC = '''<!doctype html><html lang="ckb" dir="rtl"><head><meta charset="utf-8"><style>
@@BASE@@
@page{size:A4;margin:17.5mm 14.5mm 17.2mm 14.5mm}
.t{@@VARS@@;color:#17233d;zoom:@@TZ@@}
.t h1{margin:0 0 3.5mm;text-align:center;font-size:34px;font-weight:900;color:var(--a);background:var(--soft);border:1.6pt solid var(--b);border-inline-start:8px solid var(--gold);border-inline-end:8px solid var(--gold);border-radius:14px;padding:.05em 0}
.sec{margin:0 0 3.2mm;break-inside:avoid}
.sh{display:flex;align-items:center;gap:3mm;font-size:19px;font-weight:900;padding:.1em .5em;background:var(--soft);border-radius:10px;border-inline-start:6px solid var(--b)}
.bd{background:var(--a);color:#fff;border-radius:8px;padding:.0em .7em;white-space:nowrap;font-size:16px}
.st{white-space:nowrap}
.ls{margin:.2em 1.6em 0 0}
.l{display:flex;align-items:baseline;gap:2mm;font-size:16.5px;font-weight:700;line-height:1.75}
.l .n{color:var(--a);font-weight:900;white-space:nowrap}
.dots{flex:1;border-bottom:1.6px dotted var(--b);height:.7em;min-width:10mm}
.pn{font:800 15px "Vazirmatn",sans-serif;color:var(--a);min-width:8mm;text-align:left;direction:ltr}
.sh .pn{font-size:17px}
</style></head><body><div class="t"><h1>پێڕست</h1>@@ROWS@@</div></body></html>'''

# ----------------------------------------------------------------------------------------------- page template: frame, header, footer
TPL = '''<!doctype html><html lang="ckb" dir="rtl"><head><meta charset="utf-8"><style>
@@BASE@@
.pg{@@VARS@@;position:relative;width:210mm;height:297mm;overflow:hidden;break-after:page;background:#fff}
.pg:before{content:"";position:absolute;inset:0;background:radial-gradient(110mm 70mm at 100% 0,color-mix(in srgb,var(--b) 8%,transparent),transparent 70%),radial-gradient(110mm 70mm at 0 100%,color-mix(in srgb,var(--gold) 10%,transparent),transparent 70%)}
.f1{position:absolute;top:7mm;bottom:7mm;left:calc(var(--tl) - 4mm);right:calc(var(--tr) - 4mm);border:1.3pt solid var(--b);border-radius:2.6mm}
.f2{position:absolute;top:8.3mm;bottom:8.3mm;left:calc(var(--tl) - 2.7mm);right:calc(var(--tr) - 2.7mm);border:.45pt solid var(--a);border-radius:1.6mm}
.hd{position:absolute;top:9.7mm;left:var(--tl);right:var(--tr);height:6.2mm;display:flex;align-items:center;gap:3mm;direction:rtl;font-weight:900;font-size:12.5px;color:var(--a);border-bottom:1.1pt solid var(--b);padding-bottom:.6mm}
.hd .t{white-space:nowrap}.hd .m{color:#17233d;white-space:nowrap}.hd .sp{flex:1}.hd .r{font-size:11.5px;color:#55627f;font-weight:800;white-space:nowrap}
.hd .bd{background:var(--gold);color:#17233d;border-radius:99px;padding:0 .8em;font-size:11.5px}
.ft{position:absolute;bottom:9.5mm;left:var(--tl);right:var(--tr);height:6.2mm;border-top:1.1pt solid var(--b);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:12px;color:var(--a);padding-top:.4mm}
.num{position:absolute;left:0;top:50%;transform:translateY(-44%);min-width:8mm;height:6mm;padding:0 2.4mm;border-radius:99px;background:var(--a);color:#fff;font:800 12.5px "Vazirmatn",sans-serif;display:flex;align-items:center;justify-content:center}
.dm{position:absolute;top:50%;width:1.7mm;height:1.7mm;background:var(--gold);transform:translateY(-50%) rotate(45deg)}
</style></head><body>@@PAGES@@</body></html>'''

def page_html(no, mid, pp=None, numbered=True, blank=False):
    """numbered=False: no page number (contents page); blank=True: an empty filler page (frame only) that keeps the next part on an odd page"""
    tl, tr = margins(no)
    pv = f';--a:{pp["a"]};--b:{pp["b"]};--soft:{pp["soft"]};--soft2:{pp["soft2"]};--ink:{pp["ink"]}' if pp else ''
    if blank:
        return f'<div class="pg" style="--tl:{tl}mm;--tr:{tr}mm{pv}"><div class="f1"></div><div class="f2"></div></div>'
    num = f'<span class="num">{no}</span>' if numbered else ''
    return (f'<div class="pg" style="--tl:{tl}mm;--tr:{tr}mm{pv}"><div class="f1"></div><div class="f2"></div>'
            f'<div class="hd"><span class="t">فیزیا : {GN}</span><span class="sp"></span>{mid}<span class="sp"></span><span class="r">ئامادەکردنی م. ڕزگار سعید</span></div>'
            f'<div class="ft">{FT}{num}</div></div>')

def fill(t, **kw):
    t = t.replace('@@BASE@@', BASECSS).replace('@@VARS@@', VARS)
    for k, v in kw.items(): t = t.replace(f'@@{k}@@', v)
    return t

async def render_pdf(br, htmlfile, pdffile, wait=500, **kw):
    pg = await br.new_page()
    await pg.goto(f'{BASE}/export/tmp/{os.path.basename(htmlfile)}'); await pg.wait_for_timeout(wait)
    await pg.pdf(path=pdffile, width='210mm', height='297mm', print_background=True, prefer_css_page_size=True)
    await pg.close()

def marker_pages(pdf, n_les):
    """page index (0-based, inside this pdf) of every lesson: found through the invisible text markers"""
    r = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')
    pos = {}
    for i, t in enumerate(r):
        for m in re.finditer(r'zqL(\d+)zq', t):
            pos.setdefault(int(m.group(1)), i)
    return pos

def slide(pno):
    """the flowed column is centred; slide it so the binding side of page pno gets the wider margin"""
    tl, tr = margins(pno)
    dx = (tl - tr) / 2                                    # >0: the left margin is the bigger one -> content moves right
    return Transformation().translate(tx=dx * 72 / 25.4, ty=0)

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        parts = []
        for sid in secs:
            pg = await br.new_page(viewport={'width': 760, 'height': 1000})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(f'{BASE}/export/print.html?sec={sid}&grade={grade}&z={ZOOM}&pa={partpal.part(grade, sid)["a"][1:]}&pb={partpal.part(grade, sid)["b"][1:]}&ps={partpal.part(grade, sid)["soft"][1:]}' + (f'&from={RFROM}' if RFROM else '') + (f'&to={RTO}' if RTO else ''))
            await pg.wait_for_function('window.READY===1', timeout=240000)
            f = f'{HERE}/out/_c_{TAG}_{sid}.pdf'
            await pg.pdf(path=f, format='A4', print_background=True, prefer_css_page_size=True)
            await pg.close()
            n = len(PdfReader(f).pages)
            parts.append((sid, f, n))
            print(sid, n, 'pages', errs[:3])
        whole = not NOCOVER
        first_no = 1                                          # the cover and the contents carry no number: the first part is page 1
        # ---- page numbers of the parts and the lessons (for the contents page)
        starts, rows = {}, []
        no = first_no
        plan = []                                             # physical order after the contents page: ('blank', number, part before) | ('part', sid, k, number)
        for sid, f, n in parts:
            if whole and plan and no % 2 == 0:                # every new part starts on an ODD page (spiral binding / double-sided print): an empty page fills the gap
                plan.append(('blank', no, prev)); no += 1
            starts[sid] = no
            prev = sid
            for k in range(n): plan.append(('part', sid, k, no + k))
            les = lessons_of(sid)
            mp = marker_pages(f, len(les)) if whole else {}
            kick, sub = kick_of(sid)
            rows.append((sid, kick, sub, no, [(num, title, no + mp.get(i, 0)) for i, (num, title) in enumerate(les)]))
            no += n
        print('part starts', {k: v for k, v in starts.items()}, 'blank pages', sum(1 for it in plan if it[0] == 'blank'))
        pages_cover = []
        if whole:
            lines = []
            for sid, kick, sub, pn, ls in rows:
                lines.append(f'<div class="sec" style="--a:{partpal.part(grade, sid)["a"]};--b:{partpal.part(grade, sid)["b"]};--soft:{partpal.part(grade, sid)["soft"]}"><div class="sh"><span class="bd">{html.escape(kick)}</span><span class="st">{html.escape(sub)}</span><i class="dots"></i><span class="pn">{pn}</span></div><div class="ls">' +
                             ''.join(f'<div class="l"><span class="n">{("بەندی <bdi dir=ltr>(" + num + ")</bdi>") if num else ""}</span><span>{html.escape(title)}</span><i class="dots"></i><span class="pn">{pg}</span></div>' for num, title, pg in ls) + '</div></div>')
            for tz in [round(1.0 - .02 * i, 2) for i in range(0, 21)]:         # the contents must stay on ONE page (a longer list is shrunk)
                open(f'{HERE}/tmp/toc_{TAG}.html', 'w').write(fill(TOC, ROWS=''.join(lines), TZ=str(tz)))
                await render_pdf(br, f'toc_{TAG}.html', f'{HERE}/out/_toc_{TAG}.pdf')
                if len(PdfReader(f'{HERE}/out/_toc_{TAG}.pdf').pages) == 1: break
            print('contents zoom', tz)
            cv = fill(COVER, GN=GN, P=''.join(f'<p>{html.escape(t)}</p>' for t in INTRO[grade]) + '<p class="w">بەهیوای سەرکەوتن...</p>',
                      PHONE=PHONE, FB=ico('fb', 40), SN=ico('sn', 40), WA=ico('wa', 40), TG=ico('tg', 40), VB=ico('vb', 40))
            open(f'{HERE}/tmp/cover_{TAG}.html', 'w').write(cv)
            await render_pdf(br, f'cover_{TAG}.html', f'{HERE}/out/_cover_{TAG}.pdf', 700)
            os.system(f'pdftoppm -r 150 -png -singlefile "{HERE}/out/_cover_{TAG}.pdf" "{HERE}/out/cover_{grade}"')   # the same cover as an image for the Word book
        pages = []
        if whole:
            pages.append(page_html(2, '<span class="m">پێڕست</span>', numbered=False))
        mids = {}
        for sid, f, n in parts:
            kick, sub = kick_of(sid)
            mids[sid] = f'<span class="bd">{html.escape(kick)}</span><span class="m">{html.escape(sub)}</span>'
        for it in plan:
            if it[0] == 'blank': pages.append(page_html(it[1], '', partpal.part(grade, it[2]), blank=True))
            else: pages.append(page_html(it[3], mids[it[1]], partpal.part(grade, it[1])))
        open(f'{HERE}/tmp/tpl_{TAG}.html', 'w').write(fill(TPL, PAGES=''.join(pages)))
        await render_pdf(br, f'tpl_{TAG}.html', f'{HERE}/out/_tpl_{TAG}.pdf', 800)
        await br.close()
    T = PdfReader(f'{HERE}/out/_tpl_{TAG}.pdf')
    w = PdfWriter()
    ti = 0
    if whole:
        for cp in PdfReader(f'{HERE}/out/_cover_{TAG}.pdf').pages: w.add_page(cp)
        tp = T.pages[0]; tp.merge_transformed_page(PdfReader(f'{HERE}/out/_toc_{TAG}.pdf').pages[0], slide(2)); w.add_page(tp); ti = 1
    readers = {sid: PdfReader(f) for sid, f, n in parts}
    for it in plan:
        tpl = T.pages[ti]
        if it[0] == 'part': tpl.merge_transformed_page(readers[it[1]].pages[it[2]], slide(it[3]))
        w.add_page(tpl)
        ti += 1
    w.compress_identical_objects(remove_identicals=True, remove_orphans=True)
    w.write(out + '.tmp')
    os.system(f'qpdf --object-streams=generate --compress-streams=y --recompress-flate --compression-level=9 "{out}.tmp" "{out}" && rm -f "{out}.tmp"')
    print('written', out, len(PdfReader(out).pages), 'pages')
asyncio.run(main())
