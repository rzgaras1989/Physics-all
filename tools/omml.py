# OMML (Office Math) -> MathML converter, tuned to look like Word's Cambria Math output.
import re
from html import escape

MNS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
WNS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M = '{%s}' % MNS
W = '{%s}' % WNS

ARABIC = re.compile(r'[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿‌‍]')
GREEK = re.compile(r'[Ͱ-Ͽ]')

ACCENT_MAP = {
    '̂': '^', '̇': '˙', '̈': '¨', '⃗': '→', '⃖': '←',
    '⃡': '↔', '̅': '¯', '̃': '~', '́': '´', '̀': '`',
    '̌': 'ˇ', '̆': '˘', '̿': '¯', '⃑': '⇀', '⃐': '↼',
}
OPS = set('=+-−×÷/±∓<>≤≥≠≈≡∝∴∵⇔⇒⟹⟸⟺→←↔↑↓·•∙,:;!|∥⊥∠∆∑∏∫√∞%…∘⋅∗*')
FENCES = set('()[]{}⟨⟩|‖⌊⌋⌈⌉')


def val(el, path, default=None):
    if el is None:
        return default
    x = el.find(path)
    if x is None:
        return default
    v = x.get(M + 'val')
    return default if v is None else v


def on(el, path):
    x = el.find(path) if el is not None else None
    if x is None:
        return False
    v = x.get(M + 'val')
    return v is None or v in ('1', 'on', 'true')


class Ctx:
    def __init__(self, color_fn=None):
        self.color_fn = color_fn  # w:rPr -> class/style string or ''


def run_color(r, ctx):
    if ctx.color_fn is None:
        return ''
    rpr = r.find(W + 'rPr')
    return ctx.color_fn(rpr) if rpr is not None else ''


def tokenize(text, sty, nor, cattr):
    """Split an m:t string into MathML token elements."""
    out = []
    if nor:
        # normal text: keep as mtext, but still split arabic vs latin for nicer fonts
        for part in re.findall(r'\s+|[^\s]+', text):
            if part.isspace():
                out.append(space(len(part)))
            else:
                out.append('<mtext%s>%s</mtext>' % (cattr, escape(part)))
        return out
    i = 0
    n = len(text)
    upright = sty in ('p', 'b')
    bold = sty in ('b', 'bi')
    bcls = ' class="mb"' if bold else ''
    while i < n:
        ch = text[i]
        if ch.isspace():
            j = i
            while j < n and text[j].isspace():
                j += 1
            out.append(space(j - i))
            i = j
            continue
        if ARABIC.match(ch):
            j = i
            while j < n and (ARABIC.match(text[j]) or (text[j] == ' ' and j + 1 < n and ARABIC.match(text[j + 1]))):
                j += 1
            out.append('<mtext class="ku"%s>%s</mtext>' % (cattr, escape(text[i:j])))
            i = j
            continue
        if ch.isdigit() or (ch == '.' and i + 1 < n and text[i + 1].isdigit()):
            j = i
            while j < n and (text[j].isdigit() or (text[j] in '.,' and j + 1 < n and text[j + 1].isdigit())):
                j += 1
            out.append('<mn%s%s>%s</mn>' % (cattr, bcls, escape(text[i:j])))
            i = j
            continue
        if ch.isalpha() and not ARABIC.match(ch):
            j = i
            while j < n and text[j].isalpha() and not ARABIC.match(text[j]):
                j += 1
            word = text[i:j]
            if upright:
                if len(word) == 1:
                    out.append('<mi mathvariant="normal"%s%s>%s</mi>' % (cattr, bcls, escape(word)))
                else:
                    out.append('<mi%s%s>%s</mi>' % (cattr, bcls, escape(word)))
            else:
                for c in word:
                    out.append('<mi%s%s>%s</mi>' % (cattr, bcls, escape(c)))
            i = j
            continue
        if ch == '-':
            ch = '−'
        if ch in ('°', '′', '″', '˚'):
            out.append('<mo lspace="0" rspace="0"%s>%s</mo>' % (cattr, escape(ch)))
        elif ch == '/':
            out.append('<mo lspace="0" rspace="0"%s>/</mo>' % cattr)
        elif ch in FENCES:
            out.append('<mo stretchy="false"%s>%s</mo>' % (cattr, escape(ch)))
        elif ch in OPS or not ch.isalnum():
            out.append('<mo%s>%s</mo>' % (cattr, escape(ch)))
        else:
            out.append('<mi%s>%s</mi>' % (cattr, escape(ch)))
        i += 1
    return out


def space(k):
    k = min(k, 8)
    return '<mspace width="%.2fem"></mspace>' % (0.28 * k)


def conv_children(el, ctx):
    parts = []
    for c in el:
        parts.append(conv(c, ctx))
    return ''.join(p for p in parts if p)


def row(el, ctx):
    if el is None:
        return '<mrow></mrow>'
    inner = conv_children(el, ctx)
    return '<mrow>%s</mrow>' % inner


def conv(el, ctx):
    if not isinstance(el.tag, str):
        return ''
    tag = el.tag
    if not tag.startswith(M):
        # w:r inside math etc.
        if tag == W + 'r':
            t = ''.join(x.text or '' for x in el.iter(W + 't'))
            if t.strip():
                return '<mtext>%s</mtext>' % escape(t)
        if tag in (W + 'bookmarkStart', W + 'bookmarkEnd', W + 'proofErr'):
            return ''
        # look inside (e.g., w:ins / w:smartTag)
        return conv_children(el, ctx)
    name = tag[len(M):]
    if name.endswith('Pr') or name == 'ctrlPr':
        return ''
    if name in ('oMath',):
        return conv_children(el, ctx)
    if name == 'r':
        rpr = el.find(M + 'rPr')
        sty = val(rpr, M + 'sty')
        nor = on(rpr, M + 'nor')
        if sty is None:
            sty = 'i'
        cls = run_color(el, ctx)
        cattr = cls
        text = ''.join((t.text or '') for t in el.iter(M + 't'))
        # w:br or w:tab inside math run
        toks = tokenize(text, sty, nor, cattr)
        return ''.join(toks)
    if name == 'f':
        pr = el.find(M + 'fPr')
        typ = val(pr, M + 'type', 'bar')
        num = row(el.find(M + 'num'), ctx)
        den = row(el.find(M + 'den'), ctx)
        if typ == 'lin':
            return '<mrow>%s<mo lspace="0" rspace="0">/</mo>%s</mrow>' % (num, den)
        if typ == 'noBar':
            return '<mfrac linethickness="0">%s%s</mfrac>' % (num, den)
        return '<mfrac>%s%s</mfrac>' % (num, den)
    if name == 'sSup':
        return '<msup>%s%s</msup>' % (row(el.find(M + 'e'), ctx), row(el.find(M + 'sup'), ctx))
    if name == 'sSub':
        return '<msub>%s%s</msub>' % (row(el.find(M + 'e'), ctx), row(el.find(M + 'sub'), ctx))
    if name == 'sSubSup':
        return '<msubsup>%s%s%s</msubsup>' % (row(el.find(M + 'e'), ctx), row(el.find(M + 'sub'), ctx), row(el.find(M + 'sup'), ctx))
    if name == 'sPre':
        return '<mmultiscripts>%s<mprescripts></mprescripts>%s%s</mmultiscripts>' % (
            row(el.find(M + 'e'), ctx), row(el.find(M + 'sub'), ctx), row(el.find(M + 'sup'), ctx))
    if name == 'rad':
        pr = el.find(M + 'radPr')
        e = row(el.find(M + 'e'), ctx)
        deg = el.find(M + 'deg')
        if on(pr, M + 'degHide') or deg is None or len([x for x in deg if not x.tag.endswith('Pr')]) == 0:
            return '<msqrt>%s</msqrt>' % e
        return '<mroot>%s%s</mroot>' % (e, row(deg, ctx))
    if name == 'd':
        pr = el.find(M + 'dPr')
        beg = val(pr, M + 'begChr', '(')
        end = val(pr, M + 'endChr', ')')
        sep = val(pr, M + 'sepChr', '|')
        es = el.findall(M + 'e')
        inner = ('<mo>%s</mo>' % escape(sep)).join(row(e, ctx) for e in es)
        b = '<mo>%s</mo>' % escape(beg) if beg else ''
        en = '<mo>%s</mo>' % escape(end) if end else ''
        return '<mrow>%s%s%s</mrow>' % (b, inner, en)
    if name == 'nary':
        pr = el.find(M + 'naryPr')
        ch = val(pr, M + 'chr', '∫')
        loc = val(pr, M + 'limLoc', 'subSup' if ch in '∫∬∭∮' else 'undOvr')
        sub = None if on(pr, M + 'subHide') else row(el.find(M + 'sub'), ctx)
        sup = None if on(pr, M + 'supHide') else row(el.find(M + 'sup'), ctx)
        op = '<mo largeop="true">%s</mo>' % escape(ch)
        if loc == 'undOvr':
            if sub and sup:
                op = '<munderover>%s%s%s</munderover>' % (op, sub, sup)
            elif sub:
                op = '<munder>%s%s</munder>' % (op, sub)
            elif sup:
                op = '<mover>%s%s</mover>' % (op, sup)
        else:
            if sub and sup:
                op = '<msubsup>%s%s%s</msubsup>' % (op, sub, sup)
            elif sub:
                op = '<msub>%s%s</msub>' % (op, sub)
            elif sup:
                op = '<msup>%s%s</msup>' % (op, sup)
        return '<mrow>%s%s</mrow>' % (op, row(el.find(M + 'e'), ctx))
    if name == 'acc':
        pr = el.find(M + 'accPr')
        ch = val(pr, M + 'chr', '̂')
        ch = ACCENT_MAP.get(ch, ch)
        stretch = 'true' if ch in ('→', '←', '↔', '¯', '⇀') else 'false'
        return '<mover accent="true">%s<mo stretchy="%s">%s</mo></mover>' % (row(el.find(M + 'e'), ctx), stretch, escape(ch))
    if name == 'bar':
        pr = el.find(M + 'barPr')
        pos = val(pr, M + 'pos', 'bot')
        e = row(el.find(M + 'e'), ctx)
        if pos == 'top':
            return '<mover accent="true">%s<mo stretchy="true">¯</mo></mover>' % e
        return '<munder accentunder="true">%s<mo stretchy="true">_</mo></munder>' % e
    if name == 'groupChr':
        pr = el.find(M + 'groupChrPr')
        ch = val(pr, M + 'chr', '⏟')
        pos = val(pr, M + 'pos', 'bot')
        e = row(el.find(M + 'e'), ctx)
        if pos == 'top':
            return '<mover>%s<mo stretchy="true">%s</mo></mover>' % (e, escape(ch))
        return '<munder>%s<mo stretchy="true">%s</mo></munder>' % (e, escape(ch))
    if name == 'limLow':
        return '<munder>%s%s</munder>' % (row(el.find(M + 'e'), ctx), row(el.find(M + 'lim'), ctx))
    if name == 'limUpp':
        return '<mover>%s%s</mover>' % (row(el.find(M + 'e'), ctx), row(el.find(M + 'lim'), ctx))
    if name == 'func':
        return '<mrow>%s<mo>⁡</mo>%s</mrow>' % (row(el.find(M + 'fName'), ctx), row(el.find(M + 'e'), ctx))
    if name == 'eqArr':
        rows = ''.join('<mtr><mtd>%s</mtd></mtr>' % row(e, ctx) for e in el.findall(M + 'e'))
        return '<mtable columnalign="center">%s</mtable>' % rows
    if name == 'm':
        rows = []
        for mr in el.findall(M + 'mr'):
            rows.append('<mtr>%s</mtr>' % ''.join('<mtd>%s</mtd>' % row(e, ctx) for e in mr.findall(M + 'e')))
        return '<mrow><mo>(</mo><mtable>%s</mtable><mo>)</mo></mrow>' % ''.join(rows)
    if name in ('box', 'borderBox'):
        inner = row(el.find(M + 'e'), ctx)
        if name == 'borderBox':
            return '<mrow class="mbox">%s</mrow>' % inner
        return inner
    if name == 'phant':
        pr = el.find(M + 'phantPr')
        inner = row(el.find(M + 'e'), ctx)
        if pr is not None and val(pr, M + 'show') in ('0', 'off', 'false'):
            return '<mphantom>%s</mphantom>' % inner
        return inner
    if name in ('e', 'num', 'den', 'sub', 'sup', 'deg', 'lim', 'fName'):
        return row(el, ctx)
    if name == 't':
        return '<mtext>%s</mtext>' % escape(el.text or '')
    # unknown -> children
    return conv_children(el, ctx)


def plain(el):
    """Plain-text rendering of math (for search / heuristics)."""
    return ''.join((t.text or '') for t in el.iter(M + 't'))


def omath_to_mathml(om, ctx, display=False):
    body = conv_children(om, ctx)
    d = ' display="block"' if display else ''
    return '<math%s>%s</math>' % (d, body)
