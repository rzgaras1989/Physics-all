"""final blocks (figures redrawn, solutions wrapped) of every section for the print / Word export: /home/claude/export/data/sN.json"""
import json, os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patches, solwrap, solcenter, prep
src = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/build/out'
dst = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/export/data'
os.makedirs(dst, exist_ok=True)
for p in sorted(glob.glob(f'{src}/s*.json') + glob.glob(f'{src}/k*.json')):
    sid = os.path.basename(p)[:-5]
    outname = ('g11_' + sid) if sid.startswith('k') else sid
    d = prep.load(p)
    d['blocks'], _ = patches.apply(d['blocks'])
    import motion; d['blocks'] = motion.apply(d['blocks'])
    d['blocks'], _ = solwrap.apply(sid, d['blocks'])
    d['blocks'] = solcenter.apply(d['blocks'])
    json.dump({'blocks': d['blocks'], 'toc': d['toc']}, open(f'{dst}/{outname}.json', 'w'), ensure_ascii=False)
    print(sid, len(d['blocks']))
