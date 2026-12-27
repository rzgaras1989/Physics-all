"""the page frame of the PDF (rounded double frame + two soft corner tints) as a transparent full-page picture for the Word book: the same
design on every page, one picture per colour family and page side (odd / even: the binding margin alternates).
get(a, b, tl, tr) -> path of a PNG (210 x 297 mm, 200 dpi) made with the same CSS as build_pdf.py's page template."""
import os, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
GOLD = '#f2b632'
CSS = '''@page{size:210mm 297mm;margin:0}*{box-sizing:border-box}html,body{margin:0;padding:0;background:transparent}
.pg{--a:@A@;--b:@B@;--gold:@G@;--tl:@TL@mm;--tr:@TR@mm;position:relative;width:210mm;height:297mm;overflow:hidden}
.pg:before{content:"";position:absolute;inset:0;background:radial-gradient(110mm 70mm at 100% 0,color-mix(in srgb,var(--b) 8%,transparent),transparent 70%),radial-gradient(110mm 70mm at 0 100%,color-mix(in srgb,var(--gold) 10%,transparent),transparent 70%)}
.f1{position:absolute;top:7mm;bottom:7mm;left:calc(var(--tl) - 4mm);right:calc(var(--tr) - 4mm);border:1.3pt solid var(--b);border-radius:2.6mm}
.f2{position:absolute;top:8.3mm;bottom:8.3mm;left:calc(var(--tl) - 2.7mm);right:calc(var(--tr) - 2.7mm);border:.45pt solid var(--a);border-radius:1.6mm}'''


def get(a, b, tl, tr, gold=GOLD):
    a = a if a.startswith('#') else '#' + a
    b = b if b.startswith('#') else '#' + b
    key = hashlib.md5(f'{a}{b}{tl}{tr}{gold}'.encode()).hexdigest()[:8]
    os.makedirs(f'{HERE}/frames', exist_ok=True)
    out = f'{HERE}/frames/fr_{a[1:]}_{b[1:]}_{tl}_{tr}_{key}.png'
    if os.path.exists(out): return out
    from playwright.sync_api import sync_playwright
    css = CSS.replace('@A@', a).replace('@B@', b).replace('@G@', gold).replace('@TL@', str(tl)).replace('@TR@', str(tr))
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body><div class="pg"><div class="f1"></div><div class="f2"></div></div></body></html>'
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={'width': 794, 'height': 1123}, device_scale_factor=200 / 96)
        pg.set_content(html)
        pg.screenshot(path=out, omit_background=True, clip={'x': 0, 'y': 0, 'width': 793.7, 'height': 1122.5})
        br.close()
    from PIL import Image
    im = Image.open(out); im = im.resize((1654, 2339)) if im.size != (1654, 2339) else im
    im = im.convert('RGBA').quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)     # 3x smaller, no visible difference
    im.save(out, optimize=True)
    return out


if __name__ == '__main__':
    import sys
    print(get(*sys.argv[1:3], int(sys.argv[3]), int(sys.argv[4])))
