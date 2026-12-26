"""Centre the worked lines inside the «شیکار» / «وەڵام» boxes.

A solution is a stack of short formula lines (givens, law, substitution, result).  Left alone they hug the right edge
(RTL start), so the box looks lopsided.  Every `p` kid of a `sol` block that is a formula line -- it holds <math> and
is either short or mostly not Arabic text -- gets a:'c' (centre), at every depth.  `eq` kids are centred by the
renderers already.  Long explanatory sentences (Arabic prose) keep their normal alignment.
Because the flag lives in the data, the app reader, the PDF (print.js) and the Word export all read the same rule.
apply(blocks) -> blocks
"""
import html, re

AR = re.compile(r'[\u0600-\u06FF]')


def formula_line(h):
    if '<math' not in (h or ''):
        return False
    t = re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', '', h)))
    if not t:
        return False
    return len(t) < 70 or len(AR.findall(t)) / len(t) < .35


def _kids(kids):
    out = []
    for k in kids:
        k = dict(k)
        if k.get('t') == 'p' and k.get('a') is None and formula_line(k.get('h')):
            k['a'] = 'c'
        if k.get('kids'):
            k['kids'] = _kids(k['kids'])
        out.append(k)
    return out


def apply(blocks):
    out = []
    for b in blocks:
        if b.get('t') == 'sol':
            b = dict(b, kids=_kids(b.get('kids', [])))
        elif b.get('kids'):
            b = dict(b, kids=apply(b['kids']))
        out.append(b)
    return out
