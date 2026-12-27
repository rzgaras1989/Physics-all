import sys; sys.path.insert(0, "/home/claude/export")
import subprocess, json
from PIL import Image
# usage: cmp.py grade sec pg  -> side by side: our unit (as flowed in content pdf, with page index) vs reference page
grade, sid, pgn = sys.argv[1], sys.argv[2], int(sys.argv[3])
U = json.load(open(f'/tmp/ref/units_{grade}_{sid}.json'))
i = [u['pg'] for u in U].index(pgn) + 1
subprocess.run(['pdftoppm','-r','70','-png','-f',str(i),'-l',str(i),f'/tmp/ref/_c_{grade}_{sid}.pdf','/tmp/ref/cx'])
subprocess.run(['pdftoppm','-r','70','-png','-f',str(pgn),'-l',str(pgn),f'/tmp/ref/r{grade}.pdf','/tmp/ref/rx'])
import glob
a = Image.open(sorted(glob.glob('/tmp/ref/cx-*.png'))[0]).convert('RGB'); b = Image.open(sorted(glob.glob('/tmp/ref/rx-*.png'))[0]).convert('RGB')
im = Image.new('RGB', (a.width + b.width + 10, max(a.height, b.height)), 'white'); im.paste(a, (0, 0)); im.paste(b, (a.width + 10, 0)); im.save(f'/tmp/ref/cmp_{grade}_{pgn}.png')
for f in glob.glob('/tmp/ref/cx-*.png') + glob.glob('/tmp/ref/rx-*.png'):
    import os; os.remove(f)
print(i, U[i-1])
