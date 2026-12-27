import sys, subprocess, json, collections
from norm import norm
pdf, g = sys.argv[1], sys.argv[2]
ref = {p['n']: p['norm'] for p in json.load(open(f'/tmp/ref/ref{g}.json'))}
ours = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')
K=6
def gr(s): return collections.Counter(s[i:i+K] for i in range(len(s)-K+1))
R={n:gr(s) for n,s in ref.items()}
def sim(a,b):
    if not a or not b: return 0
    return sum((a&b).values())/max(1,sum(a.values()))
prev=None
for n in range(3,len(ours)+1):
    o=gr(norm(ours[n-1]))
    if sum(o.values())<40: continue
    best=max(range(max(3,n-8),min(len(ref),n+2)+1), key=lambda m: sim(o,R.get(m,collections.Counter())))
    sh=n-best
    if sh!=prev: print('our page',n,'= ref page',best,'shift',sh, round(sim(o,R[best]),2)); prev=sh
