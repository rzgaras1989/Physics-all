"""Replacement blocks for low-quality raster images: crisp SVG diagrams and real tables.

apply(section_id, blocks) replaces every img block whose media name has a patch.
All text is transcribed word-for-word from the original images.
"""
import math, re

# ------------------------------------------------------------------ MathML mini-language
OPS = {'>', '<', '&lt;', '&gt;', '=', '×', '÷', '+', '−', '-', '·', '(', ')', '،', ',', '≈', '→'}
GREEK = set('λπρμθαβγδεωΩΔ')

def _tok(t):
    if '^' in t:
        b, e = t.split('^', 1)
        return f'<msup>{_tok(b)}{_tok(e)}</msup>'
    if '_' in t and len(t) > 1:
        b, s = t.split('_', 1)
        return f'<msub>{_tok(b)}{_tok(s)}</msub>'
    if t.startswith('-') and len(t) > 1:
        return f'<mrow><mo>−</mo>{_tok(t[1:])}</mrow>'
    if t in OPS:
        return f'<mo>{ {"-": "−", "<": "&lt;", ">": "&gt;"}.get(t, t) }</mo>'
    if re.fullmatch(r'\d+(\.\d+)?', t):
        return f'<mn>{t}</mn>'
    if t.startswith('!'):
        return f'<mi mathvariant="normal">{t[1:]}</mi>'
    if re.search(r'[؀-ۿ]', t):
        return f'<mtext class="ku">{t.replace("~", " ")}</mtext>'
    if len(t) == 1:
        return f'<mi>{t}</mi>'
    return f'<mi mathvariant="normal">{t}</mi>'

UNIT = re.compile(r'^!?(?:[a-zA-Zμ]{1,4})(\^.*)?$')
def M(expr, display=False):
    toks = expr.split()
    parts = []
    for i, t in enumerate(toks):
        if i and UNIT.match(t) and (len(t.lstrip('!').split('^')[0]) > 1 or t.startswith('!')) and re.match(r'^(\d|10\^)', toks[i - 1]):
            parts.append('<mspace width="0.22em"/>')
            if not t.startswith('!'): t = '!' + t
        parts.append(_tok(t))
    inner = ''.join(parts)
    return f'<math{" display=\"block\"" if display else ""}>{inner}</math>'

def mm(text):
    """inline text with $...$ math segments"""
    return re.sub(r'\$([^$]+)\$', lambda m: M(m.group(1)), text)

# ------------------------------------------------------------------ block helpers
HEAD = ['#d6ebf5', '#123844']
class IdGen:
    def __init__(self, base): self.base, self.n = base, 0
    def __call__(self):
        self.n += 1
        return f'{self.base}x{self.n}'

def P(idg, h, a=None, **kw):
    b = {'id': idg(), 't': 'p', 'h': h}
    if a: b['a'] = a
    b.update(kw)
    return b

def table(idg, rows, head_rows=1):
    out = []
    for ri, r in enumerate(rows):
        row = []
        for c in r:
            if isinstance(c, dict):
                cell = {'kids': [P(idg, c['h'], c.get('a'))]}
                if c.get('cs'): cell['cs'] = c['cs']
                if c.get('rs'): cell['rs'] = c['rs']
            else:
                cell = {'kids': [P(idg, c)]}
            if ri < head_rows:
                cell['bg'] = HEAD
                cell['kids'][0]['h'] = f'<b>{cell["kids"][0]["h"]}</b>'
            row.append(cell)
        out.append(row)
    return {'id': idg(), 't': 'tbl', 'rows': out}

def ltr_nums(s):
    """numbers like 1-4 keep their order inside right-to-left text"""
    return re.sub(r'\d+(?:-\d+)*', lambda m: f'<bdi dir="ltr">{m.group(0)}</bdi>', s)

def caption(idg, num, title):
    return P(idg, f'<span class="tcap"><b class="tnum">{ltr_nums(num)}</b><b>{title}</b></span>', 'c')

def svg_block(idg, svg, w):
    return {'id': idg(), 't': 'svg', 'h': svg, 'w': w}

# ------------------------------------------------------------------ SVG helpers
def arrow(x1, y1, x2, y2, cls, sw=3.2, head=12, dash=False):
    ang = math.atan2(y2 - y1, x2 - x1)
    hx = x2 - head * math.cos(ang)
    hy = y2 - head * math.sin(ang)
    l = math.radians(26)
    p1 = (x2 - head * math.cos(ang - l), y2 - head * math.sin(ang - l))
    p2 = (x2 - head * math.cos(ang + l), y2 - head * math.sin(ang + l))
    d = ' stroke-dasharray="7 6"' if dash else ''
    return (f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{hx:.1f}" y2="{hy:.1f}" stroke-width="{sw}"{d}/>'
            f'<polygon class="{cls} fl" points="{x2:.1f},{y2:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"/>')

def mid_arrow(x1, y1, x2, y2, cls, sw=2.4, at=0.5, dash=False):
    """line with an arrow head placed part-way along it"""
    mx, my = x1 + (x2 - x1) * at, y1 + (y2 - y1) * at
    return (f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke-width="{sw}"{" stroke-dasharray=\"7 5\"" if dash else ""}/>'
            + arrow(x1, y1, mx, my, cls, sw=0.01, head=11).split('/>', 1)[1])

def svg(w, h, body, label=''):
    return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}" class="dg">{body}</svg>'

def sup_text(x, y, base, exp, cls, size=34, anchor='middle'):
    return (f'<text class="{cls} mt" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" direction="ltr">{base}'
            f'<tspan font-size="{size*0.66:.0f}" dy="-{size*0.42:.0f}">{exp}</tspan></text>')

# ------------------------------------------------------------------ s1: unit conversion arrows
def unit_arrows(left, top_op, top_exp, bot_op, bot_exp, right='m'):
    b = []
    b.append(f'<text class="tx mt mb" x="40" y="86" font-size="40" text-anchor="middle" font-style="italic">{left}</text>')
    b.append(f'<text class="tx mt mb" x="482" y="86" font-size="40" text-anchor="middle" font-style="italic">{right}</text>')
    b.append(arrow(92, 58, 430, 58, 'pu', sw=4.2, head=15))
    b.append(arrow(430, 90, 92, 90, 'gr', sw=4.2, head=15))
    b.append(sup_text(262, 42, f'{top_op} 10', top_exp, 'pu fl mb', 34))
    b.append(sup_text(262, 130, f'{bot_op} 10', bot_exp, 'gr fl mb', 34))
    return svg(520, 142, ''.join(b), f'{left} ↔ {right}')

UNITS = {
    's1-03': ('km', '×', '3', '÷', '3'),
    's1-04': ('mm', '×', '−3', '×', '3'),
    's1-05': ('Mm', '×', '6', '÷', '6'),
    's1-06': ('μm', '×', '−6', '×', '6'),
    's1-07': ('Gm', '×', '9', '÷', '9'),
    's1-08': ('nm', '×', '−9', '×', '9'),
    's1-09': ('cm', '×', '−2', '×', '2'),
}

def time_chain():
    b = []
    b.append('<text class="tx mt" x="34" y="92" font-size="44" text-anchor="middle" font-style="italic">h</text>')
    b.append('<text class="tx mt" x="300" y="92" font-size="44" text-anchor="middle" font-style="italic">min</text>')
    b.append('<text class="tx mt" x="566" y="92" font-size="44" text-anchor="middle" font-style="italic">s</text>')
    b.append(arrow(64, 70, 238, 70, 'gr', sw=4, head=14))
    b.append(arrow(362, 70, 540, 70, 'gr', sw=4, head=14))
    b.append(arrow(56, 112, 548, 112, 'rd', sw=4.2, head=15))
    b.append('<text class="gr fl mt" x="150" y="48" font-size="32" text-anchor="middle" direction="ltr">× 60</text>')
    b.append('<text class="gr fl mt" x="450" y="48" font-size="32" text-anchor="middle" direction="ltr">× 60</text>')
    b.append('<text class="rd fl mt" x="300" y="158" font-size="32" text-anchor="middle" direction="ltr">× 3600</text>')
    return svg(600, 172, ''.join(b), 'h → min → s')

# ------------------------------------------------------------------ s1-02: scientific method flowchart
def flowchart():
    W, BW, G, Y, BH = 960, 176, 20, 44, 178
    xs = [W - BW - i * (BW + G) for i in range(5)]  # right to left
    heads = ['( أ ) تێبینی و پرسیارکردن', '(ب) دانانی گریمانەکان', '(ج) تاقیکردنەوەی گریمانەکان', '(د) شیکردنەوەی زانیارییەکان', '( هـ ) پوختەی ئەنجامەکان']
    texts = [
        ['تێبینی بکە و', 'زانیارییەکان کۆبکەوە', 'لە بابەت پرسیارێکەوە', 'لە دیاردەیەکی', 'دیاریکراو'],
        ['گریمانەیەك دابنێ کە', 'بۆچوونەکانت ڕوون', 'بکاتەوە لە بابەت', 'دیاردەکەوە'],
        ['لە گریمانەکەت', 'بکۆڵەرەوە بەهۆی', 'تاقیکردنەوە', 'تاقیگەیییەکان'],
        ['زانیارییە', 'دەستکەوتووەکان لە', 'تاقیکردنەوەکە شی', 'بکەرەوە'],
        ['ئەنجامەکان کورت', 'بکەرەوە لەو', 'زانیاریانەی', 'دەستکەوتوون بە', 'تاقیکردنەوە'],
    ]
    b = []
    def lines(x, y, arr, cls, size, lh):
        y0 = y - (len(arr) - 1) * lh / 2
        return ''.join(f'<text class="{cls}" x="{x}" y="{y0 + i * lh + size * 0.35:.1f}" font-size="{size}" text-anchor="middle" direction="rtl">{t}</text>' for i, t in enumerate(arr))
    for i, x in enumerate(xs):
        b.append(f'<rect class="fbox" x="{x}" y="{Y}" width="{BW}" height="{BH}" rx="6"/>')
        b.append(lines(x + BW / 2, Y + BH / 2, texts[i], 'wt kt', 18.5, 31))
        b.append(f'<text class="tx kt" x="{x + BW / 2}" y="{Y - 12}" font-size="16" text-anchor="middle" direction="rtl">{heads[i]}</text>')
        if i < 4:
            b.append(arrow(x, Y + 80, xs[i + 1] + BW, Y + 80, 'ln', sw=2.4, head=11))
    xb = xs[1]  # box (ب)
    xe = xs[4]  # box (هـ)
    # middle loop: (هـ) -> reconsider -> (ب)
    my = 330
    b.append(f'<polyline class="ln" fill="none" stroke-width="2.4" points="{xe + 52},{Y + BH} {xe + 52},{my} {300},{my}"/>')
    b.append(f'<rect class="pbox" x="300" y="{my - 30}" width="330" height="60" rx="4"/>')
    b.append(f'<text class="tx kt" x="465" y="{my + 7}" font-size="20" text-anchor="middle" direction="rtl">بە گریمانەکەدا بچۆرەوە یان ڕەتی بکەرەوە</text>')
    b.append(f'<polyline class="ln" fill="none" stroke-width="2.4" points="630,{my} {xb + 70},{my} {xb + 70},{Y + BH + 12}"/>')
    b.append(arrow(xb + 70, Y + BH + 30, xb + 70, Y + BH + 2, 'ln', sw=2.4, head=11))
    b.append(lines(170, my - 46, ['ئەو دەرئەنجامانەی کە پشتگیری', 'گریمانەکە ناکات'], 'tx kt', 15.5, 22))
    # bottom: (هـ) -> prepare for scientists (و)
    by, bx, bw, bh = 400, 318, 230, 102
    b.append(f'<polyline class="ln" fill="none" stroke-width="2.4" points="{xe + 18},{Y + BH} {xe + 18},{by + 50} {bx - 14},{by + 50}"/>')
    b.append(arrow(bx - 30, by + 50, bx, by + 50, 'ln', sw=2.4, head=11))
    b.append(f'<rect class="fbox" x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6"/>')
    b.append(lines(bx + bw / 2, by + bh / 2, ['ئەنجامەکان ئامادەبکە بۆ', 'زاناکان بۆ دڵنیابوون لە', 'ڕێگەی تاقیکردنەوەی زیاترەوە'], 'wt kt', 17, 29))
    b.append(lines(bx + bw / 2, by + bh + 30, ['(و) بەردەوامبوون و داڕشتنی', 'بیردۆزەکە'], 'tx kt', 15.5, 21))
    b.append(lines(160, by + 26, ['ئەو دەرئەنجامانەی کە پشتگیری گریمانەکە', 'دەکات'], 'tx kt', 15.5, 22))
    # unsure -> back to (ب)
    b.append(f'<polyline class="ln" fill="none" stroke-width="2.4" points="{bx + bw},{by + 30} {xb + 130},{by + 30} {xb + 130},{Y + BH + 12}"/>')
    b.append(arrow(xb + 130, Y + BH + 30, xb + 130, Y + BH + 2, 'ln', sw=2.4, head=11))
    b.append(lines(670, by + 4, ['ئەو دەرئەنجامانەی کە زانایان', 'دڵنیانین لێی'], 'tx kt', 15.5, 22))
    # accepted -> theory established
    b.append(arrow(bx + bw, by + 78, 778, by + 78, 'ln', sw=2.4, head=12))
    b.append(f'<rect class="pbox" x="780" y="{by + 52}" width="{W - 782}" height="54" rx="4"/>')
    b.append(f'<text class="tx kt" x="{(780 + W) / 2}" y="{by + 86}" font-size="20" text-anchor="middle" direction="rtl">جێگیربوونی بیردۆزەکە</text>')
    b.append(lines(668, by + 108, ['ئەو ئەنجامانەی کە زاناکانی تر پەسەندیان', 'کردووە و دڵنیان لێی'], 'tx kt', 15.5, 22))
    return svg(W, 560, ''.join(b), 'هەنگاوەکانی ڕێبازی زانستی')

# ------------------------------------------------------------------ s1-12: three mass-volume graphs
def graphs():
    def plot(ox, label, ymax, yticks, pts):
        x0, y0, pw, ph = ox + 90, 178, 210, 140
        sx = pw / 6.0
        sy = ph / ymax
        b = [f'<rect class="gbg" x="{ox}" y="0" width="318" height="262" rx="8"/>']
        b.append(f'<line class="ln" x1="{x0}" y1="{y0}" x2="{x0 + pw + 8}" y2="{y0}" stroke-width="2"/>')
        b.append(f'<line class="ln" x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 - ph - 10}" stroke-width="2"/>')
        for v in [0.5 * k for k in range(1, 13)]:
            x = x0 + v * sx
            b.append(f'<line class="ln" x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y0 + (6 if v == int(v) else 3)}" stroke-width="1.4"/>')
        for v in (1, 3, 5):
            b.append(f'<text class="tx mt" x="{x0 + v * sx:.1f}" y="{y0 + 26}" font-size="16" text-anchor="middle" direction="ltr">{v}.00</text>')
        for v in yticks:
            y = y0 - v * sy
            b.append(f'<line class="ln" x1="{x0 - 6}" y1="{y:.1f}" x2="{x0}" y2="{y:.1f}" stroke-width="1.4"/>')
            lab = '0' if v == 0 else f'{v // 1000}.000'
            b.append(f'<text class="tx mt" x="{x0 - 9}" y="{y + 5:.1f}" font-size="16" text-anchor="end" direction="ltr">{lab}</text>')
        b.append(f'<text class="tx lt2" x="{x0 + pw / 2}" y="{y0 + 50}" font-size="15" text-anchor="middle" direction="ltr" font-weight="700">Volume (m<tspan dy="-6" font-size="11">3</tspan><tspan dy="6">)</tspan></text>')
        b.append(f'<text class="tx lt2" transform="translate({ox + 18} {y0 - ph / 2}) rotate(-90)" font-size="15" text-anchor="middle" direction="ltr" font-weight="700">Mass (kg)</text>')
        d = ' '.join(f'{x0 + v * sx:.1f},{y0 - m * sy:.1f}' for v, m in pts)
        b.append(f'<polyline class="curve" points="{d}" fill="none" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>')
        b.append(f'<text class="tx lt2" x="{ox + 14}" y="248" font-size="16" font-weight="800" direction="ltr">({label})</text>')
        return ''.join(b)
    a = plot(0, 'a', 8000, [0, 2000, 4000, 6000, 8000], [(0, 0), (1, 1300), (2, 2650), (3, 3950), (4, 5250), (5, 7000)])
    bb = plot(338, 'b', 10000, [0, 2000, 4000, 6000, 8000, 10000], [(0.1, 10000), (0.5, 2000), (1, 1050), (1.5, 700), (2, 480), (3, 330), (4, 250), (5, 190), (5.5, 170)])
    c = plot(676, 'c', 32000, [0, 10000, 20000, 30000], [(0.4, 0), (1, 400), (1.5, 1800), (2.2, 5000), (3, 9500), (4, 16000), (4.7, 22500), (5.5, 30000)])
    return svg(994, 262, a + bb + c, 'Mass–Volume graphs (a) (b) (c)')

# ------------------------------------------------------------------ s6-13: converging lens, six cases (computed with 1/p + 1/q = 1/f)
LENS_CASES = [
    (None, ['دۆخی ( 1 ) : تەن لە ناکۆتادایە، وێنە لە $F$ دایە.', 'جێبەجێکردن : سوتان و کون کردن بە هۆی هاوێنکۆوە.']),
    (2.6, ['دۆخی ( 2 ) : تەن لەدوای $2 f$ وەیە، وێنەی ڕاستەقینەی بچوک کراوەی هەڵگراوە و دەکەوێتە نێوان $F ، 2 f$', 'جێبەجێکردن: هاوێنەی کامێرا، هاوێنەی بیلبیلەی چاو هاوێنتەنی تەلسکۆبی ڕووناکی شکێنەرەوە.']),
    (2.0, ['دۆخی( 3 ): تەن لە $2 F$ دایە: وێنەیەکی ڕاستەقینەی هەڵگەڕاوەیە بەهەمان گەورەی تەنەکە. وە دەکەوێتە هەمان شوێنی تەنەکە.', 'جێبەجێکردن: هاوێنەی تەلسکۆبی گۆڕەپان کە وێنە هەڵدەگەڕێنێتەوە.']),
    (1.6, ['دۆخی ( 4 ) : تەن لە نێوان $2 F ، F$ وێنەی دروست بوو ڕاستەقینەی هەڵگەڕاوەی گەورەکراوە دەکەوێتە پشت $2 F$ .', 'جێبەجێکردن: وێنە جولاوەکان یان ئۆڤەرهێد، وەهاوێنتەنی میکرۆسکۆبی ئاڵۆز.']),
    (1.0, ['دۆخی ( 5 ) : تەن لە $F$ دایە: وێنە لەبێ کۆتادایە.', 'جێبەجێکردن: هاوێنەی بەکارهاتوو لە ڕووناک کردنەوە و دروستکردنی لایت و پرۆجێکتەر.']),
    (0.55, ['دۆخی ( 6 ) : تەن لە نێوان $F$ و هاوێنەکەدایە، وێنەیەکی خەیاڵی گەورەکراوی هەڵنەگەڕاوە کەدەکەوێتە هەمان دیوی تەنەکەوە.', 'جێبەجێکردن: گەورەکردن بە هۆی هاوێنکۆوە، وە هاوێن چاوی میکرۆسکۆب، وە جووت هاوێن چاو، وە تەلسکۆب.']),
]

def pencil(x, ybase, h, cls='obj'):
    """object/image arrow drawn as a pencil from the axis (ybase) of signed height h (svg units, up = negative y)"""
    top = ybase - h
    w = 9
    y1, y2 = min(ybase, top), max(ybase, top)
    tip = 13 if h > 0 else -13
    body_end = top + tip
    return (f'<rect class="{cls}" x="{x - w / 2:.1f}" y="{min(ybase, body_end):.1f}" width="{w}" height="{abs(body_end - ybase):.1f}" rx="2"/>'
            f'<polygon class="{cls}tip" points="{x - w / 2:.1f},{body_end:.1f} {x + w / 2:.1f},{body_end:.1f} {x:.1f},{top:.1f}"/>')

def lens_case(p_over_f, hobj=62):
    W, H = 600, 300
    cx, ay, f = 300, 150, 92  # lens x, axis y, focal length (svg units)
    b = []
    b.append(f'<ellipse class="lens" cx="{cx}" cy="{ay}" rx="15" ry="118"/>')
    b.append(f'<line class="ln" x1="{cx}" y1="{ay - 132}" x2="{cx}" y2="{ay + 132}" stroke-width="2.2"/>')
    b.append(f'<line class="ln" x1="8" y1="{ay}" x2="{W - 8}" y2="{ay}" stroke-width="3"/>')
    for k, lab in ((-2, '2F'), (-1, 'F'), (1, 'F'), (2, '2F')):
        x = cx + k * f
        b.append(f'<circle class="ln fl" cx="{x}" cy="{ay}" r="4.5"/>')
        b.append(f'<text class="tx mt hl" x="{x}" y="{ay + 28 if k < 0 else ay - 13}" font-size="21" text-anchor="middle" font-style="italic" direction="ltr">{lab}</text>')
    b.append(f'<text class="tx kt hl" x="70" y="{H - 12}" font-size="17" direction="rtl" text-anchor="middle">بەرامبەر هاوێنە</text>')
    b.append(f'<text class="tx kt hl" x="{W - 56}" y="24" font-size="17" direction="rtl" text-anchor="middle">پشت هاوێنە</text>')
    R = 'ray'
    def extend(x1, y1, x2, y2, xmax=W - 12):
        if x2 == x1: return x2, y2
        t = (xmax - x1) / (x2 - x1)
        y = y1 + (y2 - y1) * t
        if y > H - 8 or y < 8:
            yl = H - 8 if y > H - 8 else 8
            t = (yl - y1) / (y2 - y1)
            return x1 + (x2 - x1) * t, yl
        return xmax, y
    if p_over_f is None:
        for y in (ay - 70, ay, ay + 70):
            b.append(mid_arrow(20, y, cx, y, R, at=0.45))
            b.append(mid_arrow(cx, y, *extend(cx, y, cx + f, ay), R, at=0.55))
        b.append(f'<text class="tx kt hl" x="{cx + f}" y="{ay + 34}" font-size="17" text-anchor="middle" direction="rtl">وێنەکە</text>')
        b.append(f'<text class="tx kt hl" x="{cx - 70}" y="24" font-size="17" text-anchor="middle" direction="rtl">چەقی هاوێنە</text>')
        b.append(f'<text class="tx kt hl" x="110" y="{ay - 14}" font-size="16" text-anchor="middle" direction="rtl">تەوەرەی بنچینەیی</text>')
        return svg(W, H, ''.join(b), 'دۆخی 1')
    p = p_over_f * f
    if p_over_f < 1: hobj = 40
    ox = cx - p
    b.append(pencil(ox, ay, hobj))
    b.append(f'<text class="tx kt hl" x="{ox - 24}" y="{ay - hobj * 0.5 + 6}" font-size="17" text-anchor="middle" direction="rtl">تەن</text>')
    tx, ty = ox, ay - hobj
    # ray 1: parallel then through F (right)
    b.append(mid_arrow(tx, ty, cx, ty, R, at=0.55))
    e1 = extend(cx, ty, cx + f, ay)
    b.append(mid_arrow(cx, ty, *e1, R, at=0.45))
    # ray 2: through optical centre
    e2 = extend(tx, ty, cx, ay)
    b.append(mid_arrow(tx, ty, *e2, R, at=0.3))
    # ray 3: through F (left) then parallel (not for object at/inside F)
    if p_over_f > 1.0:
        # line from object top through left F to lens plane
        t = (cx - tx) / ((cx - f) - tx)
        yhit = ty + (ay - ty) * t
        b.append(mid_arrow(tx, ty, cx, yhit, R, at=0.45))
        b.append(mid_arrow(cx, yhit, W - 12, yhit, R, at=0.55))
    elif p_over_f < 1.0:
        # ray 3 for a virtual image: from the direction of left F through object top to the lens, then parallel
        t = (cx - (cx - f)) / (tx - (cx - f))
        yhit = ay + (ty - ay) * t
        b.append(mid_arrow(tx, ty, cx, yhit, R, at=0.5))
        b.append(mid_arrow(cx, yhit, W - 12, yhit, R, at=0.6))
        b.append(f'<line class="ray" x1="{cx - f}" y1="{ay}" x2="{tx}" y2="{ty}" stroke-width="2" stroke-dasharray="7 5"/>')
    if abs(p_over_f - 1.0) < 1e-6:
        b.append(f'<text class="tx kt hl" x="{W - 120}" y="{H - 12}" font-size="16" text-anchor="middle" direction="rtl">(وێنە لە بێکۆتادایە)</text>')
        return svg(W, H, ''.join(b), 'دۆخ')
    q = 1 / (1 / f - 1 / p)
    hi = -hobj * q / p
    ix = cx + q
    if q > 0:
        b.append(pencil(ix, ay, hi, 'img'))
        b.append(f'<text class="tx kt hl" x="{ix + 36 if ix < W - 80 else ix - 36}" y="{ay - hi * 0.5 + 6}" font-size="17" text-anchor="middle" direction="rtl">وێنەکە</text>')
    else:
        # virtual image: dashed back-extensions of refracted rays
        b.append(f'<line class="ray" x1="{cx}" y1="{ty}" x2="{ix}" y2="{ay - hi}" stroke-width="2" stroke-dasharray="7 5"/>')
        b.append(f'<line class="ray" x1="{tx}" y1="{ty}" x2="{ix}" y2="{ay - hi}" stroke-width="2" stroke-dasharray="7 5"/>')
        b.append(f'<line class="ray" x1="{cx}" y1="{ay - hi}" x2="{ix}" y2="{ay - hi}" stroke-width="2" stroke-dasharray="7 5"/>')
        b.append(pencil(ix, ay, hi, 'img vimg'))
        b.append(f'<text class="tx kt hl" x="{ix - 34}" y="{ay - hi * 0.5}" font-size="17" text-anchor="middle" direction="rtl">وێنەکە</text>')
    return svg(W, H, ''.join(b), 'دۆخ')

def lens_table(idg):
    kids = [caption(idg, 'خشتە 3-6', 'وێنەی دروست بوو لە هاوێنکۆ'), P(idg, '<b>هێڵکاری تیشك</b>', 'c')]
    cells = []
    for i, (pf, texts) in enumerate(LENS_CASES, 1):
        import sc_figs
        seq = {'id': idg(), 't': 'seq', 'kids': [sc_figs._a(idg, sc_figs.lens_case_scene(i), 520)] + [P(idg, mm(t)) for t in texts]}
        cells.append(seq)
    kids.append({'id': idg(), 't': 'grp', 'kids': cells, 'cls': 'cases'})
    return kids

# ------------------------------------------------------------------ tables
def t_s1_10(idg):
    a1 = '<span class="arith"><span>97.3</span><span>+ 5.85</span><span class="r">103.15</span></span>'
    a2 = '<span class="arith"><span>123</span><span>x 5.35</span><span class="r">658.05</span></span>'
    rows = [
        ['کرداری هەژمارکردن', 'ڕێسا', 'نموونە'],
        ['<u>کۆکردنەوە و لێکدەرکردن</u>', 'وەڵامی کۆتایی کە دەکەوێتە لای ڕاستی وێرگوڵەکە (فاریزە) هەمان ژمارە لەو خانانە لە خۆ دەگرێت کە دەکەوێتە لای ڕاستی وێرگوڵەکەوە لە پێوانەکردندا کەکەمترین ژمارەی ئەو خانانەی تێدایە.',
         f'{a1}<span class="near">بەنزیکی دەکاتە <b dir="ltr">103.2</b></span>'],
        ['<u>لێکدان و دابەشکردن</u>', 'وەڵامی کۆتایی هەمان ژمارە لە ڕەنووسە واتاییەکانی ئەو پێوانە کردنەیان تێدادەبێت کە لە کەمترین ڕەنووسی واتایی پێکهاتووە.',
         f'{a2}<span class="near">بەنزیکی دەکاتە <b dir="ltr">658</b></span>'],
    ]
    return [table(idg, rows)]

def t_s4_03(idg):
    rows = [
        ['یەکەی گەرمی', 'بڕە هاوتاکەی', 'بەکارهێنانەکانی'],
        ['جول ( J )', '<math><mn>1</mn><mspace width="0.22em"/><mi mathvariant="normal">kg</mi><mo>·</mo><mrow><mo>(</mo><mfrac><msup><mi mathvariant="normal">m</mi><mn>2</mn></msup><msup><mi mathvariant="normal">s</mi><mn>2</mn></msup></mfrac><mo>)</mo></mrow></math>', 'یەکەی وزەیە لە سیستمی SI'],
        ['کالۆری ( cal )', M('4.186 !J'), 'یەکەی گەرمیە لە سیستمی SI دا نی یە، کیمیای و فیزیایە کۆنەکان بەکاریان هێناوە'],
        ['کیلۆ کالۆری kcal', M('4.186 × 10^3 !J'), 'یەکەی پێوانی گەرمیە لە سیستمی SI دا نی یە'],
        ['گەرمۆکەی خۆراکی', M('4.186 × 10^3 !J = 1 kcal'), 'زانستی خۆراك'],
        ['یەکەی گەرمی بەریتانی Btu', M('1.055 × 10^3 !J'), 'یەکەیەکی پێوانی گەرمی بەریتانییە لە بوارەکانی ئەندازە و ساردکردنەوەو گەرم کردندا بەکاردێت.'],
    ]
    return [caption(idg, 'خشتە 1-4', 'یەکەکانی گەرمی بە جول'), table(idg, rows)]

def t_s5_03(idg):
    rng = lambda a, b: f'{M(a)}<br>{M(b)}'
    rows = [
        ['ناوی شەپۆلەکان', 'مەوداکەی', 'بەکارهێنانی'],
        ['شەپۆلی ڕادیۆیی (بێ تەل)', rng('λ > 30 cm', 'f < 1.0 × 10^9 Hz'), 'شەپۆلە ڕادیۆییەکانی AM و FM وە شەپۆلەکانی تەلەفزیۆنی.'],
        ['شەپۆلە مایکرۆییەکان (وردیلەکان)', rng('30 cm > λ > 1 mm', '1.0 × 10^9 Hz < f < 3.0 × 10^11 Hz'), 'لە ڕادارداا، لێکۆڵینەوەی گەردیلەو گەردی مادەکان، فرۆکەوانی، کەشتییەوانی، فڕنی شەپۆلە مایکرۆییەکان.'],
        ['شەپۆلی خوار سور (IR)', rng('1 mm > λ > 700 nm', '3.0 × 10^11 Hz < f < 4.3 × 10^14 Hz'), 'لەشەبەنگە گەرمییە لەراوەکان و وێنەگرتنی فۆتۆگرافی و چارەسەری فیزیایی (سروشتی) ماسولکەکانی لەش'],
        ['ڕووناکی بینراو', '<span dir="ltr" class="ltrrun">' + M('700 nm') + ' <bdi>(سور)</bdi> ' + M('> λ >') + ' ' + M('400 nm') + ' <bdi>(بنەوشی)</bdi></span><br>' + M('4.3 × 10^14 Hz < f < 7.5 × 10^14 Hz'), 'وێنەگرتنی فۆتۆگرافی، ووردبینی ڕووناکی و زانستی گەردونی بینایی.'],
        ['تیشکی سەرو وەنەوشەیی (UV)', rng('400 nm > λ > 60 nm', '7.5 × 10^14 Hz < f < 5.0 × 10^15 Hz'), 'پاکژکردنەوەی ئامێرە پزیشکیەکان، جیاکردنەوەی کانزا فلۆرییەکان.'],
        [f'تیشکی {M("!X")}', rng('60 nm > λ > 10^-4 nm', '5.0 × 10^15 Hz < f < 3.0 × 10^21 Hz'), 'پشکنینی پزیشکی بۆ ئێسقان و ددان وشانە گرنگەکان وە چارەسەرکردنی لووە شێرپەنجەیەکان'],
        ['تیشکی گاما', rng('0.1 nm > λ > 10^-5 nm', '3.0 × 10^18 Hz < f < 3.0 × 10^22 Hz'), 'لێکۆڵینەوەی کەلێنەکان لە پێکهاتەی مادە ئەستورەکان. چارەسەرکردنی نەخۆشییەکانی شێرپەنجە و بەرکەوتنی خواردن بەو تیشکانە.'],
    ]
    return [caption(idg, 'خشتەی 1-5', 'شەبەنگی شەپۆلە کارۆموگناتیسییەکان'), table(idg, rows)]

def t_s5_18(idg):
    rows = [
        ['تیشك', 'ئەو هێڵەی لە تەنەکەوە بۆ ئاوێنەکە کێشراوە', 'ئەو هێڵەی لە وێنەکەوە بۆ ئاوێنەکە کێشراوە لە دوای دانەوەی'],
        [M('1'), 'هاوڕێك بە تەوەرەی بنچینەیی', f'بە تیشکۆی {M("F")} دا تێپەڕ دەبێت'],
        [M('2'), f'بە تیشکۆی {M("F")} دا تێپەڕدەبێ', 'تەریب بە تەوەری بنچینەیی دەدرێتەوە'],
        [M('3'), f'بەچەقی کوڕی {M("C")} دا تێپەڕدەبێ', f'بەسەر خۆیدادەگەڕێتەوە بە {M("C")} دا تێپەڕ دەبێت'],
    ]
    return [table(idg, rows)]

def t_s6_12(idg):
    rows = [
        ['تیشك', 'لە تەنەوە بۆ هاوێنە', 'لە هاوێنکۆوە بۆ وێنە', 'لە هاوێنپەرتەوە بۆ وێنە'],
        ['تیشکی تەریب', 'تەریب بە تەوەرەی بنچینەیە', f'بە تیشکۆدا {M("F")} تێپەڕ دەبێت', f'لادەدات وەك لە «{M("F")}»وە هاتبێت.'],
        ['چەقەتیشك', 'بەچەقی هاوێنەکەدا تێپەڕدەبێت .', 'هەربەچەقی هاوێنەکە دا تێپەڕ دەبێت', 'هەر بە چەقی هاوێنەکەدا تێپەڕ دەبێت.'],
        ['تیشکی تیشکۆی', 'بە تیشکۆی هاوێنکۆدا تێپەڕدەبێت یان درێژکراوەکەی بە تیشکۆی هاوێنپەرتدا تێپەڕدەبێت لە ڕووەکەی تردا.', 'تەریبە بە تەوەرەی بنچینەی', 'تەریبە بە تەرەوەی بنچینەی.'],
    ]
    return [caption(idg, 'خشتە 2-6', 'بنەماکانی هێڵکاری تیشکە سەرەکییەکان'), table(idg, rows)]

# ------------------------------------------------------------------ s4 SmartArt: temperature scales hierarchy
def temp_scales():
    W, H = 640, 250
    b = []
    b.append(f'<rect class="hbox-top" x="{W/2 - 130}" y="14" width="260" height="76" rx="10"/>')
    b.append(f'<text class="tx kt" x="{W/2}" y="62" font-size="25" font-weight="700" text-anchor="middle" direction="rtl">پێوەرەکانی پلەی گەرمی</text>')
    kids = [('پلەی گەرمی سیلیزی', 'C'), ('پلەی گەرمی فەهرەنهایت', 'F'), ('پلەی گەرمی کلڤن', 'K')]
    bw, gap = 200, 12
    xs = [W - 8 - bw - i * (bw + gap) for i in range(3)]
    b.append(f'<polyline class="ln" fill="none" stroke-width="3" points="{W/2},90 {W/2},118"/>')
    b.append(f'<line class="ln" x1="{xs[2] + bw/2}" y1="118" x2="{xs[0] + bw/2}" y2="118" stroke-width="3"/>')
    for x, (name, sub) in zip(xs, kids):
        b.append(arrow(x + bw / 2, 118, x + bw / 2, 146, 'ln', sw=3, head=11))
        b.append(f'<rect class="hbox" x="{x}" y="146" width="{bw}" height="92" rx="10"/>')
        b.append(f'<text class="wt kt" x="{x + bw/2}" y="186" font-size="19.5" font-weight="700" text-anchor="middle" direction="rtl">{name}</text>')
        b.append(f'<text class="wt mt" x="{x + bw/2}" y="222" font-size="22" text-anchor="middle" direction="ltr">(<tspan font-style="italic">T</tspan><tspan font-size="15" dy="5">{sub}</tspan><tspan dy="-5">)</tspan></text>')
    return svg(W, H, ''.join(b), 'پێوەرەکانی پلەی گەرمی')

BY_ID = {'s4-0012': lambda idg: [svg_block(idg, temp_scales(), 560)]}

# ------------------------------------------------------------------ registry
def build(name, orig):
    idg = IdGen(orig['id'])
    if name in UNITS:
        return [svg_block(idg, unit_arrows(*UNITS[name]), orig.get('w', 300))]
    if name == 's1-11': return [svg_block(idg, time_chain(), orig.get('w', 420))]
    if name == 's1-02': return [svg_block(idg, flowchart(), 980)]
    if name == 's1-12': return [svg_block(idg, graphs(), 900)]
    if name == 's1-10': return t_s1_10(idg)
    if name == 's4-03': return t_s4_03(idg)
    if name == 's5-03': return t_s5_03(idg)
    if name == 's5-18': return t_s5_18(idg)
    if name == 's6-12': return t_s6_12(idg)
    if name == 's6-13': return lens_table(idg)
    if name[0] == 'k':
        import patches11
        r = patches11.build(name, idg, orig)
        if r is not None: return r
        import figs11
        return figs11.build(name, idg, orig)
    import sc_figs
    return sc_figs.build(name, idg, orig)

PHOTOS = {n: n + 'u' for n in ('s4-05', 's4-13', 's4-14', 's2-06', 's1-01', 's3-01', 's3-02', 's3-04', 's3-05', 's3-06', 's3-07', 's3-10', 's3-12', 's3-17', 's3-20', 's5-11', 's5-12', 's5-24', 's5-29', 's6-01', 's7-06')}
PHOTOS.update({n: n + 'u' for n in ('k1-14 k1-16 k1-19 k1-20 k2-64 k3-01 k3-28 k3-38 k3-50 k5-02 k5-07 k5-40 k5-28 k5-27 k6-52 k6-53 k6-54 k7-21 k7-42 k8-03 k8-36 k6-02 k6-08 k8-01 k8-23 k8-25 k8-04 k8-06').split()})
ANIM_TWINS = {'s2-03': ('covalent', 480), 's2-12': ('series', 420), 's2-13': ('parallel', 400), 's2-20': ('two', 520),
              's3-04': ('boat', 420), 's3-08': ('jack', 520), 's3-15': ('flow', 480), 's3-21': ('immerse', 300), 's3-23': ('balloon', 380), 's3-24': ('buoy', 420)}   # media name -> (animation kind, width)
_TW = None
def _twins():
    """hand-drawn SVG versions that are shown next to the original picture (old kept, new added)"""
    global _TW
    if _TW is None:
        import svg_s2, svg_s3
        _TW = dict(svg_s2.FIGS); _TW.update(svg_s3.FIGS)
    return _TW

def apply(blocks, orig_pred=None):
    """returns (new_blocks, replaced_names); orig_pred(media name) -> True keeps the original picture (used for the printed / Word book of grade 10 sections 5 and 6)"""
    done = []
    def walk(arr):
        out = []
        for b in arr:
            if b.get('t') == 'diagram' and b['id'] in BY_ID:
                r = BY_ID[b['id']](IdGen(b['id']))[0]; r['id'] = b['id']
                done.append(b['id']); out.append(r); continue
            if b.get('t') == 'img' and (b['m'] in PHOTOS or b['m'] in ANIM_TWINS):
                if b['m'] in PHOTOS:                              # a photo: only the quality is raised (3x Lanczos, light denoise, sharpening)
                    new = dict(b); new.update({'id': b['id'] + 'n', 'm': PHOTOS[b['m']]})
                    done.append(b['m'] + '+hq'); out.append(new)
                if b['m'] in ANIM_TWINS:                          # a figure that moves when it is touched (drawn live, see assets/js/anim.js)
                    kind, aw = ANIM_TWINS[b['m']]
                    nid = b['id'] + ('a' if b['m'] in PHOTOS else 'n')
                    out.append({'id': nid, 't': 'anim', 'k': kind, 'w': max(b.get('w') or 0, aw)})
                    done.append(b['m'] + '+anim')
                continue
            if b.get('t') == 'img' and b['m'] in _twins():
                fn = _twins()[b['m']]
                svg_s, fw = fn()
                new = {'id': b['id'] + 'n', 't': 'svg', 'h': svg_s, 'w': max(b.get('w') or 0, fw)}
                done.append(b['m'] + '+svg')
                out.append(new); continue
            if b.get('t') == 'img' and orig_pred and orig_pred(b['m']):
                out.append(b); continue
            if b.get('t') == 'img':
                rep = build(b['m'], b)
                if rep is not None:
                    done.append(b['m'])
                    if not rep: continue
                    if len(rep) == 1:
                        r = rep[0]; r['id'] = b['id']; out.append(r)
                    else:
                        out.append({'id': b['id'], 't': 'seq', 'kids': rep})
                    continue
            if b.get('kids'): b['kids'] = walk(b['kids'])
            if b.get('rows'):
                for row in b['rows']:
                    for c in row: c['kids'] = walk(c.get('kids', []))
            out.append(b)
        return out
    out = walk(blocks)
    # the numbers / labels that were typed below the old lizard pictures are part of the new drawings (f_k1_01): drop them with the picture
    if 'k1-01' in done:
        out = [b for b in out if b.get('id') not in ('k1-0012', 'k1-0013')]
    return out, done
