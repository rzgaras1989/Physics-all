"""load a converted section (out/sN.json for grade 10, out/kN.json for grade 11 → normalised)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def load(p):
    d = json.load(open(p))
    sid = os.path.basename(p)[:-5]
    if sid.startswith('k'):
        import norm11
        d = norm11.apply(sid, d)
    return d
