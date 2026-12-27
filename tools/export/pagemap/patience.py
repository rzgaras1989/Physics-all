import bisect, collections
def lis_pairs(pairs):
    """pairs sorted by o; longest strictly increasing subsequence by r"""
    tails, idxs, prev = [], [], [-1] * len(pairs)
    for i, (o, r) in enumerate(pairs):
        j = bisect.bisect_left(tails, r)
        if j == len(tails): tails.append(r); idxs.append(i)
        else: tails[j] = r; idxs[j] = i
        prev[i] = idxs[j - 1] if j > 0 else -1
    out, i = [], idxs[-1] if idxs else -1
    while i >= 0: out.append(pairs[i]); i = prev[i]
    return out[::-1]
def grams(s, lo, hi, K):
    d = collections.defaultdict(list)
    for i in range(lo, hi - K + 1):
        g = s[i:i + K]
        if '|' in g or '\f' in g: continue
        d[g].append(i)
    return d
def align(so, sr, Ks=(14, 10, 8, 6, 5, 4), maxdepth=6):
    anchors = []
    def rec(olo, ohi, rlo, rhi, ki):
        if ohi - olo < Ks[-1] or rhi - rlo < Ks[-1] or ki >= len(Ks): return
        K = Ks[ki]
        do, dr = grams(so, olo, ohi, K), grams(sr, rlo, rhi, K)
        pairs = sorted((v[0], dr[g][0]) for g, v in do.items() if len(v) == 1 and g in dr and len(dr[g]) == 1)
        if not pairs:
            rec(olo, ohi, rlo, rhi, ki + 1); return
        seq = lis_pairs(pairs)
        # merge runs: keep only first of consecutive overlapping grams to reduce count (still fine to keep all)
        prev_o, prev_r = olo, rlo
        for (o, r) in seq + [(ohi, rhi)]:
            if o - prev_o >= Ks[-1] and r - prev_r >= Ks[-1] and (o, r) != (ohi, rhi) or (o, r) == (ohi, rhi):
                rec(prev_o, o, prev_r, r, ki + 1)
            if (o, r) != (ohi, rhi): anchors.append((o, r, K))
            prev_o, prev_r = o + K if (o, r) != (ohi, rhi) else ohi, r + K if (o, r) != (ohi, rhi) else rhi
    rec(0, len(so), 0, len(sr), 0)
    anchors = sorted(set((o, r) for o, r, K in anchors))
    # enforce monotone
    out = []
    for o, r in anchors:
        if not out or (o > out[-1][0] and r > out[-1][1]): out.append((o, r))
    return out
class Mapper:
    def __init__(self, anchors, olen, rlen):
        self.a = [(0, 0)] + anchors + [(olen, rlen)]
        self.os = [x[0] for x in self.a]
    def __call__(self, o):
        i = bisect.bisect_right(self.os, o) - 1
        i = min(max(i, 0), len(self.a) - 2)
        (o0, r0), (o1, r1) = self.a[i], self.a[i + 1]
        if o1 == o0: return r0
        return r0 + (o - o0) * (r1 - r0) / (o1 - o0)
