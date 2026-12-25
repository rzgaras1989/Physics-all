"""figures of section 4: heat, particles, heating curves, calorimeter, apparatus of Joule, balloons"""
import math
from scene_lib import Sc

RED = '#d11524'
HOT = '#e0452b'
PINK = '#e8858f'
BLUE = '#2fa8e6'


def _tv(S, x, y, sub_, val, w_sub, z=24, **kw):
    """T (sub) = value, the value right aligned at x"""
    off = 14 * len(val) + 14
    S.tx(x, y, val, z, f='n', al='r', **kw)
    S.tx(x - off, y, sub_, z - 2, al='r', **kw)
    S.tx(x - off - w_sub, y, 'T', z + 2, f='m', al='r', **kw)


# --------------------------------------------------------------------------- 4-01 : particles of a can in water
def particles_fig(hot, W=470, H=436):
    S = Sc(W, H)
    S.per = 1
    S.rest = 1.0
    S.pl([(14, 92), (44, 86), (74, 94), (104, 87), (136, 92), (136, 306), (14, 306)], f='rgba(110,185,235,.62)', c=None, z=True)
    ang = math.radians(24)
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(px, py):
        return (74 + px * ca - py * sa, 200 + px * sa + py * ca)
    S.pl([rot(-23, -44), rot(23, -44), rot(23, 44), rot(-23, 44)], f='#c24a17', c='#7a2c0a', w=2.4, z=True)
    S.pl([rot(-23, -44), rot(23, -44), rot(23, -35), rot(-23, -35)], f='#222222', c=None, z=True)
    S.ci(74, 220, 13, f=None, c='#1d6fa5', w=3)
    S.pl([(86, 212), (112, 196), (140, 198), (172, 204)], f=None, c='#1d6fa5', w=3)
    cx, cy, rx, ry = 304, 198, 132, 112
    ell = [(cx + rx * math.cos(2 * math.pi * k / 48), cy + ry * math.sin(2 * math.pi * k / 48)) for k in range(48)]
    S.pl(ell, f='rgba(255,255,255,.06)', c='#1d6fa5', w=3.4, z=True)
    A = (5.0, 4.0, 1.4) if hot else (3.0, 3.0, 3.0)
    F = (2.3, 2.1, 1.0) if hot else (1.5, 1.5, 1.5)
    el = [cx, cy, rx - 3, ry - 3]
    S.add('pt', box=[176, 100, 262, 296], n=20, r=8.2, f='#c7622b', c='#8f3f12', A=A[0], fr=F[0], seed=11, el=el)
    S.add('pt', box=[262, 100, 346, 296], n=18, r=7.6, f='#aab2b8', c='#6c747a', A=A[1], fr=F[1], seed=23, el=el)
    S.add('pt', box=[346, 100, 432, 296], n=20, r=6.8, f='#1b2a6b', c='#0e1844', A=A[2], fr=F[2], seed=37, el=el)
    if hot:
        S.tx(14, 26, 'گەردیلەکانی کانزا', 22, al='l')
        S.tx(W - 10, 26, 'گەردەکانی ئاو', 22, al='r')
        S.tx(300, 62, 'گەردەکانی خواردنەوەکە', 22)
        S.ln(104, 36, 206, 120, 'ink', 1.8)
        S.ln(300, 72, 300, 130, 'ink', 1.8)
        S.ln(418, 36, 398, 124, 'ink', 1.8)
    t1, t2 = ('5', '45') if hot else ('11', '11')
    _tv(S, W - 10, 350, 'ئاو', f'= {t1}°C', 44)
    _tv(S, W - 10, 384, 'خواردنەوە', f'= {t2}°C', 112)
    S.ln(80, 338, 80, 366, 'ink', 5)
    if hot:
        S.ar(90, 352, 166, 352, RED, 7, h=20)
        S.ar(70, 352, 40, 352, '#e9a09a', 5, h=14)
        S.add('fl', x1=186, y1=318, x2=420, y2=318, n=5, r=5, c=HOT, T=2.6)
    else:
        S.ar(90, 352, 138, 352, '#e9a09a', 5, h=15)
        S.ar(70, 352, 22, 352, '#e9a09a', 5, h=15)
        S.add('fl', x1=186, y1=312, x2=420, y2=312, n=4, r=4.6, c=HOT, T=2.6)
        S.add('fl', x1=420, y1=324, x2=186, y2=324, n=4, r=4.6, c=HOT, T=2.6)
    S.tx(14, 428, 'ئاراستەی گواستنەوەی وزە', 20, al='l')
    S.tx(W - 12, H - 10, '(أ)' if hot else '(ب)', 24, al='r')
    return S.to_dict()


# --------------------------------------------------------------------------- 4-02 : the can in water at the same temperature
def can_water_fig(W=470, H=440):
    S = Sc(W, H)
    S.per = 1
    S.rest = 1.1
    S.pl([(10, 90), (60, 78), (110, 92), (160, 80), (210, 92), (260, 80), (310, 92), (360, 80), (410, 92), (460, 82), (460, 380), (10, 380)],
         f='rgba(100,185,235,.7)', c=None, z=True)
    S.pl([(150, 150), (320, 150), (320, 300), (150, 300)], f='#d9532a', c=None, z=True)
    S.pl([(150, 150), (150, 300)], c='#9c3510', w=3)
    S.pl([(320, 150), (320, 300)], c='#9c3510', w=3)
    S.add('pl', p=[150, 300, 160, 312, 235, 318, 310, 312, 320, 300], c='#9c3510', w=3, f='#c4441c')
    S.pl([(150, 150), (170, 134), (235, 128), (300, 134), (320, 150), (300, 166), (235, 172), (170, 166)], f='#ee3a1f', c='#9c3510', w=3, z=True)
    S.tx(235, 230, 'خواردنەوەکە', 25, c='#2a0d04')
    S.tx(228, 366, '= 11°C', 27, f='n', al='r')
    S.tx(126, 366, 'ئاو', 22, al='r')
    S.tx(90, 366, 'T', 30, f='m', al='r')
    # arrows in the upper part go towards the can, in the lower part away from it
    for (x1, y1, x2, y2) in [(30, 210, 142, 210), (440, 210, 328, 210)]:
        S.ar(x1, y1, x2, y2, PINK, 16, h=34)
    for (x1, y1, x2, y2) in [(142, 262, 30, 262), (328, 262, 440, 262)]:
        S.ar(x1, y1, x2, y2, '#d94650', 16, h=34)
    S.add('fl', x1=30, y1=210, x2=140, y2=210, n=3, r=5, c='#ffffff', T=2.2)
    S.add('fl', x1=440, y1=210, x2=330, y2=210, n=3, r=5, c='#ffffff', T=2.2)
    S.add('fl', x1=140, y1=262, x2=30, y2=262, n=3, r=5, c='#ffffff', T=2.2)
    S.add('fl', x1=330, y1=262, x2=440, y2=262, n=3, r=5, c='#ffffff', T=2.2)
    S.tx(14, 28, 'وزە گواستراوەکە لە', 22, al='l')
    S.tx(14, 56, 'ئاوەکەوە بۆ قوتووەکە', 22, al='l')
    S.ln(60, 68, 82, 192, 'ink', 1.8)
    S.tx(W - 14, 408, 'وزە گواستراوەکە لە', 22, al='r')
    S.tx(W - 14, 434, 'قوتووەکەوە بۆ ئاوەکە', 22, al='r')
    S.ln(410, 392, 392, 270, 'ink', 1.8)
    return S.to_dict()


# --------------------------------------------------------------------------- heating curves
def _ticks_y(S, L, base, top, ticks, yf):
    S.ln(L, 24, L, base, 'ink', 3)
    for v, lab in ticks:
        y = yf(v)
        S.ln(L - 8, y, L, y, 'ink', 3)
        S.tx(L - 12, y + 8, lab, 22, f='n', al='r')


def heat_fig(kind, W=660, H=440):
    S = Sc(W, H, D=1.4)
    L, R, base = 100, 640, 330
    if kind == 'water':
        yf = lambda T: 330 - (T + 25) * 290 / 165
        ticks = [(-25, '−25'), (0, '0'), (50, '50'), (100, '100'), (125, '125')]
        xs = [100, 142, 290, 430, 540, 622]
        T = [-25, 0, 0, 100, 100, 140]
        xl = [(142, '0.522'), (290, '3.85'), (430, '8.04'), (540, '30.6'), (591, '31.1')]
        regs = ['سەهۆڵ', 'سەهۆڵ + ئاو', 'ئاو', ['ئاو + هەڵمی', 'ئاو'], ['هەڵمی', 'ئاو']]
        spike = (474, 504, -14)
        let = 'ABCDE'
    else:
        top = 400 if kind == 'g12' else 600
        yf = (lambda T: 330 - T * 290 / 400) if kind == 'g12' else (lambda T: 330 - T * 290 / 600)
        if kind == 'g12':
            ticks = [(0, '0'), (100, '100'), (200, '200'), (300, '300'), (400, '400')]
            xs = [100, 126, 250, 370, 560, 600]
            T = [0, 80, 80, 300, 300, 400]
            xl = [(126, '1.27'), (250, '8.37'), (370, '15.8'), (560, '795'), (600, '796')]
        else:
            ticks = [(0, '0'), (150, '150'), (300, '300'), (450, '450'), (600, '600')]
            xs = [100, 126, 270, 316, 560, 600]
            T = [0, 150, 150, 300, 300, 450]
            xl = [(126, '1.85'), (270, '12.0'), (316, '16.6'), (560, '855'), (600, '857')]
        regs = ['ڕەق', 'ڕەق + شل', 'شل', 'شل + گاز', 'گاز'] if kind == 'g18' else ['ڕەق', 'ڕەق + شل', 'شل', 'گاز + شل', 'گاز']
        if kind == 'g18':
            regs = ['ڕەق', 'شل + ڕەق', 'شل', 'شل + گاز', 'گاز']
        spike = (440, 470, -14) if kind == 'g18' else (448, 478, 16)
        let = None
    ys = [yf(t) for t in T]
    # axes
    S.ln(L, 24, L, base, 'ink', 3)
    for v, lab in ticks:
        y = yf(v)
        S.ln(L - 8, y, L, y, 'ink', 3)
        S.tx(L - 12, y + 8, lab, 22, f='n', al='r')
    S.ln(L, base, R, base, 'ink', 3)
    S.tx(262, 20, 'پلەی گەرمی', 22, al='r')
    S.tx(150, 20, '(°C)', 22, f='n', al='r')
    S.tx(250, 410, 'بڕی گەرمی' if kind == 'water' else 'گەرمی', 24, al='r')
    S.tx(258, 410, '(×10³ J)' if kind == 'water' else '(kJ)', 22, f='n', al='l')
    S.ar(350, 404, 430, 404, 'ink', 3, h=14)
    fills = ['rgba(150,215,245,.55)', 'rgba(120,205,245,.6)', 'rgba(150,160,225,.45)', 'rgba(185,150,215,.4)', 'rgba(240,140,130,.42)']
    if kind != 'water':
        fills = ['rgba(150,215,245,.6)', 'rgba(190,130,150,.42)', 'rgba(240,150,150,.42)', 'rgba(150,165,225,.45)', 'rgba(150,215,245,.6)']
    for i in range(5):
        x0, x1, y0, y1 = xs[i], xs[i + 1], ys[i], ys[i + 1]
        st = i + 1
        S.pl([(x0, y0), (x1, y1), (x1, base), (x0, base)], f=fills[i], c=None, z=True, step=st, a=0, b=.5)
        S.ln(x1, y1, x1, base, 'ink', 1.6, d=[6, 5], step=st, a=.3, b=.8) if i < 4 else None
        pts = [(x0, y0), (x1, y1)]
        if i == (3 if kind == 'water' else 3) and spike:
            a, b, dy = spike
            pts = [(x0, y0), (a, y0), (a + 10, y0 + dy), (a + 20, y0 - dy * 1.2), (b, y0), (x1, y1)]
        S.ray(pts, st, c=RED, w=4.6, na=True, a=0, b=.9)
    # numbers below the axis
    for i, (x, lab) in enumerate(xl):
        al, dx = None, 0
        if kind != 'water' and i == 3: al, dx = 'r', 8
        if kind != 'water' and i == 4: al, dx = 'l', -6
        if kind == 'g18' and i == 1: al, dx = 'r', 8
        if kind == 'g18' and i == 2: al, dx = 'l', -8
        S.tx(x + dx, base + 28, lab, 22, f='n', al=al, step=min(5, i + 1), a=.3, b=.7)
    # the broken axis
    bx = (spike[0] + spike[1]) / 2 + 2
    S.pl([(bx - 4, base - 9), (bx + 4, base + 9)], c='ink', w=3)
    # names of the regions and the letters of the parts
    if kind == 'water':
        S.tx(60, 392, regs[0], 21, al='l', step=1, a=.3, b=.8)
        S.ln(84, 374, 118, 322, 'ink', 1.8, step=1, a=.3, b=.8)
        S.tx(216, 310, regs[1], 22, step=2, a=.3, b=.8)
        S.tx(364, 308, regs[2], 22, step=3, a=.3, b=.8)
        S.tx(485, 218, 'ئاو +', 21, step=4, a=.3, b=.8)
        S.tx(485, 246, 'هەڵمی', 21, step=4, a=.3, b=.8)
        S.tx(485, 274, 'ئاو', 21, step=4, a=.3, b=.8)
        S.tx(584, 240, regs[4][0], 20, step=5, a=.3, b=.8)
        S.tx(584, 268, regs[4][1], 20, step=5, a=.3, b=.8)
        for (x, y, ch, st) in [(118, 262, 'A', 1), (216, 270, 'B', 2), (352, 168, 'C', 3), (485, 82, 'D', 4), (566, 56, 'E', 5)]:
            S.tx(x, y, ch, 26, f='n', step=st, a=.3, b=.8)
        S.ln(591, ys[5] + 22, 591, base, 'ink', 1.6, d=[6, 5], step=5, a=.3, b=.8)
    else:
        S.tx(60, 392, regs[0], 21, al='l', step=1, a=.3, b=.8)
        S.ln(84, 374, 112, 322, 'ink', 1.8, step=1, a=.3, b=.8)
        mid = [(xs[1] + xs[2]) / 2, (xs[2] + xs[3]) / 2, (xs[3] + xs[4]) / 2]
        S.tx(mid[0], 312, regs[1], 22, step=2, a=.3, b=.8)
        S.tx(mid[1], 290 if kind == 'g12' else 306, regs[2], 22, step=3, a=.3, b=.8) if kind == 'g12' else (S.tx(mid[1] + 4, 140, regs[2], 22, step=3, a=.3, b=.8), S.ln(mid[1] + 6, 150, mid[1] + 16, 230, 'ink', 1.8, step=3, a=.3, b=.8))
        S.tx(mid[2], 250 if kind == 'g12' else 246, regs[3], 22, step=4, a=.3, b=.8)
        S.tx(534, 38, regs[4], 22, step=5, a=.3, b=.8)
        S.ln(566, 48, 586, 160, 'ink', 1.8, step=5, a=.3, b=.8)
    return S.to_dict()


# --------------------------------------------------------------------------- 4-11 : the five parts of the heating of ice
def stairs_fig(W=700, H=300):
    S = Sc(W, H, D=1.5)
    b = 284
    steps = [
        ([(0, b), (130, b), (130, 184)], '#00b0f0'),
        ([(130, b), (130, 184), (262, 184), (262, b)], '#9dc3e6'),
        ([(262, b), (262, 184), (410, 104), (410, b)], '#dae3f3'),
        ([(410, b), (410, 104), (556, 104), (556, b)], '#8497b0'),
        ([(556, b), (556, 104), (700, 26), (700, b)], '#404040'),
    ]
    for i, (pts, f) in enumerate(steps):
        S.pl(pts, f=f, c=None, z=True, step=i + 1, a=0, b=.55)
    S.pl([(130, b), (130, 184), (262, 184), (262, b)], f=None, c='#5b7a9c', w=1.6, z=True, step=2, a=0, b=.55)
    S.pl([(410, b), (410, 104), (556, 104), (556, b)], f=None, c='#33475b', w=1.6, z=True, step=4, a=0, b=.55)
    LAB = '#10243a'
    S.tx(100, 268, 'سەهۆڵ', 21, c=LAB, step=1, a=.3, b=.75)
    S.tx(196, 226, 'گۆڕینی سەهۆڵ', 20, c=LAB, step=2, a=.3, b=.75)
    S.tx(196, 254, 'بۆ ئاو', 20, c=LAB, step=2, a=.3, b=.75)
    S.tx(340, 266, 'ئاو', 22, c=LAB, step=3, a=.3, b=.75)
    S.tx(483, 190, 'گۆڕینی ئاو', 20, c='#0d1a27', step=4, a=.3, b=.75)
    S.tx(483, 218, 'بۆ هەڵم', 20, c='#0d1a27', step=4, a=.3, b=.75)
    S.tx(628, 196, 'هەڵم', 22, c='#eaf6d4', step=5, a=.3, b=.75)
    F = [
        (74, 140, [('Q', '1'), (' = ',), ('m',), ('C', 'p'), ('Δ',), ('T',)]),
        (200, 168, [('Q', '2'), (' = ',), ('m',), ('L', 'f')]),
        (334, 98, [('Q', '3'), (' = ',), ('m',), ('C', 'p'), ('Δ',), ('T',)]),
        (483, 84, [('Q', '4'), (' = ',), ('m',), ('L', 'v')]),
        (592, 28, [('Q', '5'), (' = ',), ('m',), ('C', 'p'), ('Δ',), ('T',)]),
    ]
    for i, (x, y, parts) in enumerate(F):
        S.sy(x, y, parts, 21, step=i + 1, a=.3, b=.75)
    return S.to_dict()


# --------------------------------------------------------------------------- 4-17 : a block and a wall
def block_wall_fig(W=640, H=230):
    S = Sc(W, H)
    S.per = 1
    S.rest = 1.0
    for k, x0 in enumerate([30, 250, 470]):
        S.pl([(x0, 14), (x0 + 16, 14), (x0 + 16, 176), (x0, 176)], f='#f4efb8', c='#5a5a40', w=2.4, z=True)
    S.tx(40, 218, '(أ)', 25)
    S.tx(260, 218, '(ب)', 25)
    S.tx(480, 218, '(ج)', 25)
    # (a) the block goes to the wall
    mv = {'dx': -92, 'dy': 0, 'T': 3.2, 'm': 'hold', 'f': .85, 'e': 1}
    S.add('pl', p=[190, 138, 226, 138, 226, 174, 190, 174], z=1, f='#1fa5e6', c='#0f6ea0', w=2.4, mv=mv)
    S.ar(184, 156, 128, 156, '#e0452b', 7, h=20, mv=mv)
    # (b) the block is at rest
    S.add('pl', p=[372, 138, 408, 138, 408, 174, 372, 174], z=1, f='#1fa5e6', c='#0f6ea0', w=2.4)
    # (c) it goes away from the wall
    mv2 = {'dx': 92, 'dy': 0, 'T': 3.2, 'm': 'hold', 'f': .85, 'e': 1}
    S.add('pl', p=[534, 138, 570, 138, 570, 174, 534, 174], z=1, f='#1fa5e6', c='#0f6ea0', w=2.4, mv=mv2)
    S.ar(494, 156, 530, 156, '#e0452b', 9, h=22, mv=mv2)
    return S.to_dict()


# --------------------------------------------------------------------------- 4-15 : the balloon on isothermal change
def _balloon_outline(cx, cy, rx, ry, n=60):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        x = math.cos(a)
        y = math.sin(a)
        sq = 1 + .09 * y             # narrower at the bottom, like a balloon
        pts.append((cx + rx * x * sq, cy + ry * y))
    return pts


def balloon_iso_fig(W=430, H=470):
    S = Sc(W, H, D=1.4)
    S.per = 1
    S.rest = 3.6
    cx, cy = 215, 226
    S.pl(_balloon_outline(cx, cy, 104, 128), f='#a3203d', c='#6e1128', w=3, z=True)
    S.ci(cx - 6, cy - 10, 70, f='rgba(255,235,240,.28)', c=0)
    S.pl([(cx - 8, cy + 126), (cx + 8, cy + 126), (cx, cy + 140)], f='#7a1530', c=None, z=True)
    for k in range(10):
        a = math.radians(-90 + k * 36 + 18)
        x1, y1 = cx + math.cos(a) * 190, cy + math.sin(a) * 200
        x2, y2 = cx + math.cos(a) * 124, cy + math.sin(a) * 140
        S.ar(x1, y1, x2, y2, '#e58a9a', 11, h=26, step=1, a=0, b=.5)
        S.add('fl', x1=x1, y1=y1, x2=x2, y2=y2, n=2, r=5, c='#ffffff', T=2.0, st=1)
    for k in range(8):
        a = math.radians(-90 + k * 45 + 10)
        S.ar(cx + math.cos(a) * 18, cy - 4 + math.sin(a) * 18, cx + math.cos(a) * 74, cy - 4 + math.sin(a) * 78, '#46b3ec', 9, h=22, step=2, a=0, b=.5)
        S.add('fl', x1=cx + math.cos(a) * 18, y1=cy - 4 + math.sin(a) * 18, x2=cx + math.cos(a) * 76, y2=cy - 4 + math.sin(a) * 80, n=2, r=4.4, c='#ffffff', T=2.0, st=2)
    S.tx(cx, cy + 4, 'W', 30, f='m', c='#ffffff', step=2, a=.3, b=.8)
    S.tx(W - 40, 112, 'Q', 32, f='m', step=1, a=.3, b=.8)
    return S.to_dict()


# --------------------------------------------------------------------------- 4-16 : the gas bottle and the balloon
def bottle_balloon_fig(W=340, H=500):
    S = Sc(W, H)
    S.per = 1
    S.rest = 4.4
    cx = 170
    # the bottle
    S.pl([(88, 470), (88, 410), (110, 372), (150, 358), (190, 358), (230, 372), (252, 410), (252, 470), (236, 480), (104, 480)], f='#aeb6bd', c='#5d676e', w=2.6, z=True)
    S.pl([(120, 372), (130, 366), (150, 360), (150, 480), (104, 480), (96, 470), (96, 412)], f='rgba(255,255,255,.3)', c=None, z=True)
    S.pl([(146, 358), (194, 358), (190, 340), (150, 340)], f='#8a9299', c='#4f585f', w=2.4, z=True)
    S.pl([(154, 340), (186, 340), (186, 300), (154, 300)], f='#c9702a', c='#7c3f0e', w=2.4, z=True)
    S.pl([(186, 330), (216, 330), (216, 316), (186, 316)], f='#c9702a', c='#7c3f0e', w=2.2, z=True)
    S.pl([(216, 306), (222, 306), (222, 340), (216, 340)], f='#98a0a6', c='#4f585f', w=2, z=True)
    S.pl([(160, 300), (180, 300), (176, 270), (164, 270)], f='#e0902f', c='#8a4c10', w=2, z=True)
    S.add('fl', x1=cx, y1=346, x2=cx, y2=258, n=4, r=4.4, c='#ffd9a0', T=2.2)
    S.pl([(cx - 6, 252), (cx + 6, 252), (cx + 10, 274), (cx - 10, 274)], f='#e0902f', c='#8a4c10', w=2, z=True)
    # the balloon grows
    mv = {'dx': 0, 'dy': 0, 'T': 8, 'm': 'hold', 'f': .8, 'sc': [cx, 262, .52, 1]}
    S.add('ci', x=cx, y=170, r=96, f='#f0a030', c='#c97a10', w=3, mv=mv)
    S.add('ci', x=cx - 20, y=146, r=60, f='rgba(255,230,160,.32)', c=0, mv=mv)
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        S.ar(cx + math.cos(a) * 24, 170 + math.sin(a) * 24, cx + math.cos(a) * 74, 170 + math.sin(a) * 74, '#46b3ec', 10, h=24, mv=mv)
    S.tx(cx, 180, 'W', 30, f='m', c='#ffffff', mv=mv)
    S.tx(W - 8, 306, 'بالۆن', 22, al='r')
    S.ln(W - 60, 292, 238, 236, 'ink', 1.8)
    S.tx(W - 8, 428, 'بوتڵ', 22, al='r')
    S.ln(W - 54, 412, 246, 410, 'ink', 1.8)
    return S.to_dict()


# --------------------------------------------------------------------------- 4-04 : apparatus of Joule
def joule_fig(W=300, H=370):
    S = Sc(W, H)
    S.per = 1
    S.rest = 3.4
    S.add('jl', x=0, y=0, s=1, T=7)
    return S.to_dict()


# --------------------------------------------------------------------------- 4-06 : the calorimeter
def calorimeter_fig(W=500, H=540):
    S = Sc(W, H)
    S.per = 1
    S.rest = 3.2
    d = 84
    X = lambda x: x + d
    S.pl([(X(78), 120), (X(78), 420), (X(100), 438), (X(260), 438), (X(282), 420), (X(282), 120)], c='#8d969c', w=18)
    S.pl([(X(108), 124), (X(108), 408), (X(120), 418), (X(240), 418), (X(252), 408), (X(252), 124)], c='#46525a', w=3.4)
    S.pl([(X(110), 152), (X(250), 152), (X(250), 408), (X(238), 416), (X(122), 416), (X(110), 408)], f='rgba(125,210,238,.62)', c=None, z=True)
    S.pl([(X(60), 104), (X(300), 104), (X(300), 124), (X(60), 124)], f='#a9b3ba', c='#5d6a73', w=2.4, z=True)
    # the stirrer
    mvs = {'dx': 0, 'dy': 22, 'T': 2.6, 'm': 'tri'}
    S.add('pl', p=[X(140), 56, X(140), 372], c='#eef1f3', w=7, mv=mvs)
    S.add('pl', p=[X(122), 372, X(158), 372, X(158), 384, X(122), 384], z=1, f='#eef1f3', c='#7a858c', w=2, mv=mvs)
    # the thermometer: the red column rises
    S.pl([(X(208), 44), (X(218), 44), (X(218), 340), (X(208), 340)], f='rgba(255,255,255,.75)', c='#6b7780', w=2.4, z=True)
    S.ci(X(213), 344, 9, f='#e02020', c='#a01010', w=2)
    S.add('pl', p=[X(211), 338, X(215), 338, X(215), 230, X(211), 230], z=1, f='#e02020', c=0, mv={'dx': 0, 'dy': 0, 'T': 8, 'm': 'hold', 'f': .9, 'sy': [338, .35, 1]})
    # the hot sample falls into the water
    S.add('ci', x=X(176), y=70, r=18, f='#f08a2a', c='#a04e0e', w=2.4, mv={'dx': 0, 'dy': 322, 'T': 8, 'm': 'hold', 'f': .28, 'e': 1})
    S.ci(X(176), 392, 18, f='#9fb3c0', c='#44505a', w=2.4)
    # labels
    S.tx(X(100), 34, 'تێکۆدەر', 22, al='r')
    S.ln(X(112), 40, X(138), 62, 'ink', 1.8)
    S.tx(X(300), 28, 'گەرمی پێو', 22, al='r')
    S.ln(X(252), 36, X(220), 56, 'ink', 1.8)
    S.tx(W - 8, 124, 'دەمەوانە', 22, al='r')
    S.ln(W - 64, 112, X(300), 112, 'ink', 1.8)
    S.tx(W - 30, 280, 'ئاو', 22, al='r')
    S.ln(W - 60, 270, X(190), 262, 'ink', 1.8)
    for i, t in enumerate(['دەفرێکی', 'دەرەکی', 'جیاکەرەوە']):
        S.tx(66, 236 + i * 28, t, 22)
    S.ln(100, 292, X(76), 340, 'ink', 1.8)
    S.tx(58, 392, 'دەفری', 22)
    S.tx(58, 420, 'ناوەوە', 22)
    S.ln(92, 408, X(112), 398, 'ink', 1.8)
    S.tx(X(176), 500, 'ماددەی تاقیکردنەوە', 22)
    S.ln(X(176), 482, X(176), 414, 'ink', 1.8)
    return S.to_dict()


# --------------------------------------------------------------------------- 4-09, 4-10 : levels of energy
def _barrow(S, x, y0, y1, step, w=18, hw=46, hl=36, f='rgba(238,110,110,.86)'):
    """a block arrow along the vertical from y0 to y1"""
    d = -1 if y1 < y0 else 1
    yh = y1 - d * hl
    S.pl([(x - w / 2, y0), (x - w / 2, yh), (x - hw / 2, yh), (x, y1), (x + hw / 2, yh), (x + w / 2, yh), (x + w / 2, y0)], f=f, c=None, z=True, step=step, a=0, b=.5)


def levels_fig(kind, W=760, H=300):
    S = Sc(W, H, D=1.9)
    if kind == 'melt':
        yt, ym, yb = 26, 124, 270
        big = ['وزەی وەرگیراو بۆ', 'تێکشکاندنی بەندی نێوان', 'گەردەکانی بلووری', 'سەهۆڵەکە.']
        down = ['ئەو وزە پێدراوەی کاتی پێکهێنانی', 'بەندی لاوازتر لە نێوان گەردەکانی', 'ئاوە شلەکەدا.']
        net = ['بەرئەنجامی وزەی دراو بە', 'سەهۆڵەکە بۆ ئەوەی بیکات بە', 'ئاو و ئەوەش دەکاتە ماتە', 'گەرمی شلبوونەوەی سەهۆڵەکە']
        xdown, xnet, xe, ynet0 = 448, 392, 730, 124
        ytxt, yd0 = 52, 150
    else:
        yt, ym, yb = 96, 136, 270
        big = ['وزەی وەرگیراو بۆ', 'تێکشکاندنی بەندی', 'نێوان گەردەکانی', 'ئاوە شلەکە']
        down = ['وزەی بەرهەمهاتوو لە دروست', 'بوونی بەندی نێوان گەردەکانی', 'ئاو لە دۆخی هەڵمدا.']
        net = ['بەرئەنجامی ئەو وزە زیادکراوە بۆ', 'ئاو بۆ ئەوەی بگۆڕێت بۆ هەڵم', 'یەکسانە بە ماتە وزەی', 'بەهەڵمبوونی ئاو']
        xdown, xnet, xe, ynet0 = 448, 392, 730, 136
        ytxt, yd0 = 52, 168
    S.ln(20, yt, xe + 26, yt, '#7a1020', 6)
    S.ln(20, ym, xdown + 30, ym, '#1f6fb0', 6)
    S.ln(20, yb, xe + 26, yb, '#123a7a', 6)
    # 1 : the energy that is taken up to separate the molecules
    _barrow(S, xe, yb - 4, yt + 8, 1)
    S.add('fl', x1=xe, y1=yb - 10, x2=xe, y2=yt + 50, n=3, r=5, c='#ffffff', T=2.4, st=1)
    for i, t in enumerate(big):
        S.tx(xe - 44, (156 if kind == 'melt' else 168) + i * 28, t, 21, al='r', step=1, a=.3, b=.8)
    # 2 : the energy that is given back when the weaker bonds of the next state are formed
    _barrow(S, xdown, yt + 4, ym - 4, 2, w=14, hw=34, hl=26)
    if kind == 'melt':
        for i, t in enumerate(down):
            S.tx(xdown - 28, 52 + i * 28, t, 21, al='r', step=2, a=.3, b=.8)
    else:
        for i, t in enumerate(down):
            S.tx(xdown - 34, 24 + i * 27, t, 21, al='r', step=2, a=.3, b=.8)
        S.ln(xdown - 40, 66, xdown - 4, 100, 'ink', 1.8, step=2, a=.3, b=.8)
    # 3 : what is left is the latent heat
    S.pl([(30, ym + 10), (xnet + 40, ym + 10), (xnet + 40, yb - 6), (30, yb - 6)], f='rgba(255,236,140,.38)', c=None, z=True, step=3, a=0, b=.5)
    _barrow(S, xnet, yb - 8, ym + 6, 3)
    S.add('fl', x1=xnet, y1=yb - 12, x2=xnet, y2=ym + 44, n=3, r=5, c='#ffffff', T=2.4, st=3)
    for i, t in enumerate(net):
        S.tx(xnet - 34, ym + 38 + i * 27, t, 21, al='r', step=3, a=.3, b=.8)
    return S.to_dict()
