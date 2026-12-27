import sys, subprocess, glob, os
from PIL import Image
pdf, g, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
subprocess.run(['pdftoppm','-r','65','-png','-f',str(n),'-l',str(n),pdf,'/tmp/ref/sx'])
subprocess.run(['pdftoppm','-r','65','-png','-f',str(n),'-l',str(n),f'/tmp/ref/r{g}.pdf','/tmp/ref/sy'])
a = Image.open(glob.glob('/tmp/ref/sx-*.png')[0]).convert('RGB'); b = Image.open(glob.glob('/tmp/ref/sy-*.png')[0]).convert('RGB')
im = Image.new('RGB', (a.width + b.width + 10, max(a.height, b.height)), 'white'); im.paste(a, (0, 0)); im.paste(b, (a.width + 10, 0)); im.save(f'/tmp/ref/side_{g}_{n}.png')
for f in glob.glob('/tmp/ref/sx-*.png') + glob.glob('/tmp/ref/sy-*.png'): os.remove(f)
