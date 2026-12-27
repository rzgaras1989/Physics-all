import json, sys, collections
from align import load_blocks
def run(g):
    ref = json.load(open(f'/tmp/ref/ref{g}.json'))
    allref = ''.join(p['norm'] + '\f' for p in ref)
    gr = set(allref[i:i+12] for i in range(len(allref)-7))
    bl = load_blocks(g)
    res = []
    for b in bl:
        s = b['n']
        if len(s) < 40: b['pres'] = None; continue
        pts = [s[i:i+12] for i in range(0, len(s)-12, 3)]
        b['pres'] = sum(1 for x in pts if x in gr) / len(pts)
    return bl
if __name__ == '__main__':
    g = sys.argv[1]
    bl = run(g)
    by = collections.defaultdict(lambda: collections.Counter())
    lens = collections.defaultdict(lambda: collections.Counter())
    for b in bl:
        if b['pres'] is None: continue
        k = 'present' if b['pres'] >= .5 else ('absent' if b['pres'] < .2 else 'partial')
        by[b['sid']][k] += 1; lens[b['sid']][k] += len(b['n'])
    for sid in by: print(sid, dict(by[sid]), dict(lens[sid]))
