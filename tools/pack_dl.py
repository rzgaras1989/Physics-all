"""Encrypts the finished PDF / Word downloads of a grade into <app>/d/ and writes d/index.bin.
Usage: PA_KEY=<base64 key> python3 pack_dl.py <dl_dir> <app_dir> <grade>   (dl_dir holds g<grade>.pdf/.docx, g<grade>-sN[-pK].pdf/.docx, manifest_<grade>.json)"""
import base64, gzip, json, os, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
dl, app, grade = sys.argv[1], sys.argv[2], sys.argv[3]
aes = AESGCM(base64.b64decode(os.environ['PA_KEY']))
def enc(b):
    iv = os.urandom(12); return iv + aes.encrypt(iv, b, None)
os.makedirs(f'{app}/d', exist_ok=True)
man = json.load(open(f'{dl}/manifest_{grade}.json'))
GN = {'10': 'پۆلی 10', '11': 'پۆلی 11'}[grade]
def entry(file, title, fname):
    r = {'file': file, 'title': title, 'name': fname}
    for ext in ('pdf', 'docx'):
        src = f'{dl}/{file}.{ext}'
        if not os.path.exists(src): continue
        raw = open(src, 'rb').read()
        open(f'{app}/d/{file}.{ext}.bin', 'wb').write(enc(raw))
        r[ext] = len(raw)
    return r
idx = {'grade': int(grade), 'whole': entry(f'g{grade}', 'هەموو کتێبەکە', f'فیزیا {GN}'), 'sections': []}
for s in man['sections']:
    S = entry(s['file'], s['title'] + (' · ' + s['sub'] if s.get('sub') else ''), f'فیزیا {GN} - {s["title"]}')
    S['parts'] = []
    for p in s['parts']:
        short = p['title'].split(')')[0].replace('(', '').strip() if '(' in p['title'] else p['title'][:20]
        S['parts'].append(entry(p['file'], p['title'], f'فیزیا {GN} - {short}'))
    idx['sections'].append(S)
# the index of every grade (kept next to the manifests, never in the app folder) goes into one encrypted file
open(f'{dl}/index_{grade}.json', 'w').write(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
all_idx = {'grades': {}}
for g in ('10', '11'):
    f = f'{dl}/index_{g}.json'
    if os.path.exists(f): all_idx['grades'][g] = json.load(open(f))
open(f'{app}/d/index.bin', 'wb').write(enc(gzip.compress(json.dumps(all_idx, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0)))
print('packed', round(sum(os.path.getsize(f'{app}/d/{x}') for x in os.listdir(f'{app}/d')) / 1e6, 1), 'MB')
