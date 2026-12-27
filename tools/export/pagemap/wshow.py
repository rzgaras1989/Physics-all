import sys, subprocess, json, os, glob, re
# usage: wshow.py grade sec pg [pg ...]  -> LO render of our Word section next to the reference page
sys.path.insert(0,'/home/claude/export')
from PIL import Image
grade, sid = sys.argv[1], sys.argv[2]
pgs = [int(x) for x in sys.argv[3:]]
out = f'/tmp/ref/ws_{grade}_{sid}.docx'
subprocess.run(['python3', '/home/claude/export/make_docx.py', grade, sid, '--nocover', '--out', out], capture_output=True)
d = f'/tmp/ref/lo_ws_{sid}'; subprocess.run(['rm', '-rf', d]); os.makedirs(d)
subprocess.run(['soffice', f'-env:UserInstallation=file:///tmp/lo_prof_ws', '--headless', '--convert-to', 'pdf', '--outdir', d, out], capture_output=True)
pdf = f'{d}/ws_{grade}_{sid}.pdf'
first = json.load(open(f'/home/claude/export/pagemap/pm{grade}.json'))['starts']
st = [x['pg'] for x in first if x['sid'] == sid]
base = min(st)
for pg in pgs:
    i = pg - base + 1
    subprocess.run(['pdftoppm', '-r', '60', '-png', '-f', str(i), '-l', str(i), pdf, '/tmp/ref/wa'])
    subprocess.run(['pdftoppm', '-r', '60', '-png', '-f', str(pg), '-l', str(pg), f'/tmp/ref/r{grade}.pdf', '/tmp/ref/wb'])
    a = Image.open(glob.glob('/tmp/ref/wa-*.png')[0]).convert('RGB'); b = Image.open(glob.glob('/tmp/ref/wb-*.png')[0]).convert('RGB')
    im = Image.new('RGB', (a.width + b.width + 10, max(a.height, b.height)), 'white'); im.paste(a, (0, 0)); im.paste(b, (a.width + 10, 0)); im.save(f'/tmp/ref/wcmp_{grade}_{pg}.png')
    for f in glob.glob('/tmp/ref/wa-*.png') + glob.glob('/tmp/ref/wb-*.png'): os.remove(f)
print('pages', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout.split('Pages:')[1].split()[0])
