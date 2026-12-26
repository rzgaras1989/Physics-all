"""real vector (SVG) versions of the clip-art / cartoon pictures: traced with vtracer (colours kept), cached in /home/claude/build/vt"""
import os, re, hashlib, vtracer
from PIL import Image
MEDIA = '/home/claude/build/out/media'
CACHE = '/home/claude/build/vt'
os.makedirs(CACHE, exist_ok=True)


def trace(name, up=2, speckle=8, cp=5, ld=24):
    cf = f'{CACHE}/{name}.svg'
    if os.path.exists(cf):
        return open(cf).read()
    im = Image.open(f'{MEDIA}/{name}.webp').convert('RGB')
    w, h = im.size
    im = im.resize((w * up, h * up), Image.LANCZOS)
    png = f'/tmp/_vt_{name}.png'; im.save(png)
    c = vtracer.Config.poster(); c.filter_speckle = speckle; c.color_precision = cp; c.layer_difference = ld; c.path_precision = 1
    out = f'/tmp/_vt_{name}.svg'
    c.convert_file(png, out)
    s = open(out).read()
    s = re.sub(r'<\?xml[^>]*\?>', '', s); s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<svg[^>]*>', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w * up} {h * up}" preserveAspectRatio="xMidYMid meet">', s, count=1)
    s = s.strip()
    open(cf, 'w').write(s)
    return s


def block(idg, name, orig, **kw):
    s = trace(name, **kw)
    return [{'id': idg(), 't': 'svg', 'h': s, 'w': orig.get('w') or 480}]
