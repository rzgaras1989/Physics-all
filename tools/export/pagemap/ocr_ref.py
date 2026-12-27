"""OCR of the picture regions of the reference PDF (his question boxes are pasted PICTURES without a text layer): /tmp/ref/ocr<g>.json  {page: [text, ...]}"""
import sys, json, io, os
os.environ['OMP_THREAD_LIMIT'] = '1'
import pymupdf, pytesseract
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
g = sys.argv[1]
pdf = f'/tmp/ref/r{g}.pdf'
n_pages = len(pymupdf.open(pdf))
def page(pn):
    d = pymupdf.open(pdf); p = d[pn - 1]; out = []
    for i in p.get_image_info():
        x0, y0, x1, y1 = i['bbox']; w, h = x1 - x0, y1 - y0
        if w > 580 and h > 800: continue
        if y0 > 795 and w < 80: continue
        if w < 40 or h < 14: continue
        pm = p.get_pixmap(dpi=200, clip=pymupdf.Rect(x0, y0, x1, y1))
        im = Image.open(io.BytesIO(pm.tobytes('png')))
        try: out.append(pytesseract.image_to_string(im, lang='ara', config='--psm 6'))
        except Exception as e: out.append('')
    return pn, out
res = {}
with ThreadPoolExecutor(2) as ex:
    for pn, out in ex.map(page, range(1, n_pages + 1)):
        res[pn] = out
        if pn % 10 == 0: print(pn, flush=True)
json.dump(res, open(f'/tmp/ref/ocr{g}.json', 'w'), ensure_ascii=False)
print('done')
