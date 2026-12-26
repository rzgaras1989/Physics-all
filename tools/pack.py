#!/usr/bin/env python3
"""Encrypt converted content (out/*.json + out/media/*.webp) into the web app.

Usage: PA_KEY=<base64 32-byte key> python3 pack.py <out_dir> <app_dir>
The key is never written into the app directory: only ciphertext is.
Format of every .bin file: 12-byte IV || AES-256-GCM ciphertext (with tag).
JSON payloads are gzip-compressed before encryption.
"""
import base64, glob, gzip, hashlib, json, os, re, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patches, solwrap, solcenter, prep

out_dir, app_dir = sys.argv[1], sys.argv[2]
key = base64.b64decode(os.environ['PA_KEY'])
assert len(key) == 32
aes = AESGCM(key)

def enc(data: bytes) -> bytes:
    iv = os.urandom(12)
    return iv + aes.encrypt(iv, data, None)

def gz(obj) -> bytes:
    return gzip.compress(json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0)

ORD = {'یەکەم': 1, 'دووەم': 2, 'سێیەم': 3, 'چوارەم': 4, 'پێنجەم': 5, 'شەشەم': 6, 'حەوتەم': 7, 'هەشتەم': 8, 'نۆیەم': 9, 'دەیەم': 10}
def txt(h):
    t = re.sub(r'<[^>]+>', '', h or '')
    t = t.replace('ـ', '').replace('‌‌', '‌')
    return re.sub(r'\s+', ' ', t).strip()

os.makedirs(f'{app_dir}/c', exist_ok=True)
os.makedirs(f'{app_dir}/m', exist_ok=True)
for f in glob.glob(f'{app_dir}/c/*.bin') + glob.glob(f'{app_dir}/m/*.bin'):
    os.remove(f)

used = set()
sections = []
digest = hashlib.sha256()
files = sorted(glob.glob(f'{out_dir}/s*.json') + glob.glob(f'{out_dir}/k*.json'), key=lambda p: (os.path.basename(p)[0] == 'k', int(re.findall(r'\d+', os.path.basename(p))[0])))
ordn = {}
for p in files:
    sid = os.path.basename(p)[:-5]
    ordn[sid] = 1 + sum(1 for q in ordn if q[0] == sid[0])
for p in files:
    sid = os.path.basename(p)[:-5]
    i = ordn[sid]
    grade = 11 if sid.startswith('k') else 10
    d = prep.load(p)
    d['blocks'], replaced = patches.apply(d['blocks'])
    import motion; d['blocks'] = motion.apply(d['blocks'])
    if replaced: print('  patched', sid, ' '.join(replaced))
    d['blocks'], nsol = solwrap.apply(sid, d['blocks'])
    import solfill; d['blocks'] = solfill.apply(d['blocks'])
    d['blocks'] = solcenter.apply(d['blocks'])
    import tidycol; d['blocks'] = tidycol.apply(d['blocks'])
    if nsol: print('  solutions hidden', sid, nsol)
    def media_of(arr):
        for b in arr:
            if b.get('t') == 'img' and b.get('m'): used.add(b['m'])
            media_of(b.get('kids', []))
            for row in b.get('rows', []) or []:
                for c in row: media_of(c.get('kids', []))
    media_of(d['blocks'])
    first = d['blocks'][0]
    kick, title = '', ''
    if first.get('t') == 'box' and len(first.get('kids', [])) >= 2:
        kick = txt(first['kids'][0].get('h'))
        title = txt(first['kids'][1].get('h'))
    num = str(ORD.get(kick.replace('بەشی', '').strip(), i))
    lessons = [txt(t['tx']) for t in d['toc'] if t['lv'] == 1]
    lessons = [re.sub(r'\(\s*(\d+)\s*-\s*(\d+)\s*\)', r'(\1-\2)', l) for l in lessons]
    sections.append({'id': sid, 'grade': grade, 'num': num, 'kicker': kick, 'title': title or kick, 'lessons': lessons,
                     'ord': i, 'blocks': len(d['blocks']), 'imgs': len(d.get('media', []))})
    blob = enc(gz({'blocks': d['blocks'], 'toc': d['toc']}))
    open(f'{app_dir}/c/{sid}.bin', 'wb').write(blob)
    digest.update(json.dumps(d['blocks'], ensure_ascii=False).encode())

idx = {'v': 1, 'sections': sections}
open(f'{app_dir}/c/index.bin', 'wb').write(enc(gz(idx)))
digest.update(json.dumps(idx, ensure_ascii=False).encode())

n = 0
for p in sorted(glob.glob(f'{out_dir}/media/*.webp')):
    name = os.path.basename(p)[:-5]
    if name not in used:
        continue
    raw = open(p, 'rb').read()
    open(f'{app_dir}/m/{name}.bin', 'wb').write(enc(raw))
    digest.update(raw)
    n += 1

# service worker with a build version covering content + app shell
for f in sorted(glob.glob(f'{app_dir}/assets/**/*', recursive=True)) + [f'{app_dir}/index.html', f'{app_dir}/manifest.webmanifest']:
    if os.path.isfile(f):
        digest.update(open(f, 'rb').read())
ver = digest.hexdigest()[:10]
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sw.template.js')).read()
open(f'{app_dir}/sw.js', 'w').write(tpl.replace('__BUILD__', ver))
print(f'sections={len(sections)} media={n} version={ver}')
for s in sections:
    print(' ', s['id'], s['num'], s['kicker'], '|', s['title'], '|', len(s['lessons']), 'lessons')
