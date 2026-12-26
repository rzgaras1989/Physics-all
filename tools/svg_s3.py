"""Clean SVG redraws of the pictures of section 3 (fluids): overflow can, barometer, pipes, airfoil, tank, press, syringe, brake.
FIGS maps the media name of the old picture to a function that returns (svg_string, width_px)."""
import math
from svg_s2 import (svg, f, T, num, lines, ln, path, arrow, sphere_def, it)

WATER, WATER_L, WATER_D = '#bfe3f5', '#dff1fb', '#4a9fd8'
STONE, STONE_D = '#a3162e', '#5e0c1a'
PURP = '#4b45a6'
RED = '#d8382a'


def mtx(x, y, s, size=26, anchor='middle', extra=''):
    return f'<text class="tx mt" x="{f(x)}" y="{f(y)}" font-size="{size}" text-anchor="{anchor}" direction="ltr"{extra}>{s}</text>'


def vec(x, y, s, size=26):
    """a letter with a small arrow over it (a vector)"""
    w = size * 0.5
    return (mtx(x, y, f'<tspan font-style="italic">{s}</tspan>', size) +
            arrow(x - w, y - size * 0.95, x + w, y - size * 0.95, 1.6, 7))


def rect(x, y, w, h, fill='none', stroke=None, sw=2, rx=0, extra=''):
    st = f'stroke="{stroke}"' if stroke else 'class="ln"'
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="{fill}" {st} stroke-width="{sw}"{extra}/>'


def poly(pts, fill='none', stroke=None, sw=2):
    st = f'stroke="{stroke}"' if stroke else 'class="ln"'
    return f'<polygon points="{" ".join(f(a) + "," + f(b) for a, b in pts)}" fill="{fill}" {st} stroke-width="{sw}" stroke-linejoin="round"/>'


def ell(cx, cy, rx, ry, fill='none', stroke=None, sw=2):
    st = f'stroke="{stroke}"' if stroke else 'class="ln"'
    return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" {st} stroke-width="{sw}"/>'


def leader(x1, y1, x2, y2):
    return ln(x1, y1, x2, y2, 1.6)


def cap(cx, y, no, txt_lines, size=22, lh=31):
    b = T(cx, y, f'وێنەی {num(no)}', 27, 'middle', True)
    b += lines(cx, y + 38 + (len(txt_lines) - 1) * lh / 2, txt_lines, size, lh)
    return b


# ------------------------------------------------------------------ s3-03  the overflow can (fig. 2-3)
def can(x, y, level, stone=None, cup=0.0, spout_water=False, flow=False):
    """x, y: top-left of the can. level: True = full to the spout. stone: None | 'above' | 'half' | 'in'"""
    b = []
    w, h = 96, 138
    top = y
    wl = y + 22                                     # water level = height of the spout
    if level:
        b.append(f'<rect x="{x}" y="{wl}" width="{w}" height="{h - 22}" fill="{WATER}"/>')
    # the spout: a slanted tube leaving the left wall just above the water
    b.append(poly([(x, y + 6), (x - 44, y + 38), (x - 44, y + 50), (x, y + 18)], '#fff', None, 2))
    b.append(f'<line class="ln" x1="{x}" y1="{y}" x2="{x}" y2="{y + h}" stroke-width="2.6"/>')
    b.append(f'<line class="ln" x1="{x + w}" y1="{y}" x2="{x + w}" y2="{y + h}" stroke-width="2.6"/>')
    b.append(f'<line class="ln" x1="{x}" y1="{y + h}" x2="{x + w}" y2="{y + h}" stroke-width="2.6"/>')
    # the stone on a string
    sx, sw_, sh = x + w / 2, 26, 38
    if stone:
        sy = {'above': y - 18, 'half': wl - sh / 2 + 6, 'in': wl + 26}[stone]
        b.append(f'<line class="ln" x1="{f(sx)}" y1="{y - 44}" x2="{f(sx)}" y2="{f(sy)}" stroke-width="2"/>')
        b.append(rect(sx - sw_ / 2, sy, sw_, sh, STONE, STONE_D, 2))
    # the small cup under the spout
    cx = x - 70
    b.append(f'<rect x="{cx}" y="{y + h - 28}" width="34" height="28" fill="{WATER}" fill-opacity="{1 if cup else 0}" '
             f'style="clip-path:inset({28 - 28 * cup:.0f}px 0 0 0)"/>')
    return ''.join(b), cx


def fig_overflow():
    W, H = 700, 480
    b = []
    panels = [(560, 'أ'), (386, 'ب'), (212, 'ج'), (60, 'د')]
    cfg = {'أ': dict(stone='above', cup=0.0), 'ب': dict(stone='half', cup=0.45, flow=True), 'ج': dict(stone='in', cup=1.0)}
    y0 = 70
    for x, lab in panels:
        if lab == 'د':
            cxx = x + 24
            b.append(f'<rect x="{cxx}" y="{y0 + 106}" width="34" height="32" fill="{WATER}"/>')
            b.append(f'<rect x="{cxx + 4}" y="{y0 + 16}" width="26" height="38" fill="none" stroke="{STONE}" stroke-width="2" stroke-dasharray="6 5"/>')
            b.append(arrow(cxx + 17, y0 + 62, cxx + 17, y0 + 98, 1.8, 9))
            b.append(path(f'M {cxx} {y0 + 94} L {cxx} {y0 + 138} L {cxx + 34} {y0 + 138} L {cxx + 34} {y0 + 94}', 2.6))
            b.append(T(cxx + 17, y0 + 174, 'د', 22, 'middle', True))
            continue
        g, cx = can(x, y0, True, cfg[lab]['stone'], cfg[lab]['cup'])
        b.append(g)
        # cup walls
        b.append(path(f'M {cx} {y0 + 96} L {cx} {y0 + 138} L {cx + 34} {y0 + 138} L {cx + 34} {y0 + 96}', 2.6))
        if cfg[lab].get('flow'):
            b.append(path(f'M {x - 44} {y0 + 50} C {x - 50} {y0 + 70} {cx + 14} {y0 + 70} {cx + 14} {y0 + 112}', 2.4, WATER_D))
        b.append(T(x + 48, y0 + 174, lab, 22, 'middle', True))
    # the volume of the water in the cup equals the volume of the stone
    items = [('أ', 'بەرد لە دەفرێکی پڕ لە ئاودا نقوم دەبێت.'),
             ('ب', 'بەردەکە جێگەی ئاوی لادراو دەگرێتەوە کە دەرژێتە دەفرە بچووکەکەوە.'),
             ('ج', 'بەردەکە بە تەواوەتی نقوم دەبێت.'),
             ('د', 'قەبارەی ئاوی لادراو یەکسانە بە قەبارەی بەردەکە.')]
    b.append(T(350, 306, f'وێنەی {num("2-3")}', 27, 'middle', True))
    for i, (l, t) in enumerate(items):
        y = 346 + i * 36
        b.append(T(650, y, f'({l}) {t}', 19, 'start', True))
    return svg(W, H, ''.join(b), 'بەردێک لە دەفرێکی پڕ لە ئاودا نقوم دەبێت', ''), 640


# ------------------------------------------------------------------ s3-09  the barometer (fig. 9-3)
def fig_barometer():
    W, H = 560, 640
    b = []
    y0, k = 400, 4.0                                       # y of 0 cm, pixels per cm
    # ruler
    b.append(rect(66, 400 - 90 * k, 64, 90 * k + 14, '#f2b64a', '#9a6a12', 2.4))
    for cm in range(0, 91, 10):
        y = y0 - cm * k
        b.append(ln(130, y, 112, y, 2.2, '#5a3a12'))
        for m in range(5, 10, 5):
            pass
        if cm < 90:
            b.append(ln(130, y - 5 * k, 121, y - 5 * k, 1.6, '#5a3a12'))
        b.append(mtx(94, y + 5, f'{cm}', 15, 'middle', ' fill="#5a3a12"'))
    # dish with mercury
    b.append(f'<rect x="40" y="{y0}" width="320" height="130" fill="#9aa3ae" fill-opacity=".8"/>')
    b.append(path('M 40,372 L 40,530 L 360,530 L 360,372', 3))
    b.append(ln(30, 372, 370, 372, 3.2))
    # the tube
    b.append(f'<rect x="205" y="{y0 - 76 * k}" width="36" height="{76 * k + 108}" fill="#9aa3ae"/>')
    b.append(path(f'M 205,500 L 205,{y0 - 76 * k - 26} C 205,{y0 - 76 * k - 60} 241,{y0 - 76 * k - 60} 241,{y0 - 76 * k - 26} L 241,500', 3.4, None, '#e9f3f8'))
    b.append(f'<rect x="206.5" y="{y0 - 76 * k}" width="33" height="{76 * k + 108}" fill="#8a929e"/>')
    b.append(f'<rect x="212" y="{y0 - 76 * k}" width="8" height="{76 * k + 100}" fill="#fff" fill-opacity=".28"/>')
    # 76 cm
    yt = y0 - 76 * k
    b.append(ln(130, yt, 330, yt, 1.6, None, '6 5'))
    b.append(ln(130, y0, 330, y0, 1.6, None, '6 5'))
    b.append(arrow(300, (yt + y0) / 2, 300, yt, 2, 10) + arrow(300, (yt + y0) / 2, 300, y0, 2, 10))
    b.append(mtx(316, (yt + y0) / 2 + 10, '76 cm', 30, 'start', ' font-weight="700"'))
    # labels
    b.append(T(300, 54, 'بۆشایی', 23, 'middle', True))
    b.append(leader(284, 66, 232, yt - 38))
    b.append(T(300, 452, 'جیوە', 23, 'middle', True))
    b.append(leader(296, 462, 280, 500))
    b.append(cap(280, 572, '9-3', ['بەرزی ستوونی جیوەکە لەناو لولەکەدا', 'پەستانی هەوا دەگەیەنێت لە بارۆمەترەکەدا.']))
    return svg(W, 660, ''.join(b), 'بارۆمەتری جیوە', ''), 440


# ------------------------------------------------------------------ s3-11  a pipe whose section changes (A1, A2, v1, v2)
def _tube(c0, c1, c2, c3, w0, w1, n=64):
    """both walls of a pipe whose centre line is a cubic and whose width grows smoothly from w0 to w1
    (horizontal tangents at both ends, so it continues the straight pieces without a kink)"""
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * c0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t**3 * c3[0]
        y = u**3 * c0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t**3 * c3[1]
        dx = 3 * u * u * (c1[0] - c0[0]) + 6 * u * t * (c2[0] - c1[0]) + 3 * t * t * (c3[0] - c2[0])
        dy = 3 * u * u * (c1[1] - c0[1]) + 6 * u * t * (c2[1] - c1[1]) + 3 * t * t * (c3[1] - c2[1])
        L = math.hypot(dx, dy) or 1
        nx, ny = dy / L, -dx / L                      # unit normal, pointing up on screen
        sm = t * t * (3 - 2 * t)
        w = (w0 + (w1 - w0) * sm) / 2
        top.append((x + nx * w, y + ny * w))
        bot.append((x - nx * w, y - ny * w))
    return top, bot


def fig_pipe_dx():
    W, H = 600, 456
    d = 16                                            # everything is moved down a little so the top label is not cut
    b = []
    GR = '#1c7a5a'
    xa, xb, xc, xd = 120, 220, 410, 480               # left rim | end of left slug | start of right slug | right rim
    ya, hA = 326 + d, 60                              # centre line and height (diameter) of the thin end
    yb, hB = 135 + d, 122                             # centre line and height of the wide end
    top, bot = _tube((xb, ya), (315, ya), (315, yb), (xc, yb), hA, hB)
    P = lambda pts: ' '.join(f'L {a:.1f},{c:.1f}' for a, c in pts[1:])
    t_d = f'M {xa},{ya - hA/2} L {xb},{ya - hA/2} {P(top)} L {xd},{yb - hB/2}'
    b_d = f'M {xa},{ya + hA/2} L {xb},{ya + hA/2} {P(bot)} L {xd},{yb + hB/2}'
    # the water inside: one closed shape bounded by the two walls (so it can never stick out of them)
    b.append(f'<path d="{t_d} L {xd},{yb + hB/2} {" ".join(f"L {a:.1f},{c:.1f}" for a, c in reversed(bot[:-1]))} L {xb},{ya + hA/2} L {xa},{ya + hA/2} Z" fill="{WATER_L}" stroke="none"/>')
    # the two slugs of fluid, each closed by the same half-ellipse (so they look like pieces of the same pipe)
    rxA, ryA = 12, hA / 2
    rxB, ryB = 24, hB / 2
    b.append(f'<path d="M {xa},{ya - ryA} L {xb},{ya - ryA} A {rxA},{ryA} 0 0 1 {xb},{ya + ryA} L {xa},{ya + ryA} Z" fill="#e4dcf6" stroke="{GR}" stroke-width="1.6"/>')
    b.append(f'<path d="M {xd},{yb - ryB} L {xc},{yb - ryB} A {rxB},{ryB} 0 0 0 {xc},{yb + ryB} L {xd},{yb + ryB} Z" fill="#e4dcf6" stroke="{GR}" stroke-width="1.6"/>')
    # the walls: one unbroken line each
    b.append(path(t_d, 4, GR))
    b.append(path(b_d, 4, GR))
    # the open ends (rims), drawn in the same colour as the wall
    b.append(ell(xa, ya, rxA, ryA, '#cfc6ea', GR, 3))
    b.append(ell(xd, yb, rxB, ryB, '#cfc6ea', GR, 3))
    # speeds
    ya1 = ya - hA / 2 - 38
    yb1 = yb - hB / 2 - 38
    b.append(arrow(xa - 10, ya1, xb + 6, ya1, 4, 17, RED))
    b.append(arrow(xc - 50, yb1, xd + 36, yb1, 4, 17, RED))
    b.append(mtx((xa + xb) / 2 - 2, ya1 - 18, '<tspan font-style="italic">v</tspan><tspan font-size="18" dy="6">1</tspan>', 32))
    b.append(mtx((xc + xd) / 2 + 2, yb1 - 18, '<tspan font-style="italic">v</tspan><tspan font-size="18" dy="6">2</tspan>', 32))
    # areas
    b.append(mtx(xa - 52, ya + 12, '<tspan font-style="italic">A</tspan><tspan font-size="18" dy="6">1</tspan>', 32))
    b.append(mtx(xd + 62, yb + 12, '<tspan font-style="italic">A</tspan><tspan font-size="18" dy="6">2</tspan>', 32))
    # lengths of the two slugs
    yd1 = ya + hA / 2 + 32
    b.append(ln(xa, yd1, xb, yd1, 1.8)); b.append(ln(xa, yd1 - 10, xa, yd1 + 10, 1.8)); b.append(ln(xb, yd1 - 10, xb, yd1 + 10, 1.8))
    b.append(mtx((xa + xb) / 2, yd1 + 38, 'Δ<tspan font-style="italic">x</tspan><tspan font-size="18" dy="6">1</tspan>', 30))
    yd2 = yb + hB / 2 + 32
    b.append(ln(xc, yd2, xd, yd2, 1.8)); b.append(ln(xc, yd2 - 10, xc, yd2 + 10, 1.8)); b.append(ln(xd, yd2 - 10, xd, yd2 + 10, 1.8))
    b.append(mtx((xc + xd) / 2, yd2 + 38, 'Δ<tspan font-style="italic">x</tspan><tspan font-size="18" dy="6">2</tspan>', 30))
    return svg(W, H, ''.join(b), 'شلگاز لە بۆرییەک کە ڕووبەری برگەکەی دەگۆڕێت', ''), 440


# ------------------------------------------------------------------ s3-13  a pipe that narrows, leaves float along, two gauges
def gauge(cx, cy, r, ang):
    b = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#f4f6f9" stroke="#444" stroke-width="3"/>'
    for i in range(12):
        a = i * math.pi / 6
        b += ln(cx + (r - 5) * math.cos(a), cy + (r - 5) * math.sin(a), cx + (r - 10) * math.cos(a), cy + (r - 10) * math.sin(a), 1.6, '#555')
    b += ln(cx, cy, cx + (r - 14) * math.cos(ang), cy + (r - 14) * math.sin(ang), 2.2, '#222')
    b += f'<circle cx="{cx}" cy="{cy}" r="3" fill="#222"/>'
    return b


def leaf(cx, cy, s=1.0, rot=-18):
    return (f'<g transform="translate({cx},{cy}) rotate({rot}) scale({s})"><path d="M -40,0 C -28,-26 14,-30 40,-6 C 22,22 -22,28 -40,0 Z" fill="#4faa3a" stroke="#1e6a1c" stroke-width="2.4"/>'
            f'<path d="M -40,0 C -10,-4 14,-6 40,-6" fill="none" stroke="#1e6a1c" stroke-width="2"/></g>')


def fig_pipe_leaves():
    W, H = 640, 430
    b = []
    CY = 236
    ph = [112, 96, 62, 30, 0]                                       # half height inside the wide part
    def narrow(y):
        return CY + (y - CY) * 0.30
    # flow lines
    for dy in (-92, -62, -30, 0, 30, 62, 92):
        y = CY + dy
        yn = narrow(y)
        b.append(path(f'M 28,{y} L 190,{y} C 300,{y} 330,{yn} 430,{yn} L 625,{yn}', 2.2, '#c93a2a'))
    # the pipe
    b.append(path(f'M 118,{CY - 118} L 212,{CY - 118} C 330,{CY - 118} 340,{CY - 38} 450,{CY - 38} L 620,{CY - 38}', 4, '#2aa0d8'))
    b.append(path(f'M 118,{CY + 118} L 212,{CY + 118} C 330,{CY + 118} 340,{CY + 38} 450,{CY + 38} L 620,{CY + 38}', 4, '#2aa0d8'))
    b.append(ell(118, CY, 28, 118, 'none', '#2aa0d8', 4))
    b.append(ell(470, CY, 12, 38, 'none', '#2aa0d8', 3))
    # gauges
    b.append(ln(150, CY - 118, 150, CY - 148, 4, '#555'))
    b.append(gauge(150, 56, 40, 0.8))
    b.append(mtx(222, 74, '<tspan font-style="italic">P</tspan><tspan font-size="19" dy="6">1</tspan>', 34))
    b.append(ln(520, CY - 38, 520, CY - 66, 4, '#555'))
    b.append(gauge(520, 100, 36, -0.6))
    b.append(mtx(598, 112, '<tspan font-style="italic">P</tspan><tspan font-size="19" dy="6">2</tspan>', 34))
    # leaves and their speeds
    b.append(leaf(192, CY - 2, 1.0))
    b.append(leaf(340, CY - 4, 0.95))
    b.append(leaf(548, CY - 4, 0.9))
    b.append(arrow(208, CY - 8, 266, CY - 8, 4.4, 15, '#d11'))
    b.append(arrow(572, CY - 8, 628, CY - 8, 5, 16, '#d11'))
    b.append(arrow(396, CY - 2, 450, CY - 2, 4.4, 14, '#7a2aa0'))
    b.append(leader(244, CY - 2, 224, CY + 168))
    b.append(mtx(222, CY + 204, '<tspan font-style="italic">v</tspan><tspan font-size="19" dy="6">1</tspan>', 34))
    b.append(leader(590, CY - 2, 632, CY + 70))
    b.append(mtx(620, CY + 108, '<tspan font-style="italic">v</tspan><tspan font-size="19" dy="6">2</tspan>', 34))
    b.append(leader(426, CY - 8, 416, CY - 92))
    b.append(mtx(416, CY - 100, '<tspan font-style="italic">a</tspan>', 34))
    return svg(W, H + 40, ''.join(b), 'شلگاز لە بۆرییەکی تەسکبووەوە', ''), 520


# ------------------------------------------------------------------ s3-14  streamlines round a wing: the lift F
def _wing():
    x_a, x_b = 175.0, 540.0
    def yc(x):
        return 328 - (x - x_a) * (78 / 345.0)
    def th(x):
        s_ = min(max((x - x_a) / (x_b - x_a), 0), 1)
        return 46 * math.sqrt(max(1 - s_, 0)) * s_
    return x_a, x_b, yc, th


def fig_airfoil():
    W, H = 660, 470
    b = []
    cx, cy = 345, 262
    x_a, x_b, yc, th = _wing()
    k = 0.10
    smin = lambda p, q: -math.log(math.exp(-k * p) + math.exp(-k * q)) / k
    smax = lambda p, q: math.log(math.exp(k * p) + math.exp(k * q)) / k
    upper = [236 - i * 29 for i in range(6)] + [236 - 6 * 29 - i * 29 for i in range(0)]
    lines_y = [250 - i * 26 for i in range(8)][::-1] + [274 + i * 26 for i in range(7)]
    ss = lambda v: (lambda t: t * t * (3 - 2 * t))(min(max(v, 0), 1))
    for y0 in lines_y:
        pts = []
        for x in range(640, 10, -8):
            xc = min(max(x, x_a), x_b)
            t = th(xc)
            u = ss((x - (x_a - 140)) / 140.0) * ss(((x_b + 150) - x) / 150.0)
            if y0 < 262:
                gap = 5 + 0.20 * (250 - y0)
                ys = smin(y0, yc(xc) - t - gap)
            else:
                gap = 5 + 0.20 * (y0 - 274)
                ys = smax(y0, yc(xc) + t + gap)
            y = y0 + u * (ys - y0)
            y += 38 * ss((x_a + 150 - x) / (x_a + 140.0))       # the air is pushed down behind the wing
            pts.append((x, y))
        dstr = 'M ' + ' L '.join(f'{f(a)},{f(c)}' for a, c in pts)
        b.append(path(dstr, 2.2, '#222'))
        (xa, ya), (xb, yb) = pts[-1], pts[-3]
        ang = math.atan2(ya - yb, xa - xb)
        b.append(f'<polygon fill="#222" points="{f(xa - 4)},{f(ya)} {f(xa + 12 * math.cos(ang - 2.7))},{f(ya + 12 * math.sin(ang - 2.7))} {f(xa + 12 * math.cos(ang + 2.7))},{f(ya + 12 * math.sin(ang + 2.7))}"/>')
    # the wing
    up, lo = [], []
    for i in range(0, 61):
        x = x_a + (x_b - x_a) * i / 60
        up.append((x, yc(x) - th(x))); lo.append((x, yc(x) + th(x)))
    pts = up + lo[::-1]
    b.append('<defs><linearGradient id="wing" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e3e6ea"/><stop offset="1" stop-color="#6d737b"/></linearGradient></defs>')
    b.append(poly(pts, 'url(#wing)', '#222', 2.8))
    b.append(arrow(400, yc(400) - 2, 332, 62, 4.6, 20, RED))
    b.append(mtx(304, 62, '<tspan font-style="italic" font-weight="700">F</tspan>', 34))
    return svg(W, H, ''.join(b), 'هێلە شلگازییەکان بە دەوری باڵی فڕۆکەدا', ''), 560


# ------------------------------------------------------------------ s3-16  a tank with a hole (A1, P1, v1, h1 | A2, P2, h2)
def fig_tank():
    W, H = 600, 470
    b = []
    x0, x1, y0, y1 = 70, 320, 160, 410                       # front face
    dx, dy = 110, -78
    wl = 224                                                  # water level on the front
    # back/top/right faces
    b.append(poly([(x1, y0), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1, y1)], '#fff'))
    b.append(poly([(x1, wl), (x1 + dx, wl + dy), (x1 + dx, y1 + dy), (x1, y1)], WATER, None, 2))
    b.append(poly([(x0, y0), (x0 + dx, y0 + dy), (x1 + dx, y0 + dy), (x1, y0)], '#fff'))
    b.append(poly([(x0, wl), (x0 + dx, wl + dy), (x1 + dx, wl + dy), (x1, wl)], WATER_L, None, 1.6))
    b.append(rect(x0, y0, x1 - x0, y1 - y0, 'none', None, 3))
    b.append(f'<rect x="{x0 + 1.5}" y="{wl}" width="{x1 - x0 - 3}" height="{y1 - wl - 1.5}" fill="{WATER}"/>')
    b.append(rect(x0, y0, x1 - x0, y1 - y0, 'none', None, 3))
    b.append(poly([(x1, y0), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1, y1)], 'none', None, 3))
    b.append(poly([(x0, y0), (x0 + dx, y0 + dy), (x1 + dx, y0 + dy), (x1, y0)], 'none', None, 3))
    # the hole: a short box on the right face
    hx, hy = x1 + 70, 308
    b.append(poly([(hx - 22, hy - 16), (hx + 44, hy - 16), (hx + 44, hy + 24), (hx - 22, hy + 24)], '#cde9f8', None, 2.4))
    b.append(poly([(hx - 22, hy - 16), (hx - 8, hy - 26), (hx + 58, hy - 26), (hx + 44, hy - 16)], '#e6f4fb', None, 2.4))
    b.append(poly([(hx + 44, hy - 16), (hx + 58, hy - 26), (hx + 58, hy + 14), (hx + 44, hy + 24)], '#a9d3ea', None, 2.4))
    b.append(arrow(hx + 66, hy - 2, hx + 150, hy - 2, 4, 16, RED))
    # texts
    sub = lambda s, n, size=30: f'<tspan font-style="italic">{s}</tspan><tspan font-size="{size * 0.6:.0f}" dy="{size * 0.2:.0f}">{n}</tspan>'
    b.append(mtx(hx + 192, hy + 8, sub('v', 1), 32))
    b.append(mtx(hx + 82, hy + 52, sub('P', 1), 32))
    b.append(mtx(hx + 96, hy - 50, sub('A', 1), 30))
    b.append(leader(hx + 84, hy - 42, hx + 52, hy - 22))
    b.append(mtx(x0 + 56, y0 + 44, '<tspan font-weight="700">2</tspan>', 32))
    b.append(mtx(x0 + 200, y0 + 44, sub('P', 2), 34))
    b.append(mtx(x1 + 160, 46, sub('A', 2), 34))
    b.append(leader(x1 + 130, 58, x0 + 190, y0 - 40))
    b.append(mtx(x1 + 18, hy + 8, '<tspan font-weight="700">1</tspan>', 32))
    # heights
    b.append(ln(130, wl + 16, 130, y1, 2.4)); b.append(ln(116, wl + 16, 144, wl + 16, 2.4)); b.append(ln(116, y1, 144, y1, 2.4))
    b.append(mtx(172, (wl + y1) / 2 + 10, sub('h', 2), 34))
    b.append(ln(246, 330, 246, y1, 2.4)); b.append(ln(232, 330, 260, 330, 2.4)); b.append(ln(232, y1, 260, y1, 2.4))
    b.append(mtx(286, 376, sub('h', 1), 34))
    return svg(W, H, ''.join(b), 'تانکییەک کە کونێکی لە لایە', ''), 460


# ------------------------------------------------------------------ s3-18  the hydraulic press (A small piston, B big piston, 500.0 N)
def fig_press():
    W, H = 540, 560
    FL = '#cfe9f8'
    b = []
    b.append(f'<path d="M 140,192 L 300,192 L 300,410 L 380,410 L 380,340 L 440,340 L 440,478 L 140,478 Z" fill="{FL}" stroke="none"/>')
    wall = lambda x, y, w, h: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PURP}" stroke="{PURP}" stroke-width="1.5"/>'
    b.append(wall(108, 128, 32, 382))          # left wall of B
    b.append(wall(300, 128, 32, 282))          # right wall of B
    b.append(wall(332, 380, 48, 30))           # ceiling of the channel
    b.append(wall(348, 310, 32, 100))          # left wall of A
    b.append(wall(440, 310, 32, 200))          # right wall of A
    b.append(wall(108, 478, 364, 32))          # the floor
    # pistons
    b.append(rect(140, 168, 160, 24, '#e6f1fb', PURP, 2.6))
    b.append(rect(210, 88, 22, 80, PURP, PURP, 1))
    b.append(rect(120, 14, 200, 74, '#e9e7fa', PURP, 4))
    b.append(mtx(220, 66, '500.0 N', 38, 'middle', ' font-weight="600"'))
    b.append(rect(382, 326, 56, 16, '#e6f1fb', PURP, 2.4))
    b.append(rect(400, 276, 20, 50, PURP, PURP, 1))
    b.append(rect(366, 252, 88, 24, '#e6f1fb', PURP, 2.6))
    b.append(arrow(410, 160, 410, 244, 4, 18, '#2b8ad8'))
    b.append(mtx(410, 140, '<tspan font-weight="700">F</tspan>', 38))
    b.append(mtx(60, 190, '<tspan font-style="italic">B</tspan>', 40))
    b.append(mtx(496, 400, '<tspan font-style="italic">A</tspan>', 40, 'start'))
    return svg(W, H, ''.join(b), 'پرێسی هایدرۆلیکی', ''), 380


# ------------------------------------------------------------------ s3-19  a syringe (F, P1, A1, P2, A2, v2)
def fig_syringe():
    W, H = 640, 270
    b = []
    sub = lambda s, n, size=30: f'<tspan font-style="italic">{s}</tspan><tspan font-size="{size * 0.6:.0f}" dy="{size * 0.2:.0f}">{n}</tspan>'
    out = 'M 168,84 L 360,84 C 392,84 400,116 432,116 L 520,116 L 520,156 L 432,156 C 400,156 392,188 360,188 L 168,188'
    b.append(f'<path d="{out} Z" fill="{WATER}" stroke="none"/>')
    b.append(path(out, 3.4))
    b.append(path('M 168,84 L 120,84', 3.4)); b.append(path('M 168,188 L 120,188', 3.4))
    b.append(rect(168, 86, 22, 100, '#e1ebf6', None, 2.4))
    b.append(rect(88, 128, 82, 16, '#e1ebf6', None, 2.4))
    b.append(rect(72, 106, 16, 60, '#e1ebf6', None, 2.6))
    b.append(ell(290, 136, 14, 52, 'rgba(74,159,216,.18)', '#2a7fb8', 2.4))
    b.append(ell(476, 136, 8, 20, 'rgba(74,159,216,.30)', '#2a7fb8', 2.4))
    b.append(arrow(14, 136, 66, 136, 4, 17, '#2b8ad8'))
    b.append(arrow(530, 136, 620, 136, 4.4, 17, RED))
    b.append(vec(40, 92, 'F', 30))
    b.append(vec(580, 104, 'v', 30)); b.append(mtx(596, 112, '<tspan font-size="18">2</tspan>', 30))
    b.append(mtx(230, 142, sub('P', 1), 32)); b.append(mtx(290, 66, sub('A', 1), 32))
    b.append(leader(290, 76, 290, 88))
    b.append(mtx(446, 66, sub('P', 2), 32)); b.append(leader(468, 74, 480, 114))
    b.append(mtx(470, 226, sub('A', 2), 32)); b.append(leader(474, 196, 476, 158))
    return svg(W, H, ''.join(b), 'دەرزی لێدان: شلگاز لە ڕووبەرێکی گەورەوە بۆ ڕووبەرێکی بچووک', ''), 480


# ------------------------------------------------------------------ s3-22  the brake system
def fig_brake():
    W, H = 640, 340
    b = []
    YEL = '#fbf3b2'
    NAVY = '#252a78'
    # pedal
    b.append(path('M 96,112 C 56,122 54,184 96,196', 8, NAVY))
    b.append(ln(76, 154, 150, 154, 5, NAVY))
    # master cylinder
    b.append(rect(150, 108, 168, 92, YEL, NAVY, 5))
    b.append(rect(210, 122, 100, 64, YEL, NAVY, 3))
    b.append(ln(318, 142, 440, 142, 5, NAVY)); b.append(ln(318, 166, 440, 166, 5, NAVY))
    b.append(f'<rect x="318" y="146" width="122" height="16" fill="{YEL}"/>')
    # the brake cylinder
    b.append(rect(440, 120, 96, 68, '#fff', NAVY, 5))
    b.append(rect(480, 134, 40, 40, YEL, NAVY, 3))
    b.append(ln(520, 154, 596, 154, 5, NAVY))
    # the brake drum
    b.append(path('M 566,40 A 150 150 0 0 1 566,268', 12, NAVY))
    b.append(path('M 578,46 A 150 150 0 0 1 578,262', 4, '#3a3f9a'))
    # labels
    b.append(T(104, 66, 'پایدەر', 22, 'middle', True)); b.append(mtx(104, 92, 'Pedal', 21, 'middle', ' font-weight="600"'))
    b.append(leader(86, 102, 74, 130))
    b.append(T(232, 296, 'لوولەی سەرەکی', 22, 'middle', True)); b.append(leader(240, 270, 252, 192))
    b.append(T(500, 296, 'لوولەی برێک', 22, 'middle', True)); b.append(leader(496, 270, 496, 178))
    b.append(T(460, 40, 'پەپکەی برێک', 22, 'middle', True)); b.append(leader(540, 44, 592, 70))
    b.append(T(430, 84, 'ناوپۆشی برێک', 22, 'middle', True)); b.append(leader(516, 88, 602, 96))
    return svg(W, H, ''.join(b), 'سیستەمی برێک', ''), 520


FIGS = {
    's3-03': fig_overflow, 's3-09': fig_barometer, 's3-11': fig_pipe_dx, 's3-13': fig_pipe_leaves,
    's3-14': fig_airfoil, 's3-16': fig_tank, 's3-18': fig_press, 's3-19': fig_syringe, 's3-22': fig_brake,
}
