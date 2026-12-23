"""One-off generator: index-based curation (against the decrypted, patched content) -> id-based build/solzones.json.
Run:  python3 build/gen_spec.py /tmp/dec   (dir with sN.json = final blocks)"""
import json, re, sys, os
D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/dec'

W = {  # wrap (a,b[,kind]) : hide the solution of an inline-solved question behind a "شیکار" button
 's1': [(322,322),(324,325),(327,328),(335,337),(343,346),(348,349),(352,354),(356,358),(361,363),(365,366)],
 's2': [(164,169),(215,217),(260,263),(265,268),(277,277),(281,281),(285,285),(305,308),(310,311)],
 's3': [(353,359),(372,374),(389,400),(405,407)],
 's4': [(18,20),(22,23),(25,25),(78,80),(85,87),(91,94),(137,146),(149,152),(154,157),(159,163),(165,169),(171,175),
        (177,182),(184,188),(190,195),(226,233),(239,242),(244,247),(250,253),(255,259),(261,262),(264,268),(271,273),
        (281,281),(283,283),(285,285),(287,289),(291,292),(294,295),(325,329),(333,335),(337,338),(340,342),(346,347),
        (389,391),(433,433),(435,435),(437,437),(475,479),(481,482),(484,484),(486,486),(518,521),(523,524),(528,528),
        (533,533),(535,535),(537,537),(548,548)],
 's5': [(34,37),(131,131),(134,134),(207,212),(242,245),(254,257),(265,267),(280,282),(327,329),(332,333),(336,337),(340,340),
        (431,436),(438,442),(447,452),(458,463),(467,472),(477,'482'),(484,488),(493,495),(498,501),(504,507),(519,524)],
 's6': [(71,75),(82,87),(89,90),(105,107),(167,180),(193,203),(244,245),(248,248),(251,252),(281,283),(365,367),(373,378),
        (381,386),(412,427),(432,441),(472,477),(485,486),(492,493),(497,500),(517,520),(522,525),(527,528),(551,552),
        (534,534),(557,559),(565,566)],
}
WA = {  # wrap as "وەڵام" (answer-only text answers)
 's4': [(374,374),(497,497),(499,499)],
 's6': [(98,98),(100,100),(135,136),(144,144),(218,219)],
}
M = {  # merge (solIndex, a, b): leaked answer blocks right after an existing SOL are moved into it
 's2': [(298,299,302)],
 's3': [(72,73,81),(418,419,429),(431,432,442)],
 's4': [(300,301,301),(386,387,387),(539,541,541),(543,544,544)],
 's5': [(43,44,44),(46,47,47),(215,216,216),(218,219,219),(221,222,222),(224,225,225),(248,249,249),(251,252,252),
        (259,260,260),(262,263,263),(284,285,285),(454,455,455)],
 's6': [(183,184,184),(186,187,187),(189,190,190),(292,293,293),(429,430,430),(489,490,490),(531,532,532),(545,546,547)],
 's7': [(155,156,158)],
}
CUT = {  # cut a mixed paragraph (question + answer) in two:  id-index -> regex marking where the 2nd part begins
 's2': [(276, r'ب- <span')],
 's4': [(384, r'وەلام/'), (500, r'وەلام//')],
 's5': [(482, r'٥٠-')],
 's6': [(101, r'<span class="gap"></span> <span class="c" style="--cl:#ff0000;--cd:#ff7070">نزیک'),
        (102, r'     <span class="c" style="--cl:#ff0000;--cd:#ff7070">دوور')],
}
# after a cut the 2nd half has id <id>b ; entries below reference halves by ('cut', idx, 'a'|'b')
CUT_WRAP = {'s4': [(384,'b'),(500,'b')], 's6': [(101,'b'),(102,'b')]}
CUT_MERGE = {'s2': [(275, 276)]}        # sol index, cut-first-half index  -> first half moved into that SOL
# special: s5 343/344 items with inline red answers -> rebuild as p + answer button
REPL = {'s5': [(343, 344)]}

def load(s): return json.load(open(f'{D}/{s}.json'))['blocks']
def txt(b): return re.sub(r'<[^>]+>', '', b.get('h', '') or '').strip()

out = {}
for s in sorted(set(W) | set(WA) | set(M) | set(CUT) | set(REPL)):
    bl = load(s)
    ops = []
    def idx(i): return bl[i]['id']
    for i, pat in CUT.get(s, []):
        h = bl[i]['h']; m = re.search(pat, h)
        assert m, (s, i, pat)
        ops.append({'op': 'cut', 'id': idx(i), 'at': pat})
    for a, b in W.get(s, []):
        b_id = idx(a) if False else None
        if isinstance(b, str):   # 'NNN' = the first half of a cut paragraph
            bid = idx(int(b))
        else:
            bid = idx(b)
        ops.append({'op': 'wrap', 'a': idx(a), 'b': bid, 'kind': 'sol', 'label': 'شیکار'})
    for a, b in WA.get(s, []):
        ops.append({'op': 'wrap', 'a': idx(a), 'b': idx(b), 'kind': 'ans', 'label': 'وەڵام'})
    for i, half in CUT_WRAP.get(s, []):
        ops.append({'op': 'wrap', 'a': idx(i) + 'b', 'b': idx(i) + 'b', 'kind': 'ans', 'label': 'وەڵام'})
    for si, a, b in M.get(s, []):
        ops.append({'op': 'merge', 'sol': idx(si), 'a': idx(a), 'b': idx(b)})
    for si, ci in CUT_MERGE.get(s, []):
        ops.append({'op': 'merge', 'sol': idx(si), 'a': idx(ci), 'b': idx(ci)})
    for a, b in REPL.get(s, []):
        ops.append({'op': 'items', 'a': idx(a), 'b': idx(b)})
    out[s] = ops
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'solzones.json'), 'w'), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in out.items()})
