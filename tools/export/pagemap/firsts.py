import sys, json, difflib, collections
from align2 import run
def firsts(g):
    blocks, ref, anc, so, sr = run(g)
    # first block per page by start position inside the page, skipping empty text blocks
    byp = collections.defaultdict(list)
    for i, b in enumerate(blocks): byp[b['p0']].append(i)
    rows = []
    for pg in ref:
        p = pg['n']
        if p < 3: continue
        ids = byp.get(p, [])
        # the block that is on the page top: first block whose start >= page start; also any block that started on previous page and spans
        first = None
        for i in ids:
            if blocks[i]['n']: first = i; break
        head_ref = pg['norm'][:50]
        sim = None
        if first is not None:
            head_o = blocks[first]['n'][:50]
            sim = difflib.SequenceMatcher(None, head_ref, head_o).ratio()
        rows.append((p, first, blocks[first]['id'] if first is not None else None, round(sim, 2) if sim is not None else None, len(ids)))
    return blocks, ref, rows
if __name__ == '__main__':
    g = sys.argv[1]
    blocks, ref, rows = firsts(g)
    low = [r for r in rows if r[3] is None or r[3] < .5]
    print(len(rows), 'low sim', len(low))
    print(low[:80])
