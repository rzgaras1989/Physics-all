import json, sys, bisect
from norm import norm, btext
from patience import align, Mapper
from align import load_blocks
def run(grade):
    ref = json.load(open(f'/tmp/ref/ref{grade}.json'))
    blocks = load_blocks(grade)
    so, ob = [], []
    pos = 0
    for b in blocks:
        b['o0'] = pos
        so.append(b['n']); pos += len(b['n']); b['o1'] = pos
        so.append('|'); pos += 1
    so = ''.join(so)
    sr, rp = [], []
    pos = 0
    for pg in ref:
        pg['r0'] = pos
        sr.append(pg['norm']); pos += len(pg['norm']); pg['r1'] = pos
        sr.append('\f'); pos += 1
    sr = ''.join(sr)
    rstarts = [pg['r0'] for pg in ref]
    anc = align(so, sr)
    cov = sum(1 for _ in anc)
    M = Mapper(anc, len(so), len(sr))
    def page_of(r):
        i = bisect.bisect_right(rstarts, r) - 1
        return ref[max(0, min(i, len(ref) - 1))]['n']
    for b in blocks:
        b['rs'] = M(b['o0']); b['re'] = M(b['o1']) if b['o1'] > b['o0'] else b['rs']
        b['p0'] = page_of(b['rs']); b['p1'] = page_of(max(b['rs'], b['re'] - 1))
    return blocks, ref, anc, so, sr
if __name__ == '__main__':
    g = sys.argv[1]
    blocks, ref, anc, so, sr = run(g)
    print('anchors', len(anc), 'o len', len(so), 'r len', len(sr))
    ocov = set()
    import collections
    print('blocks spanning pages', sum(1 for b in blocks if b['p1'] != b['p0'] and b['n']))
    cnt = collections.Counter(b['p0'] for b in blocks)
    print('pages with no block start:', [p['n'] for p in ref if cnt[p['n']] == 0][:60])
