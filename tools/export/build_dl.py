"""builds every download of one grade: whole book, every part (بەش) and every lesson (بەند) as PDF and Word -> dl/"""
import json, re, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
grade = sys.argv[1]
SECS = [f'k{i}' for i in range(1, 9)] if grade == '11' else [f's{i}' for i in range(1, 8)]
def txt(h): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h or '')).strip()
jobs, man = [], {'grade': grade, 'sections': []}
for sid in SECS:
    d = json.load(open(f'{HERE}/data/{"g11_" if grade == "11" else ""}{sid}.json'))['blocks']
    f0 = d[0]
    kick = txt(f0['kids'][0]['h']) if f0['t'] == 'box' else sid
    sub = txt(f0['kids'][1]['h']) if f0['t'] == 'box' and len(f0['kids']) > 1 else ''
    idx = [k for k, b in enumerate(d) if b['t'] == 'h' and b.get('lv') == 1]
    S = {'id': sid, 'title': kick, 'sub': sub, 'parts': []}
    jobs.append((f'g{grade}-{sid}', sid, 0, None))
    S['file'] = f'g{grade}-{sid}'
    for n, a in enumerate(idx):
        b = idx[n + 1] if n + 1 < len(idx) else None
        start = 0 if n == 0 else a              # the first lesson carries the part's title box
        name = f'g{grade}-{sid}-p{n + 1}'
        jobs.append((name, sid, start, b))
        S['parts'].append({'file': name, 'title': re.sub(r'\s+', ' ', txt(d[a]['h']).replace('−', '-'))})
    man['sections'].append(S)
json.dump(man, open(f'{HERE}/dl/manifest_{grade}.json', 'w'), ensure_ascii=False, indent=1)
def run(j):
    name, sid, a, b = j
    extra = ['--from', str(a)] + (['--to', str(b)] if b else [])
    if os.environ.get('DOCX_ONLY'): r1 = None
    else: r1 = subprocess.run(['python3', f'{HERE}/build_pdf.py', grade, sid, '--nocover', '--out', f'{HERE}/dl/{name}.pdf'] + extra, capture_output=True, text=True)
    r2 = subprocess.run(['python3', f'{HERE}/make_docx.py', grade, sid, '--nocover', '--out', f'{HERE}/dl/{name}.docx'] + extra, capture_output=True, text=True)
    ok = os.path.exists(f'{HERE}/dl/{name}.pdf') and os.path.exists(f'{HERE}/dl/{name}.docx')
    print(name, 'ok' if ok else 'FAIL', (r1.stderr[-200:] if r1 and not ok else ''), r2.stderr[-200:] if not ok else '', flush=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(run, jobs))
print('done')
