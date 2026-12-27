"""boundary fix: the weak blocks (figures, short headings) at the END of a unit may belong to the NEXT page"""
import sys, json, re, fitz
from norm import norm, btext
g = sys.argv[1]
from align import load_blocks
from refine import page_sets, block_evidence
from norm import btext as _bt
pm = json.load(open(f'pm{g}.json'))
ref = {p['n']: p for p in json.load(open(f'/tmp/ref/ref{g}.json'))}
blocks = load_blocks(g)
PS = page_sets(list(ref.values()))
for b in blocks: b['rawtext'] = _bt(b['b'])
for b in blocks: b['pg'] = pm['pages'][b['id']]
doc = fitz.open(f'/tmp/ref/r{g}.pdf')
FIG = ('img', 'svg', 'anim')
def hf(raw):
    if raw['t'] in FIG: return True
    return any(hf(k) for k in raw.get('kids', []))
def has_fig(b): return hf(b['b'])
def plain(raw):
    if raw['t'] in FIG: return ''
    return norm(raw.get('h') or '') + ''.join(plain(k) for k in raw.get('kids', []))
def top_info(n):
    """(first text y, [image tops]) of reference page n"""
    pg = doc[n - 1]
    ys = [l['bbox'][1] for bl in pg.get_text('dict')['blocks'] if bl['type'] == 0 for l in bl['lines'] if len(''.join(s['text'] for s in l['spans']).strip()) >= 2 and l['bbox'][2] - l['bbox'][0] > 25]
    ys = [y for y in ys if 32 < y < 800]                            # skip the header band and the footer
    iy = [i['bbox'][1] for i in ref[n]['imgs']] if False else []
    return min(ys) if ys else 999
changed = []
byp = {}
for i, b in enumerate(blocks): byp.setdefault(b['pg'], []).append(i)
for p in sorted(byp):
    if p + 1 not in ref or p + 1 not in byp: continue
    idx = byp[p]
    nxt_top = ref[p + 1]['norm'][:260]
    prv_end = ref[p]['norm'][-260:]
    # trailing weak run
    run = []
    for i in reversed(idx):
        b = blocks[i]
        ev = block_evidence(b, PS, (p, p + 1))
        tot = max(1, ev[p][1])
        weak = len(plain(b['b'])) < 45 or b['t'] in FIG or (b['t'] in ('seq', 'grp', 'box') and len(plain(b['b'])) < 120) or max(ev[p][0], ev[p + 1][0]) < 0.5 * tot
        if not weak: break
        run.append(i)
    run.reverse()
    if not run: continue
    # decide the first block of the run that moves to p+1
    move_from = None
    for i in run:
        b = blocks[i]
        s = b['n']
        in_top = len(s) >= 6 and s in nxt_top
        in_end = len(s) >= 6 and s in prv_end
        if in_top and not in_end: move_from = i; break
    if move_from is None:
        # a figure-first page: the next page starts with a picture above its first text line
        im = ref[p + 1]['imgs']
        ft = top_info(p + 1)
        if any(a[1] < ft - 2 for a in im):
            for i in run:
                if has_fig(blocks[i]): move_from = i; break
    if move_from is not None:
        for i in idx:
            if i >= move_from: blocks[i]['pg'] = p + 1
        changed.append((p, blocks[move_from]['id'], len([i for i in idx if i >= move_from])))
print(g, 'moved', changed)
# new starts
seen = set(); starts = []; last = 0
for b in blocks:
    if b['pg'] < last: b['pg'] = last
    last = b['pg']
    if b['pg'] not in seen:
        seen.add(b['pg']); starts.append({'id': b['id'], 'sid': b['sid'], 'pg': b['pg']})
json.dump({'grade': g, 'starts': starts, 'pages': {b['id']: b['pg'] for b in blocks}}, open(f'pm{g}.fix.json', 'w'), ensure_ascii=False)
