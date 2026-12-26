"""grade-11: pictures that only hold typed exercise text become real text blocks (texts in t11/k*.py), plus the
hand-made figures of grade 11 (FIG: name -> function(idg, orig) -> list of blocks)."""
import re, importlib
import m11

_T = None
def texts():
    global _T
    if _T is None:
        _T = {}
        for k in ('k1', 'k2', 'k3', 'k4', 'k5', 'k6', 'k7', 'k8'):
            try: _T.update(importlib.import_module('t11.' + k).T)
            except ModuleNotFoundError: pass
    return _T

FIG = {}                                   # hand-made figures that are not scenes (name -> function(idg, orig))

def _k6_16(idg, orig):
    """the law of gravitation in a framed box (it was a picture of typed text and two formulas)"""
    def ku(t): return f'<mtext class="ku">{t}</mtext>'
    fg = '<math display="block"><msub><mi>F</mi><mi>g</mi></msub><mo>=</mo><mi>G</mi><mfrac><mrow><msub><mi>m</mi><mn>1</mn></msub><msub><mi>m</mi><mn>2</mn></msub></mrow><msup><mi>r</mi><mn>2</mn></msup></mfrac></math>'
    w1 = '<math display="block">' + ku('هێزی کێشکردن') + '<mo>=</mo>' + ku('نەگۆڕی کێشکردنی گشتی') + '<mo>×</mo></math>'
    w2 = ('<math display="block"><mfrac><mrow>' + ku('بارستایی ١') + '<mo>×</mo>' + ku('بارستایی ٢') + '</mrow><msup>' + ku('(دووری نێوان چەقەکان)') + '<mn>2</mn></msup></mfrac></math>')
    return [{'id': idg(), 't': 'box', 'shape': 'roundRect', 'bg': '#fdf6dc', 'bd': ['#b8860b', '#e0b84a'], 'kids': [
        {'id': idg(), 't': 'p', 'a': 'c', 'h': '<span class="c" style="--cl:#8a1c1c;--cd:#ff9a9a;font-size:1.25em"><b>یاسای نیوتن بۆ کێشکردنی گشتی</b></span>'},
        {'id': idg(), 't': 'eq', 'h': fg}, {'id': idg(), 't': 'eq', 'h': w1}, {'id': idg(), 't': 'eq', 'h': w2}]}]
FIG['k6-16'] = _k6_16

REV_STYLE = '--bl:#1f497d;--bd:#1f497d;--tl:#ffffff;--td:#ffffff'
SUB = re.compile(r'^([أبجدهـوز]\.?|هـ)\.\s+(.*)$', re.S)

def heading(idg, title):
    return {'id': idg(), 't': 'h', 'lv': 2, 'h': f'<span class="bdg" style="{REV_STYLE}">{title}</span>'}

def paras(idg, items):
    out = []
    for s in items:
        if s.startswith('H|'):
            out.append(heading(idg, s[2:].strip())); continue
        m = re.match(r'^(\d+)\|\s*(.*)$', s, re.S)
        if m:
            out.append({'id': idg(), 't': 'p', 'a': 'j', 'h': f'<span class="lt">{m.group(1)}</span>– ' + m11.mk(m.group(2))}); continue
        m = re.match(r'^(أ|ب|ج|د|هـ|و|ز)\.\s+(.*)$', s, re.S)
        if m:
            out.append({'id': idg(), 't': 'p', 'a': 'j', 'h': f'<b>{m.group(1)}.</b> ' + m11.mk(m.group(2))}); continue
        out.append({'id': idg(), 't': 'p', 'a': 'j', 'h': m11.mk(s)})
    return out

def build(name, idg, orig):
    if name in FIG:
        return FIG[name](idg, orig)
    t = texts().get(name)
    if t is None: return None
    out = paras(idg, t)
    import figs11                      # an image that was both text and picture: the text first, then the redrawn picture
    if name in figs11._scenes:
        out += figs11.build(name, idg, orig) or []
    return out
