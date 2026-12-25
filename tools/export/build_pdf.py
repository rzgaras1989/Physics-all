"""print the booklet: every part is flowed as a transparent content PDF (print.html), a template PDF (frame, header, footer, page number)
is made for every page, and both are merged page by page.
usage: build_pdf.py <grade 10|11> [sections s1 s2 ...] [--out file.pdf]"""
import sys, asyncio, json, re, os, html
from playwright.async_api import async_playwright
from pypdf import PdfReader, PdfWriter
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 'http://localhost:8765'
THEME = {'s1': ('#13306d', '#2f6fbf', '#e8f0fc'), 's2': ('#0d4a47', '#1f9a8a', '#e3f5f2'), 's3': ('#35541a', '#6b9a3a', '#eef5e2'),
         's4': ('#7a3a0c', '#d9782b', '#fdf0e3'), 's5': ('#47196b', '#8a4fc4', '#f2e9fb'), 's6': ('#0c3d6b', '#2a8fd0', '#e4f2fb'),
         's7': ('#6b1130', '#c23b62', '#fbe8ee'), 'g11': ('#3d2470', '#7a55c7', '#eee8fa')}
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
secs = args or [f's{i}' for i in range(1, 8)]
GN = {'10': 'پۆلی دەیەمی زانستی', '11': 'پۆلی یازدەیەمی زانستی'}[grade]
out = out or f'{HERE}/out/physics_grade{grade}.pdf'
TAG = os.path.basename(out).replace('.pdf', '').replace(' ', '_')

def txt(h):
    return re.sub(r'\s+', ' ', re.sub(r'ـ+', '', re.sub(r'<[^>]+>', '', h or ''))).strip()

def kick_of(sid):
    d = json.load(open(f'{HERE}/data/{"g11_" if grade == "11" else ""}{sid}.json'))
    f = d['blocks'][0]
    return txt(f['kids'][0]['h']) if f.get('t') == 'box' else ''

INTRO = {'10': ['خوێندکاری ئازیز ، بەخێربێیت بۆ قۆناغی ئامادەیی.', 'پۆلی دەیەم یەکێکە لە گرنگترین قۆناغەکانی خوێندن.',
  'لە پۆلی دەیەمەوە خوێندکار ئەتوانێت بناغەیەکی باش بۆ خۆی دروست بکات کە لە ئاستەکانی دواتری خوێندن سودی لێوەرگرێت.',
  'ئەم مەلزەمەیە (پەرتووک) لە بەردەستی تۆدایە بە شێوەیەکی زۆر ئاسان و کاریگەر داڕێژراوە بۆ ئەوەی خوێندکار بنچینەیەکی زۆر باش لە وانەی «فیزیا» دروست بکات و زۆرترین سودی لێوەرگرێت.'],
  '11': ['خوێندکاری ئازیز ، بەخێربێیت بۆ پۆلی یازدەیەمی زانستی.', 'ئەم مەلزەمەیە (پەرتووک) بە شێوەیەکی ئاسان و کاریگەر داڕێژراوە بۆ ئەوەی بنچینەیەکی زۆر باش لە وانەی «فیزیا» دروست بکەیت و زۆرترین سودی لێوەرگرێت.']}
COVER = '''<!doctype html><html lang="ckb" dir="rtl"><head><meta charset="utf-8"><style>
@page{size:A4;margin:0}*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html,body{margin:0;font-family:"S Jihad","Vazirmatn","Naskh",sans-serif}
.c{position:relative;width:210mm;height:297mm;overflow:hidden;background:url(/export/assets/cov10-000.jpg) center/100% 100% no-repeat}
.q{position:absolute;top:8.2mm;left:12mm;right:12mm;height:112mm;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#1c1a2e;padding:0 6mm}
.q h1{margin:0;font-size:60px;font-weight:900;color:#13203f;line-height:1.2}.q h2{margin:.1em 0 .35em;font-size:30px;font-weight:900;color:#b3150f}
.q p{margin:.28em 0;font-size:17px;font-weight:700;line-height:1.75}.q .w{color:#c1121f;font-weight:900;margin-top:.6em}
</style></head><body><div class="c"><div class="q"><h1>فیزیا</h1><h2>@@GN@@</h2>@@P@@</div></div></body></html>'''

TPL = '''<!doctype html><html lang="ckb" dir="rtl"><head><meta charset="utf-8"><style>
@page{size:A4;margin:0}*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html,body{margin:0;padding:0;font-family:"S Jihad","Vazirmatn","Naskh",sans-serif}
.pg{position:relative;width:210mm;height:297mm;overflow:hidden;break-after:page;background:linear-gradient(160deg,var(--sa),var(--sb) 60%,var(--sa))}
.body{position:absolute;top:19mm;bottom:19mm;left:7mm;right:7mm;background:#fff;border-radius:6mm;z-index:1}
.hd{position:absolute;top:5.5mm;left:7mm;right:7mm;height:10.5mm;border-radius:99px;background:#fff;display:flex;align-items:center;gap:3mm;padding:0 5mm;direction:rtl;z-index:2;font-weight:900;font-size:13.5px;color:var(--sa)}
.hd .t{white-space:nowrap}.hd .m{color:var(--sb)}.hd .r{font-size:12px;color:#1b2240;font-weight:800}
.hd .ln{flex:1;height:1.2px;background:var(--sb);opacity:.5}
.ft{position:absolute;bottom:5.5mm;left:7mm;right:7mm;height:10.5mm;border-radius:99px;background:#fff;display:flex;align-items:center;justify-content:center;z-index:2;font-weight:900;font-size:13px;color:var(--sa)}
.num{position:absolute;left:3mm;top:50%;transform:translateY(-50%);min-width:9mm;height:7.4mm;padding:0 3mm;border-radius:99px;background:var(--sb);color:#fff;font:800 14px "Vazirmatn",sans-serif;display:flex;align-items:center;justify-content:center}
</style></head><body>@@PAGES@@</body></html>'''

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        parts = []
        for sid in secs:
            pg = await br.new_page(viewport={'width': 760, 'height': 1000})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(f'{BASE}/export/print.html?sec={sid}&grade={grade}' + (f'&from={RFROM}' if RFROM else '') + (f'&to={RTO}' if RTO else ''))
            await pg.wait_for_function('window.READY===1', timeout=240000)
            f = f'{HERE}/out/_c_{TAG}_{sid}.pdf'
            await pg.pdf(path=f, format='A4', print_background=True, prefer_css_page_size=True)
            await pg.close()
            n = len(PdfReader(f).pages)
            parts.append((sid, f, n))
            print(sid, n, 'pages', errs[:3])
        cv = f'{HERE}/tmp/cover_{TAG}.html'
        open(cv, 'w').write(COVER.replace('@@GN@@', GN).replace('@@P@@', ''.join(f'<p>{html.escape(t)}</p>' for t in INTRO[grade]) + '<p class="w">بەهیوای سەرکەوتن...</p>'))
        pg = await br.new_page()
        await pg.goto(f'{BASE}/export/tmp/cover_{TAG}.html'); await pg.wait_for_timeout(600)
        cf = f'{HERE}/out/_cover_{TAG}.pdf'
        await pg.pdf(path=cf, width='210mm', height='297mm', print_background=True, prefer_css_page_size=True)
        await pg.close()
        pages = []
        no = 1
        for sid, f, n in parts:
            th = THEME['g11' if grade == '11' else sid]
            k = html.escape(kick_of(sid))
            for _ in range(n):
                pages.append(f'<div class="pg" style="--sa:{th[0]};--sb:{th[1]}"><div class="hd"><span class="t">فیزیا : {GN}</span><span class="m t">|| {k}</span><span class="ln"></span><span class="r t">ئامادەکردنی م. ڕزگار سعید</span></div>'
                             f'<div class="body"></div><div class="ft">ئامادەیی هەڵگوردی تێکەڵ ...... پەیمانگای (ژیوا) ...... پەیمانگای (وانیار)<span class="num">{no}</span></div></div>')
                no += 1
        tp = f'{HERE}/tmp/tpl_{TAG}.html'
        open(tp, 'w').write(TPL.replace('@@PAGES@@', ''.join(pages)))
        pg = await br.new_page()
        await pg.goto(f'{BASE}/export/tmp/tpl_{TAG}.html')
        await pg.wait_for_timeout(800)
        tf = f'{HERE}/out/_tpl_{TAG}.pdf'
        await pg.pdf(path=tf, width='210mm', height='297mm', print_background=True, prefer_css_page_size=True)
        await br.close()
    T = PdfReader(tf)
    w = PdfWriter()
    if not NOCOVER:
        for cp in PdfReader(cf).pages: w.add_page(cp)
    i = 0
    for sid, f, n in parts:
        C = PdfReader(f)
        for k in range(n):
            tpl = T.pages[i]
            tpl.merge_page(C.pages[k])
            w.add_page(tpl)
            i += 1
    w.compress_identical_objects(remove_identicals=True, remove_orphans=True)
    w.write(out + '.tmp')
    os.system(f'qpdf --object-streams=generate --compress-streams=y --recompress-flate --compression-level=9 "{out}.tmp" "{out}" && rm -f "{out}.tmp"')
    print('written', out, i, 'pages')
asyncio.run(main())
