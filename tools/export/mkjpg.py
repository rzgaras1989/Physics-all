"""JPEG copies of every picture of the booklet for the print / Word export (media_jpg/<name>.jpg + list.json)"""
import os, json, glob
from PIL import Image
src = '/home/claude/build/out/media'; dst = '/home/claude/export/media_jpg'
names = []
for p in sorted(glob.glob(src + '/*.webp')):
    n = os.path.basename(p)[:-5]; names.append(n)
    q = f'{dst}/{n}.jpg'
    if os.path.exists(q) and os.path.getmtime(q) >= os.path.getmtime(p): continue
    im = Image.open(p)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3]); im = bg
    else: im = im.convert('RGB')
    if im.size[0] > 1800: im = im.resize((1800, int(im.size[1] * 1800 / im.size[0])), Image.LANCZOS)
    im.save(q, quality=90)
json.dump(names, open(f'{dst}/list.json', 'w'))
print(len(names))
