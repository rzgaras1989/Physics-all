import pymupdf, json, sys
from norm import norm
import subprocess
def extract(pdf, out):
    d = pymupdf.open(pdf)
    TXT = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')
    pages = []
    for pn, p in enumerate(d, 1):
        txt = TXT[pn - 1] if pn - 1 < len(TXT) else ''
        imgs = []
        for i in p.get_image_info():
            x0, y0, x1, y1 = i['bbox']
            w, h = x1 - x0, y1 - y0
            if w > 580 and h > 800: continue          # the page background (frame)
            if y0 > 795 and w < 80: continue           # the number badge
            if w < 6 or h < 6: continue
            imgs.append([round(x0), round(y0), round(x1), round(y1)])
        pages.append({'n': pn, 'raw': txt, 'norm': norm(txt), 'imgs': imgs})
    json.dump(pages, open(out, 'w'), ensure_ascii=False)
    print(pdf, len(pages), sum(len(x['norm']) for x in pages))
extract('/tmp/ref/r11.pdf', '/tmp/ref/ref11.json')
extract('/tmp/ref/r10.pdf', '/tmp/ref/ref10.json')
