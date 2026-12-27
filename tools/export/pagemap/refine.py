"""page boundaries between the reference PDF pages: coarse (patience anchors) -> refined by page-membership evidence of every block in the window"""
import sys, json, re, bisect, collections
from norm import norm, btext
from align2 import run
K = 5
NUM = re.compile(r'\d+(?:[.,]\d+)?')
def numtoks(s):
    return [t.replace(',', '.') for t in NUM.findall(s) if len(t) >= 2]
def page_sets(ref):
    out = {}
    for pg in ref:
        s = pg['norm']
        gs = collections.Counter(s[i:i + K] for i in range(len(s) - K + 1))
        raw = norm_digits(pg['raw'])
        out[pg['n']] = (gs, collections.Counter(numtoks(raw)))
    return out
def norm_digits(s):
    import unicodedata
    from norm import BIDI, DIG
    s = BIDI.sub('', s); s = unicodedata.normalize('NFKC', s); return s.translate(DIG)
def block_evidence(b, ps, pages):
    """hits of the block in each candidate page"""
    s = b['n']
    gl = [s[i:i + K] for i in range(0, max(0, len(s) - K + 1), 2)]
    toks = numtoks(norm_digits(b['rawtext']))
    res = {}
    for q in pages:
        gs, nt = ps[q]
        h = sum(1 for g in gl if g in gs)
        n = sum(1 for t in toks if t in nt) * 2           # a number is a strong hint
        res[q] = (h + n, len(gl) + 2 * len(toks))
    return res
def refine(g):
    blocks, ref, anc, so, sr = run(g)
    from align import load_blocks
    ps = page_sets(ref)
    for b in blocks:
        b['rawtext'] = btext(b['b'])
    N = len(blocks)
    pnums = [pg['n'] for pg in ref]
    # coarse page per block = p0 (start); refine boundary by boundary, front to back
    start = [b['p0'] for b in blocks]
    order = list(range(N))
    for p in range(4, pnums[-1] + 1):
        # blocks currently estimated on page p-1 or p
        idx = [i for i in order if start[i] in (p - 1, p)]
        if not idx: continue
        lo, hi = idx[0], idx[-1]
        # window: only blocks within the last/first part: take blocks whose estimate is p-1 (tail) or p (head), cap 14 each side
        prev = [i for i in idx if start[i] == p - 1][-14:]
        nxt = [i for i in idx if start[i] == p][:14]
        win = prev + nxt
        if not nxt or not prev:
            continue
        k0 = len(prev)
        ev = [block_evidence(blocks[i], ps, (p - 1, p)) for i in win]
        # d>0: belongs to p
        d = [ 10.0 * (e[p][0] - e[p - 1][0]) / max(1, e[p][1]) * min(1.0, e[p][1] / 16.0) for e in ev ]
        best, bk = None, k0
        for k in range(0, len(win) + 1):
            sc = sum(-x for x in d[:k]) + sum(x for x in d[k:]) - 0.7 * abs(k - k0)
            if best is None or sc > best + 1e-9 or (abs(sc - best) < 1e-9 and abs(k - k0) < abs(bk - k0)): best, bk = sc, k
        for j, i in enumerate(win): start[i] = p - 1 if j < bk else p
    for b, s in zip(blocks, start): b['pg'] = s
    return blocks, ref
if __name__ == '__main__':
    g = sys.argv[1]
    blocks, ref = refine(g)
    json.dump([{'id': b['id'], 'sid': b['sid'], 't': b['t'], 'pg': b['pg'], 'p0': b['p0'], 'n': len(b['n'])} for b in blocks], open(f'/tmp/ref/pg{g}.json', 'w'))
    ch = sum(1 for b in blocks if b['pg'] != b['p0'])
    print('changed by refinement', ch)
