import json, sys, collections
from norm import norm, btext
L = 12
def load_blocks(grade):
    secs = [f'k{i}' for i in range(1, 9)] if grade == '11' else [f's{i}' for i in range(1, 8)]
    out = []
    for sid in secs:
        for k, b in enumerate(json.load(open(f'../data/{"g11_" if grade == "11" else ""}{sid}.json'))['blocks']):
            out.append({'sid': sid, 'k': k, 'id': b['id'], 't': b['t'], 'n': norm(btext(b)), 'b': b})
    return out
def run(grade):
    ref = json.load(open(f'/tmp/ref/ref{grade}.json'))
    blocks = load_blocks(grade)
    # page shingle index
    idx = collections.defaultdict(set)
    for pg in ref:
        s = pg['norm']
        for i in range(len(s) - L + 1): idx[s[i:i + L]].add(pg['n'])
    NP = len(ref)
    votes = []
    for b in blocks:
        s = b['n']
        v = collections.Counter(); tot = 0
        if len(s) >= L:
            step = max(1, (len(s) - L) // 30)
            for i in range(0, len(s) - L + 1, step):
                tot += 1
                pgs = idx.get(s[i:i + L], ())
                for p in pgs: v[p] += 1.0 / len(pgs) ** 0.5
        votes.append((v, tot))
    # monotone dp over start pages
    NEG = -1e9
    N = len(blocks)
    dp = [[NEG] * (NP + 2) for _ in range(N + 1)]
    bp = [[0] * (NP + 2) for _ in range(N + 1)]
    for p in range(1, NP + 1): dp[0][p] = 0
    for i in range(1, N + 1):
        v, tot = votes[i - 1]
        best, bestp = NEG, 1
        for p in range(1, NP + 1):
            if dp[i - 1][p] > best: best, bestp = dp[i - 1][p], p
            sc = (v.get(p, 0) / tot) if tot else 0.0
            dp[i][p] = best + sc - 0.0001 * 0
            bp[i][p] = bestp
    p = max(range(1, NP + 1), key=lambda q: dp[N][q])
    pages = [0] * N
    for i in range(N, 0, -1):
        pages[i - 1] = p
        p = bp[i][p]
    for b, pg, (v, tot) in zip(blocks, pages, votes):
        b['page'] = pg
        b['score'] = round((v.get(pg, 0) / tot), 2) if tot else None
    return blocks, ref
if __name__ == '__main__':
    g = sys.argv[1]
    blocks, ref = run(g)
    sc = [b['score'] for b in blocks if b['score'] is not None]
    print(len(blocks), 'with text', len(sc), 'avg', sum(sc) / len(sc), 'low(<.3)', sum(1 for s in sc if s < .3))
    json.dump([{k: v for k, v in b.items() if k not in ('b',)} for b in blocks], open(f'/tmp/ref/map{g}.json', 'w'), ensure_ascii=False)
    prev = 0
    for b in blocks[:60]: print(b['id'], b['t'], b['page'], b['score'], len(b['n']))
