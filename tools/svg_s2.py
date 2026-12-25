"""Clean SVG redraws of the pictures of section 2 (matter and forces).

Every picture of the booklet that is a diagram is redrawn here as vector graphics, close to the original but crisp.
FIGS maps the media name of the old picture to a function that returns (svg_string, width_px).
The captions that were part of the old pictures are part of the redraw as well (so that both versions can be compared).
"""
import math, re

# ------------------------------------------------------------------ small helpers
RED, RED_D = '#e8432c', '#a62412'
GRN, GRN_D = '#2fa24a', '#17662b'
BLUE, BLUE_D = '#4a9fd8', '#1d5f94'
INK = 'var(--ink)'


LINE_K = 1.45          # every stroke is made this much thicker (the drawings were too thin)


def _bold(body):
    """heavier lettering: Kurdish labels bold, the math letters semi-bold, and thicker strokes"""
    body = re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{float(m.group(1)) * LINE_K:.2f}"', body)
    def txt(m):
        tag = m.group(0)
        if 'font-weight' in tag:
            return tag
        return tag.replace('<text ', '<text font-weight="%s" ' % ('600' if ' mt' in m.group(1) else '700'), 1)
    return re.sub(r'<text class="([^"]*)"[^>]*>', txt, body)


def svg(w, h, body, label='', defs=''):
    body = _bold(body)
    return (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}" class="dg">'
            f'<defs>{defs}</defs>{body}</svg>')


def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def T(x, y, s, size=21, anchor='middle', bold=False, cls='tx kt', rtl=True, extra=''):
    d = ' direction="rtl"' if rtl else ' direction="ltr"'
    b = ' font-weight="700"' if bold else ''
    return f'<text class="{cls}" x="{f(x)}" y="{f(y)}" font-size="{size}" text-anchor="{anchor}"{d}{b}{extra}>{s}</text>'


def num(t):
    """numbers like 3-2 keep their reading order inside right-to-left text"""
    return f'<tspan direction="ltr" unicode-bidi="isolate">{t}</tspan>'


def lines(x, y, arr, size=21, lh=None, anchor='middle', bold=False, cls='tx kt'):
    """several lines of text, the block is centred vertically on y"""
    lh = lh or size * 1.5
    y0 = y - (len(arr) - 1) * lh / 2
    return ''.join(T(x, y0 + i * lh + size * 0.35, t, size, anchor, bold, cls) for i, t in enumerate(arr))


def ln(x1, y1, x2, y2, sw=2, color=None, dash=None, cap='round', extra=''):
    c = f'stroke="{color}"' if color else 'class="ln"'
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line {c} x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke-width="{sw}" stroke-linecap="{cap}"{d}{extra}/>'


def path(d, sw=2, color=None, fill='none', dash=None, extra=''):
    c = f'stroke="{color}"' if color else 'class="ln"'
    dd = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path {c} d="{d}" fill="{fill}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{dd}{extra}/>'


def arrow(x1, y1, x2, y2, sw=2.6, head=12, color=None, dash=None):
    head = head * 1.15
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * 0.85 * math.cos(ang), y2 - head * 0.85 * math.sin(ang)
    l = math.radians(24)
    p1 = (x2 - head * math.cos(ang - l), y2 - head * math.sin(ang - l))
    p2 = (x2 - head * math.cos(ang + l), y2 - head * math.sin(ang + l))
    fill = f'fill="{color}"' if color else 'class="ln fl"'
    return (ln(x1, y1, bx, by, sw, color, dash)
            + f'<polygon {fill} stroke="none" points="{f(x2)},{f(y2)} {f(p1[0])},{f(p1[1])} {f(bx)},{f(by)} {f(p2[0])},{f(p2[1])}"/>')


def sphere_def(idn, c1, c2, c3):
    return (f'<radialGradient id="{idn}" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset=".55" stop-color="{c2}"/><stop offset="1" stop-color="{c3}"/></radialGradient>')


def sphere(cx, cy, r, grad, stroke, sw=1.4):
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#{grad})" stroke="{stroke}" stroke-width="{sw}"/>'


def coil(cx, y0, y1, r, turns, sw=2.6, color='#7a3b2a', back='#d9b3a6', e=None):
    """a helical spring seen from the side: the front half of every turn dark, the back half light"""
    e = e if e is not None else r * 0.32
    n = int(turns * 36)
    pts = []
    for i in range(n + 1):
        th = 2 * math.pi * turns * i / n
        pts.append((cx + r * math.cos(th), y0 + (y1 - y0) * i / n + e * math.sin(th), math.sin(th) > 0))
    out, cur, curf = [], [], None
    for p in pts:
        if curf is None or p[2] == curf:
            cur.append(p)
        else:
            cur.append(p)
            out.append((cur, curf)); cur = [p]
        curf = p[2]
    if cur: out.append((cur, curf))
    s = ''
    for seg, front in out:
        d = 'M' + ' L'.join(f'{f(x)},{f(y)}' for x, y, _ in seg)
        s += path(d, sw * 1.3 if front else sw * 1.05, color if front else back)
    return s


def hatch_def(idn, color='#c9382a'):
    return (f'<pattern id="{idn}" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="7" height="7" fill="#fff" fill-opacity=".85"/><line x1="0" y1="0" x2="0" y2="7" stroke="{color}" stroke-width="2.4"/></pattern>')


# ------------------------------------------------------------------ s2-01 / s2-15  force between two atoms against their distance (fig. 3-2)
def fig_force_curve():
    W, H = 640, 580
    ox, oy = 128, 300                        # origin of the axes (F = 0 on the horizontal axis)
    b = []
    # axes
    b.append(arrow(ox, 292, ox, 24, 2.6, 13))
    b.append(arrow(ox, 308, ox, 548, 2.6, 13))
    b.append(arrow(ox - 6, oy, 612, oy, 2.6, 13))
    # curves
    b.append(path(f'M 188,44 C 192,160 206,262 236,{oy}', 3.2, '#d8382a'))
    b.append(path(f'M 236,{oy} C 262,336 300,350 352,348 C 440,344 520,326 604,310', 3.2, '#d8382a'))
    b.append(path('M 205,40 C 214,132 236,196 296,262 C 306,272 316,282 326,290', 3, '#3aa0dc', dash='9 7'))
    b.append(path('M 198,478 C 250,428 312,392 392,368 C 480,346 552,330 610,322', 3.2, '#8bb12a'))
    b.append(f'<circle cx="236" cy="{oy}" r="8" fill="#111"/>')
    # signs and axis words
    b.append(T(ox + 14, 40, '+', 28, 'start', True, 'tx mt', False))
    b.append(T(ox + 14, 548, '−', 30, 'start', True, 'tx mt', False))
    b.append(f'<text class="tx mt" x="22" y="48" font-size="28" font-style="italic" direction="ltr">F</text>')
    b.append(T(100, 48, 'هێز', 23, 'start', True))
    b.append(f'<text class="tx mt" x="22" y="{oy + 10}" font-size="27" direction="ltr"><tspan font-style="italic">F</tspan> = 0</text>')
    b.append(f'<text class="tx kt" x="88" y="{oy - 78}" font-size="20" text-anchor="middle" direction="rtl" transform="rotate(-90 88 {oy - 78})">لێکدوورکەوتنەوە</text>')
    b.append(f'<text class="tx kt" x="88" y="{oy + 124}" font-size="20" text-anchor="middle" direction="rtl" transform="rotate(-90 88 {oy + 124})">کێشکردن</text>')
    b.append(f'<text class="tx mt" x="240" y="{oy - 18}" font-size="26" direction="ltr"><tspan font-style="italic">r</tspan><tspan font-size="17" dy="5">0</tspan></text>')
    b.append(f'<text class="tx kt" x="604" y="{oy - 20}" font-size="21" text-anchor="start" direction="rtl">دووری نێوەندی <tspan class="mt" font-style="italic" font-size="25">r</tspan></text>')
    # labels with leader lines
    b.append(lines(470, 90, ['هێزی لێک دوورکەوتنەوەی', 'ئەلیکترۆنەکانی دەوری', 'گەردیلەکان.'], 21, 31))
    b.append(ln(368, 142, 262, 232, 1.8))
    b.append(lines(452, 214, ['چەماوەی هێزی بەرەنجام'], 21))
    b.append(ln(372, 230, 318, 350, 1.8))
    b.append(lines(500, 438, ['چەماوەی کێشکردن'], 21))
    b.append(ln(418, 420, 372, 376, 1.8))
    b.append(ln(236, oy + 8, 268, 478, 1.8))
    b.append(f'<text class="tx kt" x="380" y="500" font-size="21" text-anchor="middle" direction="rtl">دووری هاوسەنگی <tspan class="mt" font-style="italic" font-size="25">r</tspan><tspan class="mt" font-size="16" dy="5">0</tspan></text>')
    b.append(f'<text class="tx kt" x="560" y="560" font-size="30" font-weight="700" text-anchor="middle" direction="rtl">وێنەی {num("3-2")}</text>')
    return svg(W, H, ''.join(b), 'هێزی نێوان دوو گەردیلە بەپێی دووری نێوانیان'), 560


# ------------------------------------------------------------------ s2-02  ionic bond: sodium and chloride ions (fig.)
def fig_ionic():
    W, H = 560, 450
    defs = sphere_def('i2g', '#7fd68f', '#2fa24a', '#17662b') + sphere_def('i2r', '#ff9a7e', '#ea4a30', '#a62412')
    xs = [100, 210, 330, 440]
    ys = [140, 255, 370]
    b = []
    for y in ys:
        b.append(ln(40, y, 520, y, 2.2))
    for x in xs:
        b.append(ln(x, 62, x, 438, 2.2))
    for ri, y in enumerate(ys):
        for ci, x in enumerate(xs):
            green = (ri + ci) % 2 == 0
            r = 42 if green else 25
            if green:
                b.append(sphere(x, y, r, 'i2g', GRN_D))
                b.append(ln(x - 14, y, x + 14, y, 3.2, '#0f4a1e'))
            else:
                b.append(sphere(x, y, r, 'i2r', RED_D))
                b.append(ln(x - 12, y, x + 12, y, 3, '#7a1a0c'))
                b.append(ln(x, y - 12, x, y + 12, 3, '#7a1a0c'))
    b.append(lines(222, 30, ['ئایۆنی کلۆر'], 21))
    b.append(ln(262, 42, 304, 106, 1.8))
    b.append(lines(486, 30, ['ئایۆنی سۆدیۆم'], 21))
    b.append(ln(466, 42, 448, 116, 1.8))
    b.append(lines(500, 196, ['بۆندی', 'ئایۆنی'], 21, 31))
    b.append(ln(474, 196, 444, 196, 1.8))
    return svg(W, H, ''.join(b), 'بۆندی ئایۆنی لە کلۆریدی سۆدیۆمدا', defs), 480


# ------------------------------------------------------------------ s2-03  covalent bond
def fig_covalent():
    W, H = 600, 470
    defs = sphere_def('c3g', '#8be39a', '#2fa24a', '#17662b') + sphere_def('c3r', '#ff9a7e', '#ea4a30', '#a62412')
    A = (165, 158); B = (330, 300); R, r = 118, 46
    b = []
    # outer orbits and inner orbits
    for (cx, cy) in (A, B):
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#444" stroke-width="1.8"/>')
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#444" stroke-width="1.8"/>')
    # intersections of the two outer circles
    dx, dy = B[0] - A[0], B[1] - A[1]
    d = math.hypot(dx, dy)
    a = d / 2
    h = math.sqrt(max(R * R - a * a, 0))
    mx, my = A[0] + dx / 2, A[1] + dy / 2
    ix = [(mx + h * dy / d, my - h * dx / d), (mx - h * dy / d, my + h * dx / d)]
    ang = math.degrees(math.atan2(dy, dx))
    for (px, py) in ix:
        # the shared pair: a soft green patch with two electrons
        pa = math.degrees(math.atan2(py - my, px - mx))
        b.append(f'<g transform="translate({f(px)} {f(py)}) rotate({f(pa + 90)})"><rect x="-27" y="-21" width="54" height="42" rx="18" fill="#9bd48b" fill-opacity=".75" stroke="#6faa5f" stroke-width="1.4"/></g>')
    # electrons
    def e(x, y):
        return sphere(x, y, 9, 'c3g', GRN_D, 1.2)
    def on(c, deg, rad):
        t = math.radians(deg)
        return c[0] + rad * math.cos(t), c[1] + rad * math.sin(t)
    for deg in (-135, -50, 150, 100, 200):
        pass
    for (cx, cy), degs in ((A, (-152, -28, 168, 112)), (B, (-62, 12, 74, 132))):
        for dg in degs:
            x, y = on((cx, cy), dg, R)
            b.append(e(x, y))
    # shared electrons: two per patch
    for (px, py) in ix:
        pa = math.atan2(py - my, px - mx) + math.pi / 2
        for s in (-1, 1):
            b.append(e(px + s * 9 * math.cos(pa), py + s * 9 * math.sin(pa)))
    # inner electrons and nuclei
    for (cx, cy), degs in ((A, (-90, 90)), (B, (-30, 120))):
        for dg in degs:
            x, y = on((cx, cy), dg, r)
            b.append(e(x, y))
        b.append(sphere(cx, cy, 11, 'c3r', RED_D, 1.2))
    # labels
    b.append(lines(500, 86, ['بۆندی هاوبەش'], 22))
    px, py = ix[0]
    b.append(ln(420, 98, px + 6, py - 14, 1.8))
    b.append(lines(530, 176, ['ئەلیکترۆن'], 22))
    ex, ey = on(B, -62, R)
    b.append(ln(ex + 6, ey - 10, 496, 190, 1.8))
    b.append(lines(56, 346, ['ناووك'], 22))
    b.append(ln(96, 346, B[0] - 14, B[1], 1.8))
    return svg(W, H, ''.join(b), 'بۆندی هاوبەش لەنێوان دوو گەردیلەدا', defs), 480


# ------------------------------------------------------------------ s2-04  metallic bond (fig. 6-2)
def fig_metallic():
    W, H = 640, 600
    defs = sphere_def('m4g', '#8be39a', '#2fa24a', '#17662b') + sphere_def('m4r', '#ff9a7e', '#ea4a30', '#a62412')
    b = []
    ions = [(95 + 125 * i, 150 + 130 * j) for j in range(3) for i in range(3)]
    for x, y in ions:
        b.append(sphere(x, y, 36, 'm4r', RED_D))
        b.append(ln(x - 12, y, x + 12, y, 3.2, '#6a160a'))
        b.append(ln(x, y - 12, x, y + 12, 3.2, '#6a160a'))
    # free electrons sit between the ions and move in all directions
    free = [(158, 84, 146, 40), (284, 82, 300, 38), (158, 216, 198, 204), (284, 214, 244, 180), (290, 346, 332, 350),
            (410, 214, 440, 244), (158, 346, 120, 334), (410, 346, 424, 392), (40, 214, 36, 170)]
    for (x, y, ex, ey) in free:
        b.append(arrow(x, y, ex, ey, 1.9, 9, '#333'))
        b.append(sphere(x, y, 15, 'm4g', GRN_D, 1.2))
        b.append(ln(x - 6, y, x + 6, y, 2.2, '#0f4a1e'))
    b.append(lines(535, 150, ['ئایۆنی', 'پۆزەتیڤ کە', 'لە شوێنی', 'خۆی', 'جێگیرە'], 21, 30))
    b.append(ln(474, 140, 383, 150, 1.8))
    b.append(lines(300, 524, ['ئەلیکترۆنی نیگەتیڤی', 'سەربەست کە لەنێوان', 'گەردیلەکاندا دەجووڵێ'], 21, 30))
    b.append(arrow(292, 472, 290, 364, 2, 10))
    b.append(T(530, 520, f'وێنەی {num("6-2")}', 30, 'middle', True))
    b.append(T(530, 558, 'بۆندی کانزایی', 25))
    return svg(W, H, ''.join(b), 'بۆندی کانزایی', defs), 500


# ------------------------------------------------------------------ s2-05  fig. 7-2  a cube of spheres (hexagonal close packing look)
def fig_cube():
    n = 8
    rr = 15.5
    d = 2 * rr * 0.98
    c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30))
    ax = (d * c30, d * s30)            # +i: right and down
    ay = (-d * c30, d * s30)           # +j: left and down
    az = (0, -d)                       # +k: up
    defs = (sphere_def('k5t', '#f6f2ff', '#d0c3f8', '#9a86df') + sphere_def('k5l', '#c4b5f1', '#9783e0', '#6551b8')
            + sphere_def('k5r', '#9e8be0', '#6f5bc4', '#43318c'))
    items = []
    for i in range(n):
        for j in range(n):
            for k in range(n):
                face = 't' if k == n - 1 else ('l' if j == n - 1 else ('r' if i == n - 1 else None))
                if face:
                    x = i * ax[0] + j * ay[0] + k * az[0]
                    y = i * ax[1] + j * ay[1] + k * az[1]
                    items.append((i + j + k, x, y, face))
    items.sort()
    minx = min(x for _, x, _, _ in items) - rr - 3; maxx = max(x for _, x, _, _ in items) + rr + 3
    miny = min(y for _, _, y, _ in items) - rr - 3; maxy = max(y for _, _, y, _ in items) + rr + 3
    W = 600
    dx, dy = (W - (maxx - minx)) / 2 - minx, 16 - miny
    b = [sphere(x + dx, y + dy, rr, 'k5' + fc, '#42307f', 0.9) for _, x, y, fc in items]
    H = int(maxy - miny + 16 + 132)
    body = ''.join(b) + T(W / 2, H - 100, f'وێنەی {num("7-2")}', 29, 'middle', True) + lines(W / 2, H - 42, ['گەرد یان گەردیلەکان وەك چەند گۆیەك', 'لە شێوەیەکی شەش پاڵودا ڕێکخراون.'], 22, 32)
    return svg(W, H, body, 'گەردیلەکان وەک گۆی لە شێوەیەکی شەش پاڵودا', defs), 480



# ------------------------------------------------------------------ bodies, wires and springs
def weight(x, y, w=34, h=17):
    return (f'<rect x="{f(x - w / 2)}" y="{f(y)}" width="{w}" height="{h}" rx="2" fill="url(#wtg)" stroke="#5a3a12" stroke-width="1.6"/>'
            f'<rect x="{f(x - w / 2 + 3)}" y="{f(y + 3)}" width="{w - 6}" height="3" rx="1.5" fill="#fff" fill-opacity=".35"/>')


def hook(x, y):
    """a small hook that carries a weight: returns svg and the y of the top of the weight"""
    return (ln(x, y, x, y + 12, 2, '#444') + f'<circle cx="{f(x)}" cy="{f(y + 18)}" r="6" fill="none" stroke="#444" stroke-width="2"/>'), y + 24


WTG = ('<linearGradient id="wtg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9a24f"/><stop offset="1" stop-color="#8f5d1c"/></linearGradient>')


def ceiling(x1, x2, y, dots=()):
    s = ln(x1, y, x2, y, 2.4)
    for d in dots:
        s += f'<circle cx="{f(d)}" cy="{f(y)}" r="5" fill="#111"/>'
    return s


def dim_arrow(x, y1, y2, sw=1.6, head=8):
    return arrow(x, (y1 + y2) / 2, x, y1, sw, head) + arrow(x, (y1 + y2) / 2, x, y2, sw, head)


def it(txt, size=26, sub=None):
    t = f'<tspan font-style="italic">{txt}</tspan>'
    if sub is not None:
        t += f'<tspan font-size="{size * 0.65:.0f}" dy="{size * 0.2:.0f}">{sub}</tspan>'
    return t


# ------------------------------------------------------------------ s2-07 / s2-08  a rod pulled by a force T (fig. 12-2)
def fig_rod(caption=True):
    W, H = 520, 560 if caption else 420
    TEAL = '#1b8a95'
    defs = '<linearGradient id="rodg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8fd3ee"/><stop offset=".5" stop-color="#5db8de"/><stop offset="1" stop-color="#3b97c4"/></linearGradient>'
    b = []
    # reference rod (left) and the stretched rod (right)
    b.append('<rect x="206" y="104" width="26" height="256" fill="url(#rodg)" stroke="#27749c" stroke-width="1.6"/>')
    b.append('<rect x="258" y="104" width="26" height="256" fill="url(#rodg)" stroke="#27749c" stroke-width="1.6"/>')
    b.append('<rect x="258" y="360" width="26" height="30" fill="url(#rodg)" stroke="#27749c" stroke-width="1.6"/>')
    b.append(f'<line x1="258" y1="360" x2="284" y2="360" stroke="#27749c" stroke-width="1.6"/>')
    # length l and extension x
    b.append(dim_arrow(176, 108, 358))
    b.append(f'<text class="tx mt" x="126" y="240" font-size="30" direction="ltr">{it("l")}</text>')
    b.append(ln(300, 360, 322, 360, 1.4))
    b.append(ln(300, 390, 322, 390, 1.4))
    b.append(arrow(312, 340, 312, 358, 1.6, 8) + arrow(312, 410, 312, 392, 1.6, 8))
    b.append(f'<text class="tx mt" x="334" y="382" font-size="26" direction="ltr">{it("x")}</text>')
    # forces T and the section A
    b.append(arrow(271, 104, 271, 36, 3, 14, TEAL))
    b.append(f'<text class="tx mt" x="228" y="52" font-size="30" direction="ltr">{it("T")}</text>')
    b.append(f'<ellipse cx="271" cy="106" rx="19" ry="6" fill="none" stroke="#333" stroke-width="1.8"/>')
    b.append(f'<text class="tx mt" x="300" y="112" font-size="26" direction="ltr">A</text>')
    b.append(arrow(271, 392, 271, 462, 3, 14, TEAL))
    b.append(f'<text class="tx mt" x="228" y="452" font-size="30" direction="ltr">{it("T")}</text>')
    if caption:
        b.append(T(260, 510, f'وێنەی {num("12-2")}', 28, 'middle', True))
        b.append(lines(260, 556, ['فشاری ستوونی سەرتەلێکە کە ڕووبەری برگەکەی A بێت', 'کە هێزێکی ڕاکێشانی ستوونی لەسەر ڕووبەری', 'برگەکەی کار دەکات.'], 21, 29))
        H = 610
    return svg(W, H, ''.join(b), 'درێژبوونی میلێک بە هێزی T', defs), 420


# ------------------------------------------------------------------ s2-09 / s2-17  shear (fig. 13-2)
def fig_shear(caption=True):
    W, H = 620, 214
    b = ['<rect x="396" y="60" width="116" height="84" fill="#97b5a3" stroke="#111" stroke-width="2.4"/>']
    b.append(arrow(512, 60, 592, 60, 3, 14))
    b.append(arrow(396, 144, 316, 144, 3, 14))
    b.append(f'<text class="tx mt" x="564" y="40" font-size="30" direction="ltr">{it("T")}</text>')
    b.append(f'<text class="tx mt" x="318" y="186" font-size="30" direction="ltr">{it("T")}</text>')
    if caption:
        b.append(T(160, 40, f'وێنەی {num("13-2")}', 30, 'middle', True))
        b.append(lines(160, 118, ['فشاری بڕین لەسەر تەنێك', 'کاتێك هێزێکی <tspan class="mt" font-style="italic" direction="ltr">T</tspan>', 'بە شێوەی لێکەوت کار', 'لە برگەکەی دەکات.'], 21, 31))
    return svg(W, H, ''.join(b), 'فشاری بڕین'), 520


def fig_shear_nocap():
    return fig_shear(False)[0], 380


def fig_shear_cell():
    """the shear picture for the narrow table cell: the picture on top, its caption (larger lettering) under it"""
    W, H = 320, 372
    b = ['<rect x="104" y="64" width="112" height="78" fill="#97b5a3" stroke="#111" stroke-width="2.4"/>']
    b.append(arrow(216, 64, 292, 64, 3, 14))
    b.append(arrow(104, 142, 28, 142, 3, 14))
    b.append(f'<text class="tx mt" x="268" y="40" font-size="30" direction="ltr">{it("T")}</text>')
    b.append(f'<text class="tx mt" x="50" y="180" font-size="30" direction="ltr">{it("T")}</text>')
    b.append(T(160, 224, f'وێنەی {num("13-2")}', 29, 'middle', True))
    b.append(lines(160, 300, ['فشاری بڕین لەسەر تەنێك', 'کاتێك هێزێکی <tspan class="mt" font-style="italic" direction="ltr">T</tspan>', 'بە شێوەی لێکەوت کار', 'لە برگەکەی دەکات.'], 22, 34))
    return svg(W, H, ''.join(b), 'فشاری بڕین'), 320


def fig_rod_nocap():
    return fig_rod(False)[0], 260


# ------------------------------------------------------------------ s2-10  T against (l - l0)
def fig_hooke_graph():
    W, H = 480, 440
    b = []
    b.append(arrow(80, 366, 80, 36, 2.6, 13))
    b.append(arrow(74, 360, 440, 360, 2.6, 13))
    b.append(f'<text class="tx mt" x="96" y="50" font-size="28" direction="ltr">{it("T")} (N)</text>')
    b.append(f'<text class="tx mt" x="250" y="416" font-size="28" text-anchor="middle" direction="ltr">({it("l")} <tspan>−</tspan> {it("l", 28, "0")}) (m)</text>')
    pts = [(80 + 46 * i, 360 - 38 * i) for i in range(0, 8)]
    b.append(ln(80, 360, 424, 70, 2.4, '#e0786a', dash='7 6'))
    for x, y in pts[1:]:
        b.append(ln(x - 7, y - 7, x + 7, y + 7, 2.2, '#d6594a') + ln(x - 7, y + 7, x + 7, y - 7, 2.2, '#d6594a'))
    return svg(W, H, ''.join(b), 'T بەرانبەر (l − l0)'), 380


# ------------------------------------------------------------------ s2-11  two wires under the same load (fig. 15-2)
def fig_two_wires():
    W, H = 520, 440
    defs = WTG
    b = [ceiling(60, 330, 44, (150, 226))]
    for x, yb in ((150, 236), (226, 322)):
        b.append(ln(x, 44, x, yb, 2.2, '#d9674a'))
        h, wy = hook(x, yb)
        b.append(h + weight(x, wy))
    b.append(T(404, 80, f'وێنەی {num("15-2")}', 28, 'middle', True))
    b.append(lines(404, 148, ['دووتەل لەژێر', 'کاریگەری هەمان کێش.'], 22, 32))
    b.append(T(404, 238, 'دووتەل', 21))
    b.append(ln(366, 232, 236, 232, 1.5, '#888'))
    b.append(ln(366, 232, 160, 232, 1.5, '#888'))
    return svg(W, H, ''.join(b), 'دووتەل لەژێر هەمان کێش', defs), 400


# ------------------------------------------------------------------ s2-12  springs joined one after the other (fig. 16-2)
def spring_chain(x, y0, n, seg, gap, r=15, turns=7, color='#7a3b2a'):
    s, y = '', y0
    for i in range(n):
        s += coil(x, y, y + seg, r, turns, 2.4, color, '#dcc0b6')
        if i < n - 1:
            s += f'<circle cx="{f(x)}" cy="{f(y + seg + gap / 2)}" r="4.5" fill="#222"/>'
            s += ln(x, y + seg, x, y + seg + gap, 2, '#555')
        y += seg + gap
    return s, y - gap


def fig_series():
    W, H = 560, 470
    defs = WTG
    b = [ceiling(210, 420, 36, (250, 340))]
    s1, e1 = spring_chain(250, 36, 3, 78, 18, 14, 6)
    b.append(s1)
    h, wy = hook(250, e1)
    b.append(h + weight(250, wy))
    s2, e2 = spring_chain(340, 36, 2, 78, 18, 14, 6)
    b.append(s2)
    h, wy = hook(340, e2)
    b.append(h + weight(340, wy))
    b.append(T(100, 40, f'وێنەی {num("16-2")}', 28, 'middle', True))
    b.append(lines(104, 116, ['سپرینگە دوایەك', 'بەستراوەکان لەژێر', 'هەمان کاریگەری', 'کێشدا.'], 22, 32))
    b.append(T(486, 196, 'دوو', 20)); b.append(T(486, 224, 'سپرینگ', 20))
    b.append(ln(446, 160, 346, 126, 1.5, '#888')); b.append(ln(446, 160, 346, 224, 1.5, '#888'))
    return svg(W, H, ''.join(b), 'سپرینگە دوایەک بەستراوەکان', defs), 420


# ------------------------------------------------------------------ s2-13  springs side by side (fig. 18-2)
def fig_parallel():
    W, H = 560, 410
    defs = WTG
    b = [ceiling(50, 500, 36, (96, 136, 176, 356, 396))]
    for xs, (x1, x2) in (((96, 136, 176), (76, 196)), ((356, 396), (336, 416))):
        for x in xs:
            b.append(coil(x, 36, 190, 11, 11, 2.2, '#7a3b2a', '#dcc0b6'))
        b.append(f'<rect x="{x1}" y="190" width="{x2 - x1}" height="9" rx="2" fill="#111"/>')
        cx = (x1 + x2) / 2
        h, wy = hook(cx, 199)
        b.append(h + weight(cx, wy))
    b.append(T(280, 316, f'وێنەی {num("18-2")}', 28, 'middle', True))
    b.append(lines(280, 358, ['سپرینگی هاوڕێك بەستراو لەژێر', 'کاریگەری هەمان کێشدا.'], 22, 32))
    return svg(W, H, ''.join(b), 'سپرینگی هاوڕێک بەستراو', defs), 400


# ------------------------------------------------------------------ s2-14  thick and thin wire (fig. 17-2)
def fig_thick_thin():
    W, H = 640, 440
    defs = WTG
    b = [ceiling(40, 400, 40, (190, 300))]
    b.append(ln(190, 40, 190, 330, 6, '#d6382a'))
    b.append(ln(300, 40, 300, 330, 2.6, '#f1a283'))
    for x in (190, 300):
        h, wy = hook(x, 330)
        b.append(h + weight(x, wy))
    b.append(lines(80, 200, ['تەلێکی', 'ئەستوور'], 19, 26))
    b.append(ln(104, 224, 184, 224, 1.5, '#888'))
    b.append(lines(372, 200, ['تەلێکی', 'باریک'], 19, 26))
    b.append(ln(340, 224, 304, 224, 1.5, '#888'))
    b.append(T(530, 60, f'وێنەی {num("17-2")}', 31, 'middle', True))
    b.append(lines(530, 196, ['گۆڕان لە درێژی', 'تەلێك بەندە لەسەر', 'ڕووبەری پانە', 'برگەکەی.'], 25, 38))
    return svg(W, H, ''.join(b), 'تەلی ئەستوور و باریک', defs), 440


# ------------------------------------------------------------------ s2-16  a force T on a block A
def fig_block_a():
    W, H = 220, 260
    b = [arrow(110, 18, 110, 100, 2.8, 13, '#3d6fc9'),
         f'<text class="tx mt" x="70" y="42" font-size="30" direction="ltr">{it("T")}</text>',
         '<rect x="50" y="102" width="120" height="100" rx="3" fill="#3d6fc9" stroke="#2a4f94" stroke-width="2"/>',
         '<text x="110" y="168" font-size="42" fill="#fff" text-anchor="middle" font-family="serif">A</text>']
    return svg(W, H, ''.join(b), 'هێزی T لەسەر ڕووبەری A'), 160


# ------------------------------------------------------------------ s2-18 / s2-19  packing of equal spheres
def fig_pack(square=True):
    W, H = 520, 400
    r = 56
    defs = sphere_def('p1', '#ff8f7c', '#ea3a2d', '#b3190f') + hatch_def('hat', '#b8231a')
    b = []
    if square:
        cx0, cy0 = 72, 70
        P = {(i, j): (cx0 + 2 * r * i, cy0 + 2 * r * j) for i in range(4) for j in range(3)}
    else:
        cx0, cy0 = 72, 70
        P = {(i, j): (cx0 + 2 * r * i + (r if j % 2 else 0), cy0 + math.sqrt(3) * r * j) for i in range(4) for j in range(3)}
        H = 360
    for (i, j), (x, y) in sorted(P.items(), key=lambda t: t[0][1]):
        b.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="url(#p1)" stroke="#7a1209" stroke-width="1.6"/>')
    A, B_ = P[(1, 0)], P[(2, 0)]
    C, D = (P[(1, 1)], P[(2, 1)]) if square else (P[(0, 1)], P[(1, 1)])
    # the hatched parts of the discs inside the cell ABDC
    b.append(f'<clipPath id="cell{int(square)}"><polygon points="{f(A[0])},{f(A[1])} {f(B_[0])},{f(B_[1])} {f(D[0])},{f(D[1])} {f(C[0])},{f(C[1])}"/></clipPath>')
    b.append(f'<g clip-path="url(#cell{int(square)})">')
    for (x, y) in (A, B_, C, D):
        b.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="url(#hat)" stroke="none"/>')
    b.append('</g>')
    b.append(f'<polygon points="{f(A[0])},{f(A[1])} {f(B_[0])},{f(B_[1])} {f(D[0])},{f(D[1])} {f(C[0])},{f(C[1])}" fill="none" stroke="#2a0a06" stroke-width="2"/>')
    for name, pt, dx, dy in (('A', A, -30, -8), ('B', B_, 30, -8), ('C', C, -30, 28), ('D', D, 30, 28)):
        b.append(f'<circle cx="{f(pt[0])}" cy="{f(pt[1])}" r="3.4" fill="#000"/>')
        b.append(f'<text x="{f(pt[0] + dx)}" y="{f(pt[1] + dy)}" font-size="28" font-weight="700" text-anchor="middle" font-family="serif" fill="#111">{name}</text>')
    # a radius
    rx, ry = P[(3, 1)]
    b.append(ln(rx, ry, rx + r, ry, 2.4, '#111'))
    b.append(f'<text x="{f(rx + r / 2)}" y="{f(ry - 8)}" font-size="26" font-style="italic" text-anchor="middle" font-family="serif" fill="#fff">r</text>')
    return svg(W, H, ''.join(b), 'چنینی گۆی هاوشێوە', defs), 360


def fig_pack_sq():
    return fig_pack(True)


def fig_pack_hex():
    return fig_pack(False)


# ------------------------------------------------------------------ s2-20  two systems of springs carrying a load of 10 N
def fig_two_systems():
    W, H = 640, 320
    defs = WTG
    b = []
    # left: two springs one after the other
    b.append(ln(80, 34, 200, 34, 2.4, '#8b4a3c'))
    b.append(coil(140, 34, 112, 12, 5, 2.2, '#7a3b2a', '#dcc0b6'))
    b.append(ln(140, 112, 140, 126, 2, '#555'))
    b.append(coil(140, 126, 204, 12, 5, 2.2, '#7a3b2a', '#dcc0b6'))
    b.append(ln(140, 204, 140, 222, 2, '#555'))
    b.append('<rect x="116" y="222" width="48" height="36" rx="2" fill="#fff" stroke="#7a3b2a" stroke-width="2.2"/>')
    b.append('<text class="tx mt" x="140" y="296" font-size="26" text-anchor="middle" direction="ltr">10 N</text>')
    # right: two springs side by side, a bar and a load
    b.append(ln(330, 34, 590, 34, 2.4, '#1b8a95'))
    for x in (372, 548):
        b.append(ln(x, 34, x, 50, 2, '#1b8a95'))
        b.append(coil(x, 50, 190, 12, 6, 2.2, '#1b8a95', '#b8dadd'))
        b.append(ln(x, 190, x, 208, 2, '#1b8a95'))
    b.append('<rect x="352" y="206" width="216" height="9" rx="2" fill="#1b8a95"/>')
    b.append(f'<text class="tx kt" x="460" y="262" font-size="22" text-anchor="middle" direction="rtl">تولێك کێشەکەی {num("10 N")}</text>')
    return svg(W, H, ''.join(b), 'دوو سیستمی سپرینگ بە بارێکی 10 N', defs), 520


FIGS = {
    's2-01': fig_force_curve, 's2-15': fig_force_curve,
    's2-02': fig_ionic, 's2-04': fig_metallic, 's2-05': fig_cube,
    's2-07': fig_rod, 's2-08': fig_rod_nocap, 's2-09': lambda: fig_shear_cell(), 's2-17': fig_shear,
    's2-10': fig_hooke_graph, 's2-11': fig_two_wires, 
    's2-14': fig_thick_thin, 's2-16': fig_block_a, 's2-18': fig_pack_sq, 's2-19': fig_pack_hex, 
}
