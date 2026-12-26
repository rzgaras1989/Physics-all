"""whole Word book of one grade with a contents page whose page numbers are right:
pass 1 builds the docx, LibreOffice lays it out and resolves the PAGEREF fields, pass 2 writes those numbers in as the cached values.
usage: docx_book.py <grade> <out.docx>"""
import sys, os, re, json, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
grade, out = sys.argv[1], sys.argv[2]
secs = [f'k{i}' for i in range(1, 9)] if grade == '11' else [f's{i}' for i in range(1, 8)]
def build(pages=None):
    cmd = ['python3', f'{HERE}/make_docx.py', grade] + secs + ['--out', out]
    if pages: cmd += ['--pages', pages]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-800:]); sys.exit(1)
build()
tmp = f'/tmp/lo_book{grade}'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', tmp, out], capture_output=True, timeout=1500)
pdf = f'{tmp}/{os.path.basename(out)[:-5]}.pdf'
page2 = subprocess.run(['pdftotext', '-layout', '-f', '2', '-l', '2', pdf, '-'], capture_output=True, text=True).stdout
page2 = re.sub('[\u202a-\u202e\u200e\u200f]', '', page2)
def parse_nums(text):
    return [int(m.group(1)) for m in re.finditer(r'^\s*(\d+)\s{2,}\S', text, re.M)]
def parse_nums2(text):                    # the digits of a number can come out with a gap ("1 1"), and some numbers stand alone on a line
    out = []
    for l in text.splitlines():
        m = re.match(r'^\s{0,14}([0-9](?: ?[0-9])*)(?:\s{2,}|\s*$)', l)
        if m: out.append(int(m.group(1).replace(' ', '')))
    return out
nums = parse_nums(page2)
# entries in order: for every part: the part row, then its lessons
import importlib.util
names = []
d = {}
for sid in secs:
    data = json.load(open(f'{HERE}/data/{"g11_" if grade == "11" else ""}{sid}.json'))['blocks']
    n = sum(1 for b in data if b['t'] == 'h' and b.get('lv') == 1)
    names.append(f'les_{sid}_0')
    names += [f'les_{sid}_{i}' for i in range(n)]
if len(nums) != len(names) and len(parse_nums2(page2)) == len(names): nums = parse_nums2(page2)
if len(nums) != len(names):
    print('WARNING toc numbers', len(nums), 'entries', len(names)); nums = (nums + [0] * len(names))[:len(names)]
pages = {}
for nm, v in zip(names, nums):
    pages.setdefault(nm, v)                        # the part row and its first lesson share the page
json.dump(pages, open(f'/tmp/docx_pages{grade}.json', 'w'))
build(f'/tmp/docx_pages{grade}.json')
from pypdf import PdfReader
print('docx book', out, 'LibreOffice pages', len(PdfReader(pdf).pages))
