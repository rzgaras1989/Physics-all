"""page-parity Word calibration: for every unit (= one page of the reference book) the largest text size factor z with which LibreOffice lays the unit on ONE page.
usage: calibrate_docx.py <grade> [sections...]    -> writes pagemap/zw<grade>.json  (read by make_docx.py)"""
import sys, os, json, re, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor
HERE = '/home/claude/export'
grade = sys.argv[1]
secs = sys.argv[2:] or ([f'k{i}' for i in range(1, 9)] if grade == '11' else [f's{i}' for i in range(1, 8)])
ZWF = f'{HERE}/pagemap/zw{grade}.json'
CNT = f'/tmp/cal_cnt_{grade}.json'
import glob
for _f in glob.glob(CNT + '_*'): os.remove(_f)
FACT = [1.15, 1.07, 1.0, 0.93, 0.86, 0.79, 0.72, 0.64, 0.55, 0.45]
MARGIN = 0.965
# 1. the Chrome fits (z, fz, tight) of every unit
base = {}
for sid in secs:
    subprocess.run(['python3', f'{HERE}/pagemap/probe.py', grade, sid], capture_output=True, text=True, cwd=f'{HERE}/pagemap')
    for u in json.load(open(f'/tmp/ref/units_{grade}_{sid}.json')):
        base[str(u['pg'])] = dict(sid=sid, zp=u['z'], fz=u.get('fz', 1), tight=u.get('tight', False))
print('units', len(base), flush=True)
fit = {}                                                       # pg -> the settings with which the unit fits on ONE page
def run(args):
    sid, f, tag = args
    out = f'/tmp/cal_{grade}_{sid}_{tag}.docx'
    env = dict(os.environ, UMARK='1', CALPAD='6', CNTFILE=f'{CNT}_{sid}', ZWFILE=f'/tmp/zw_cal_{grade}_{f}.json')   # real formulas (OMML) in; 6 mm safety strip: real Word sets formulas a little taller than LibreOffice
    r = subprocess.run(['python3', f'{HERE}/make_docx.py', grade, sid, '--nocover', '--out', out], capture_output=True, text=True, env=env)
    if r.returncode: print(r.stderr[-400:]); return sid, f, {}
    d = f'/tmp/lo_cal_{grade}_{sid}_{tag}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    subprocess.run(['soffice', f'-env:UserInstallation=file:///tmp/lo_prof_{grade}_{sid}_{tag}', '--headless', '--convert-to', 'pdf', '--outdir', d, out], capture_output=True, timeout=1500)
    pdf = f'{d}/{os.path.basename(out)[:-5]}.pdf'
    pages = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')
    if pages and not pages[-1].strip(): pages.pop()
    starts = {}
    for i, t in enumerate(pages):
        for m in re.finditer(r'zqU(\d+)zq', t): starts.setdefault(m.group(1), i)
    order = sorted(starts, key=lambda k: starts[k])
    res = {}
    for j, k in enumerate(order):
        end = starts[order[j + 1]] if j + 1 < len(order) else len(pages)
        res[k] = end - starts[k]
    shutil.rmtree(d, ignore_errors=True)
    return sid, f, res
# his rule: the text stays 14 pt.  The ladder of every unit: (Chrome's settings) -> tighter lines + smaller pictures (down to 50 %) -> only then the text shrinks
STAGES = [('a', 1.0, None)] + [(f'f{int(x*100)}', 1.0, x) for x in (0.85, 0.7, 0.6, 0.5)] + [(f'z{int(z*100)}', z, 0.5) for z in (0.97, 0.93, 0.89, 0.85, 0.8, 0.75, 0.7, 0.64, 0.58, 0.5, 0.45)]
for tag, zf, fzm in STAGES:
    todo = [k for k in base if k not in fit]
    if not todo: break
    zw = {}
    for k, v in base.items():
        if k in fit: zw[k] = fit[k]
        else: zw[k] = dict(z=zf, fz=(v['fz'] if fzm is None else min(v['fz'], fzm)), tight=(v['tight'] if fzm is None else True))
    json.dump(zw, open(f'/tmp/zw_cal_{grade}_{tag}.json', 'w'))
    secs2 = sorted({base[k]['sid'] for k in todo}, key=secs.index)
    with ThreadPoolExecutor(2) as ex:
        for sid, ff, res in ex.map(run, [(s, tag, tag) for s in secs2]):
            for k, span in res.items():
                if span == 1 and k in todo: fit[k] = dict(zw[k])
    print('stage', tag, 'fitted', len(fit), '/', len(base), flush=True)
final = {}
for k, v in base.items():
    z = fit.get(k)
    if z: final[k] = dict(z=round(z['z'] * (1.0 if z['z'] >= 1 else 0.97), 3), fz=z['fz'], tight=z['tight'], zp=v['zp'], ok=True)
    else: final[k] = dict(z=0.4, fz=0.5, tight=True, zp=v['zp'], ok=False)
old = json.load(open(ZWF)) if os.path.exists(ZWF) else {}
old.update(final)
json.dump(old, open(ZWF, 'w'), ensure_ascii=False, indent=0)
bad = [k for k, v in final.items() if not v['ok']]
low = [(k, v['z'], v['fz']) for k, v in final.items() if v['z'] < 0.9]
print('unit not fitting at all:', bad); print('z<0.9:', low)
