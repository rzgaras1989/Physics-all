"""text of the grade-11 exercise strips (typed from the pictures) -> html with MathML.
Mini language: {…} is a formula; inside: space separated tokens; 'm/s^2 = a unit (upright, fractions for a/b);
v_x = variable with subscript; 3.0×10^8, 30.0°, +, −, =, Greek letters; a plain word in a formula is an upright text."""
import re
GREEK = set('αβγδεζηθικλμνξοπρστυφχψωΔΘΛΣΦΩ')
def mi(x, up=False, cl='mb'):
    return f'<mi{" mathvariant=\"normal\"" if up else ""} class="{cl}">{x}</mi>'
def mn(x): return f'<mn class="mb">{x}</mn>'
def mo(x): return f'<mo>{x}</mo>'

def sup(base, e): return f'<msup>{base}{e}</msup>'
def sub(base, s): return f'<msub>{base}{s}</msub>'

def unit_html(u):
    num, _, den = u.partition('/')
    def side(s):
        parts = []
        for piece in s.split('.'):
            if not piece: continue
            m = re.match(r'^([A-Za-zμΩ]+)(?:\^(-?\d+)|([²³]))?$', piece)
            if not m: parts.append(mi(piece, True)); continue
            e = m.group(2) or {'²': '2', '³': '3'}.get(m.group(3))
            b = mi(m.group(1), True)
            parts.append(sup(b, mn(e) if not (e or '').startswith('-') else f'<mrow>{mo("−")}{mn(e[1:])}</mrow>') if e else b)
        return ''.join(parts) if len(parts) == 1 else mo('·').join(parts)
    return f'<mfrac><mrow>{side(num)}</mrow><mrow>{side(den)}</mrow></mfrac>' if den else side(num)

def tok(t):
    if t.startswith("'"): return '<mspace width="0.2em"/>' + unit_html(t[1:])
    if re.fullmatch(r'[+\-−]?\d+(\.\d+)?°', t):
        sgn = '<mo>−</mo>' if t[0] in '-−' else ('<mo>+</mo>' if t[0] == '+' else '')
        return sgn + mn(re.sub(r'^[+\-−]', '', t)[:-1]) + '<mo>°</mo>'
    m = re.fullmatch(r'([+\-−]?)(\d+(?:\.\d+)?)\^(-?\d+)', t)
    if m:
        sg = {'-': '<mo>−</mo>', '−': '<mo>−</mo>', '+': '<mo>+</mo>', '': ''}[m.group(1)]
        e = m.group(3)
        ee = f'<mrow>{mo("−")}{mn(e[1:])}</mrow>' if e.startswith('-') else mn(e)
        return sg + sup(mn(m.group(2)), ee)
    m = re.fullmatch(r'([+\-−]?)(\d+(?:\.\d+)?)', t)
    if m:
        return ({'-': '<mo>−</mo>', '−': '<mo>−</mo>', '+': '<mo>+</mo>', '': ''}[m.group(1)]) + mn(m.group(2))
    if t in ('=', '+', '−', '×', '÷', '(', ')', '،', ',', '≈', '→', '<', '>', ':', '?', '≥', '≤'):
        return mo({'<': '&lt;', '>': '&gt;'}.get(t, t))
    if t == '-': return mo('−')
    if t.startswith('~'): return f'<mtext class="ku">{t[1:].replace("_", " ")}</mtext>'
    m = re.fullmatch(r'(.+?)_([^\^]+)(?:\^(.+))?', t)
    if m:
        b = tok(m.group(1))
        s = m.group(2)
        sb = f'<mn>{s}</mn>' if s.isdigit() else (f'<mi mathvariant="normal">{s}</mi>' if len(s) > 1 else f'<mi>{s}</mi>')
        r = sub(b, sb)
        return sup(r, tok(m.group(3))) if m.group(3) else r
    m = re.fullmatch(r'(.+?)\^(.+)', t)
    if m: return sup(tok(m.group(1)), tok(m.group(2)))
    if t.startswith('→'):
        return f'<mover><mi>{t[1:]}</mi><mo>→</mo></mover>'
    if t.startswith('Δ') and len(t) > 1:
        return mo('Δ') + tok(t[1:])
    if len(t) == 1 or t in GREEK: return f'<mi>{t}</mi>'
    return mi(t, True)

def M(expr):
    return '<math>' + ''.join(tok(t) for t in expr.split()) + '</math>'

def mk(s):
    """{…} formulas, **bold**, line breaks stay as <br>"""
    s = re.sub(r'\{([^{}]+)\}', lambda m: M(m.group(1)), s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    return s.replace('\n', '<br>')

def item(n, body, idg, sub=None):
    """one exercise item = a paragraph «n– text» (and optional sub-questions as separate paragraphs)"""
    out = [{'id': idg(), 't': 'p', 'a': 'j', 'h': (f'<span class="lt">{n}</span>– ' if n else '') + mk(body)}]
    for s in sub or []:
        out.append({'id': idg(), 't': 'p', 'a': 'j', 'h': mk(s)})
    return out
