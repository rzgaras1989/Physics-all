import sys, subprocess, json, collections
from norm import norm
pdf, g = sys.argv[1], sys.argv[2]
ref = {p['n']: p['norm'] for p in json.load(open(f'/tmp/ref/ref{g}.json'))}
ours = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')
K = 6
def gr(s): return collections.Counter(s[i:i + K] for i in range(len(s) - K + 1))
R = {n: gr(s) for n, s in ref.items()}
bad = []
tot = 0
for n in range(3, len(ours) + 1):
    if n not in ref: continue
    o = gr(norm(ours[n - 1]))
    if not o: continue
    def sim(a, b): 
        inter = sum((a & b).values()); return inter / max(1, sum(a.values())), inter / max(1, sum(b.values()))
    p_, r_ = sim(o, R[n])
    f = 2 * p_ * r_ / max(1e-9, p_ + r_)
    # best other page
    best = max(((2 * (lambda x: x[0] * x[1] / max(1e-9, x[0] + x[1]))(sim(o, R[m])), m) for m in (n - 1, n + 1) if m in R), default=(0, 0))
    tot += f
    if f < 0.6 or best[0] > f: bad.append((n, round(p_, 2), round(r_, 2), round(f, 2), best))
print(g, 'avg F', round(tot / (len(ours) - 2), 3), 'pages with F<0.6 or better neighbour:', len(bad))
for b in bad: print(b)
