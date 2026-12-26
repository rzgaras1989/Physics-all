"""grade 11, section 3: force diagrams (free-body diagrams, cars, inclines)"""
import math
from scene_lib import Sc
from fig11lib import parts, rot

AB = '#1d8fd1'        # arrows of the book
NV = '#1e3a8a'
PK = '#d6247e'


def A(S, x1, y1, x2, y2, c=AB, w=5, step=0, h=18, **kw):
    return S.ar(x1, y1, x2, y2, c=c, w=w, h=h, step=step, **kw)


def FL(S, x, y, sub, z=30, al='l', c=NV, step=0, tail=''):
    """F with a Kurdish word as subscript;  al 'l': F starts at x.   tail: extra text after (Latin only)"""
    s = 'F_{%s}' % sub + tail
    return S.sy(x, y, parts(s), z=z, al=al, c=c, step=step)


def FV(S, x, y, word=None, z=32, c=NV, step=0, sub=None):
    """F with a vector arrow above it; a Kurdish word (plain text) to its right, or a Latin subscript"""
    S.sy(x, y, parts('F' + ('_{%s}' % sub if sub else '')), z=z, al='l', c=c, step=step)
    S.ar(x + z * 0.06, y - z * 1.02, x + z * 0.62, y - z * 1.02, c=c, w=2.2, h=8, step=step)
    if word: S.tx(x + z * 0.95, y, word, z=z * 0.86, al='l', c=c, step=step)


def car(S, x, y, k=1.0, col='#9aa7b4', step=0, fl=1):
    """a saloon car seen from the side, facing right; (x, y) = ground under the middle"""
    P = lambda pts: [(x + px * k * fl, y + py * k) for px, py in pts]
    S.pl(P([(-120, -22), (-122, -44), (-96, -52), (-62, -56), (-38, -86), (30, -86), (66, -58), (112, -52), (124, -40), (124, -22), (100, -18), (-100, -18)]), f=col, c='#5c6672', w=2.2, z=True, step=step)
    S.pl(P([(-34, -80), (-54, -58), (-10, -58), (-10, -80)]), f='#cfe6f5', c='#5c6672', w=1.8, z=True, step=step)
    S.pl(P([(-2, -80), (-2, -58), (56, -58), (34, -80)]), f='#cfe6f5', c='#5c6672', w=1.8, z=True, step=step)
    S.ln(x - 118 * k, y - 36 * k, x + 118 * k, y - 36 * k, c='#7d8a98', w=1.6, step=step)
    for wx in (-72, 74):
        S.ci(x + wx * k * fl, y - 16 * k, 21 * k, f='#2b2f36', c='#111', w=2, step=step)
        S.ci(x + wx * k * fl, y - 16 * k, 10 * k, f='#c8ced6', c='#8a929c', w=1.5, step=step)
    S.ln(x - 140 * k, y + 5 * k, x + 140 * k, y + 5 * k, c='#222', w=2.4, step=step)


def box(S, x, y, w, h, f='#4a7fc8', c='#2f5aa0', step=0):
    return S.pl([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], f=f, c=c, w=2.4, z=True, step=step)


def f_k3_02():
    S = Sc(780, 300, 1.7)
    # (b) on the left : a car on the road
    car(S, 200, 190, 1.0); A(S, 200, 40, 200, 235, c=AB, w=4, step=1); A(S, 200, 235, 200, 40, c=AB, w=4, step=1)
    A(S, 200, 140, 285, 140, c=AB, w=4, step=1)
    S.ln(120, 230, 150, 200, c='ink', w=1.8, step=1); S.tx(100, 256, 'ڕێگا', z=26, step=1); S.tx(300, 262, '(ب)', z=26, step=1)
    # (a) on the right : a car near a barrier
    S.pl([(494, 30), (518, 30), (518, 195), (494, 195)], f='#e3c07a', c='#a77f33', w=2, z=True, step=2)
    for yy in range(48, 190, 22): S.ln(494, yy, 518, yy, c='#a77f33', w=1.4, step=2)
    S.tx(560, 44, 'بەربەست', z=24, al='r', step=2) if False else S.tx(470, 40, 'بەربەست', z=24, al='r', step=2)
    car(S, 650, 190, 1.0, step=2); A(S, 650, 40, 650, 235, c=AB, w=4, step=2); A(S, 650, 235, 650, 40, c=AB, w=4, step=2)
    A(S, 650, 140, 735, 140, c=AB, w=4, step=2)
    A(S, 506, 150, 506, 70, c=AB, w=4, step=2); A(S, 506, 70, 506, 150, c=AB, w=4, step=2); A(S, 494, 120, 430, 120, c=AB, w=4, step=2)
    S.tx(750, 262, '(أ)', z=26, step=2)
    return S


def f_k3_08():
    S = Sc(560, 300, 1.7)
    cx, cy = 290, 110
    S.ci(cx, cy, 62, f='#7a2e2e', c='#4d1717', w=3, step=0)
    A(S, cx, cy, 90, cy, c=NV, w=5, step=1); A(S, cx, cy, 500, cy, c='#111827', w=5, step=1)
    A(S, cx, cy, cx, 255, c=AB, w=6, step=1)
    FL(S, 40, 190, 'شەقەکە', z=32, step=1); FL(S, 420, 190, 'لێکخشاندن', z=32, step=1); FL(S, 300, 285, 'کێشکردن', z=32, step=1)
    return S


def f_k3_10():
    S = Sc(560, 460, 1.7)
    cx, cy = 280, 250
    box(S, cx, cy, 96, 44)
    A(S, cx, cy - 22, cx, 80, c=NV, w=4, step=1); FL(S, 150, 56, 'ڕێگاکە لە سەر ئۆتۆمبیلەکە', z=28, step=1)
    A(S, cx - 48, cy, 120, cy, c=NV, w=4, step=2); FL(S, 20, cy - 24, 'لێکخشاندن', z=28, step=2)
    A(S, cx + 48, cy - 10, 440, 175, c=NV, w=4, step=3); FL(S, 450, 170, 'گرژی', z=28, step=3)
    A(S, cx, cy + 22, cx, 410, c=NV, w=4, step=4); FL(S, cx + 16, 440, 'کێشکردن', z=28, step=4)
    return S


def f_k3_12():          # net force : two forces on a crate and their sum
    S = Sc(840, 440, 1.7)
    S.pl([(10, 10), (830, 10), (830, 430), (10, 430)], f='#fff7d1', c='#222', w=3, z=True)
    S.ln(10, 150, 830, 150, c='#222', w=2.4); S.ln(10, 290, 830, 290, c='#222', w=2.4); S.ln(420, 10, 420, 430, c='#222', w=3)
    def crate(x, y, st):
        S.pl([(x - 58, y - 32), (x + 58, y - 32), (x + 58, y + 32), (x - 58, y + 32)], f='#8c8f94', c='#222', w=3, z=True, step=st)
        S.pl([(x - 40, y + 14), (x - 28, y - 10), (x - 18, y + 16), (x - 6, y - 14), (x + 6, y + 18), (x + 18, y - 12), (x + 30, y + 14)], c='#222', w=2.2, step=st)
    Ar = lambda x1, x2, y, st: A(S, x1, y, x2, y, c=PK, w=3.5, step=st, h=14)
    N = lambda x, y, t, al, st: S.sy(x, y, parts(t), z=31, al=al, step=st)
    x = 200; rx = 590
    for i, y in enumerate((80, 220, 360)):
        st = i + 1
        crate(x, y, st); crate(rx, y, st)
        S.ln(394, y - 7, 424, y - 7, c='#222', w=3, step=st); S.ln(394, y + 7, 424, y + 7, c='#222', w=3, step=st)
        S.pl([(424, y - 18), (442, y), (424, y + 18)], c='#222', w=2.4, step=st)
        if i == 0:
            Ar(x + 58, x + 120, y - 12, st); Ar(x + 58, x + 120, y + 12, st); N(x + 130, y - 4, '5 {N}', 'l', st); N(x + 130, y + 22, '5 {N}', 'l', st)
            Ar(rx + 58, rx + 170, y, st); N(rx + 114, y - 16, '10 {N}', None, st)
        elif i == 1:
            Ar(x - 58, x - 118, y, st); N(x - 126, y + 8, '5 {N}', 'r', st); Ar(x + 58, x + 118, y, st); N(x + 128, y + 8, '5 {N}', 'l', st)
            N(rx + 100, y + 9, '0 {N}', None, st)
        else:
            Ar(x - 58, x - 118, y, st); N(x - 126, y + 8, '5 {N}', 'r', st); Ar(x + 58, x + 170, y, st); N(x + 112, y - 16, '10 {N}', None, st)
            Ar(rx + 58, rx + 118, y, st); N(rx + 128, y + 8, '5 {N}', 'l', st)
    return S


def f_k3_11():
    S = Sc(640, 420, 1.7)
    car(S, 320, 262, 1.3, col='#c9a227')
    A(S, 320, 205, 96, 205, c=NV, w=4, step=1); A(S, 320, 205, 556, 205, c=NV, w=4, step=1)
    A(S, 320, 262, 320, 24, c=NV, w=4, step=1); A(S, 320, 262, 320, 408, c=NV, w=4, step=1)
    FV(S, 96, 168, 'بەرگری', z=34, step=1); FV(S, 440, 168, 'بەرەوپێش', z=34, step=1); FV(S, 342, 400, 'گیشکردن', z=34, step=1)
    return S


def tilt(S, o, k=1, deg=35):
    """unit vectors on screen for a slope that descends to the right: (along down-slope, perpendicular up)"""
    a = math.radians(deg)
    return (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))


def book(S, o, deg=35, L=120, T=26, step=0):
    pts = [(-L / 2, -T / 2), (L / 2, -T / 2), (L / 2, T / 2), (-L / 2, T / 2)]
    S.pl(rot(pts, deg, o[0], o[1]), f='#e46a5a', c='#b02a1d', w=2.4, z=True, step=step)


def f_k3_14():
    S = Sc(660, 440, 1.7)
    o = (330, 225); d, n = tilt(S, o, 1)
    S.ln(o[0] - d[0] * 210, o[1] - d[1] * 210, o[0] + d[0] * 210, o[1] + d[1] * 210, c='#f0d9a6', w=18, step=0)
    book(S, o, 35, 130, 26)
    A(S, o[0], o[1], o[0] + n[0] * 150, o[1] + n[1] * 150, step=1); S.sy(330, 40, parts('F_{مێزەکە لەسەر کتێبەکەیە} = 18 {N}'), z=27, c=NV, step=1)
    A(S, o[0], o[1], o[0] - d[0] * 95, o[1] - d[1] * 95, step=2); S.sy(250, 226, parts('F_{لێکخشاندن} = 11 {N}'), z=27, al='r', c=NV, step=2)
    A(S, o[0], o[1], o[0], o[1] + 175, step=3); S.sy(330, 428, parts('F_{کێشکردن لەسەر کتێبەکە} = 22 {N}'), z=27, c=NV, step=3)
    return S


def slope_axes(S, o, ext=(150, 210), step=0, lab=True):
    d, n = tilt(S, o, 1)
    S.ln(o[0] - d[0] * ext[1] * .6, o[1] - d[1] * ext[1] * .6, o[0] + d[0] * ext[1], o[1] + d[1] * ext[1], c='#6b7a93', w=3, step=step)
    S.ln(o[0] - n[0] * ext[0] * .8, o[1] - n[1] * ext[0] * .8, o[0] + n[0] * ext[0], o[1] + n[1] * ext[0], c='#6b7a93', w=3, step=step)
    if lab:
        S.sy(o[0] + d[0] * ext[1] + 10, o[1] + d[1] * ext[1] + 8, parts('x'), z=28, al='l', step=step)
        S.sy(o[0] + n[0] * ext[0] + 8, o[1] + n[1] * ext[0] - 4, parts('y'), z=28, al='l', step=step)
    return d, n


def f_k3_15():
    S = Sc(560, 460, 1.7)
    o = (260, 215)
    d, n = slope_axes(S, o, (180, 250))
    A(S, o[0], o[1], o[0] + n[0] * 150, o[1] + n[1] * 150, step=1); S.sy(o[0] + n[0] * 150 + 14, o[1] + n[1] * 150 + 10, parts('18 {N}'), z=28, al='l', step=1)
    A(S, o[0], o[1], o[0] - d[0] * 92, o[1] - d[1] * 92, step=2); S.sy(o[0] - d[0] * 92 + 18, o[1] - d[1] * 92 - 24, parts('11 {N}'), z=28, al='l', step=2)
    A(S, o[0], o[1], o[0], o[1] + 185, step=3); S.sy(o[0] + 18, o[1] + 205, parts('22 {N}'), z=28, al='l', step=3)
    return S


def f_k3_16():
    S = Sc(640, 440, 1.7)
    by = 390; ang = 35; t = math.tan(math.radians(ang))
    xr = 560
    S.ln(30, by, 590, by, c='ink', w=3)
    S.ln(xr - 500, by - 500 * t, xr, by, c='#6b7a93', w=3.4)
    o = (xr - 360, by - 360 * t)
    d, n = tilt(S, o, 1)
    S.ln(o[0], o[1], o[0] - t * (by - o[1]), by, c='#6b7a93', w=3.4)         # -y axis down to the base
    S.ln(o[0], o[1], o[0] + n[0] * 120, o[1] + n[1] * 120, c='#6b7a93', w=3.4)                    # +y axis
    book(S, o, ang, 110, 22)
    A(S, o[0], o[1], o[0], by - 6, c=AB, w=4, step=1)
    S.pl([(o[0] + 24, by), (o[0] + 24, by - 24), (o[0], by - 24)], c='ink', w=2.4)
    S.arc(o[0], o[1], 80, -270, -235, c='ink', w=2.6, step=1)
    S.tx(o[0] - 36, o[1] + 96, 'θ', z=34, f='e', step=1)
    S.arc(xr, by, 90, -180, -180 + ang, c='ink', w=2.6)
    S.sy(xr - 190, by - 18, parts('35{°}'), z=28, al='l')
    S.sy(xr + 16, by - 4, parts('x'), z=28, al='l'); S.sy(o[0] + n[0] * 120 + 12, o[1] + n[1] * 120 + 6, parts('y'), z=28, al='l')
    return S


def f_k3_17():
    S = Sc(600, 500, 1.7)
    o = (250, 200)
    d, n = slope_axes(S, o, (190, 260))
    A(S, o[0], o[1], o[0] + n[0] * 150, o[1] + n[1] * 150, step=1); S.sy(o[0] + n[0] * 150 + 16, o[1] + n[1] * 150 + 8, parts('18 {N}'), z=28, al='l', step=1)
    A(S, o[0], o[1], o[0] - d[0] * 92, o[1] - d[1] * 92, step=2); S.sy(o[0] - d[0] * 92 + 18, o[1] - d[1] * 92 - 24, parts('11 {N}'), z=28, al='l', step=2)
    W = (o[0], o[1] + 185)
    A(S, o[0], o[1], W[0], W[1], c=AB, step=3); S.sy(W[0] - 16, W[1] + 36, parts('22 {N}'), z=28, al='r', step=3)
    Px = (o[0] + d[0] * 105, o[1] + d[1] * 105)          # 13 N along +x
    Py = (W[0] - Px[0] + o[0], W[1] - Px[1] + o[1])      # the other component : 18 N along -y
    A(S, o[0], o[1], Px[0], Px[1], c=PK, w=4.5, step=4); S.ln(Px[0], Px[1], W[0], W[1], c=PK, w=3.2, d=[9, 6], step=4)
    A(S, o[0], o[1], Py[0], Py[1], c=PK, w=4.5, step=4); S.ln(Py[0], Py[1], W[0], W[1], c=PK, w=3.2, d=[9, 6], step=4)
    S.sy(Px[0] + 16, Px[1] - 18, parts('13 {N}'), z=28, al='l', c=PK, step=4)
    S.sy((Px[0] + W[0]) / 2 + 22, (Px[1] + W[1]) / 2 + 20, parts('18 {N}'), z=28, al='l', c=PK, step=4)
    return S


def f_k3_18():
    S = Sc(480, 220, 1.7)
    o = (130, 150); d, n = tilt(S, o, 1)
    book(S, o, 35, 140, 28)
    A(S, o[0], o[1], o[0] + d[0] * 90, o[1] + d[1] * 90, step=1)
    S.sy(250, 54, parts('F_{بەرەنجام} = 2 {N}'), z=30, c=NV, step=1)
    return S


def f_k3_48():          # a television at rest on a table : the normal force balances the weight
    S = Sc(520, 560, 1.7)
    S.pl([(24, 120), (400, 120), (400, 372), (24, 372)], f='#3b3f44', c='#1d2024', w=4, z=True)
    S.pl([(44, 140), (380, 140), (380, 340), (44, 340)], f='#6c7176', c='#25282c', w=3, z=True)
    S.pl([(70, 150), (190, 150), (140, 330), (60, 330)], f='#9aa1a8', c='#9aa1a8', w=1, z=True)
    S.ln(240, 356, 292, 356, c='#c1121f', w=7); S.ln(120, 356, 150, 356, c='#222', w=6)
    S.pl([(0, 396), (424, 396), (424, 416), (0, 416)], f='#b83a2e', c='#7a2018', w=3, z=True)
    for x in (44, 360): S.pl([(x, 416), (x + 24, 416), (x + 24, 556), (x, 556)], f='#b83a2e', c='#7a2018', w=3, z=True)
    S.pl([(0, 396), (424, 396), (424, 404), (0, 404)], f='#d86a55', c='#d86a55', w=1, z=True)
    cx = 212
    A(S, cx, 246, cx, 30, c=AB, w=5, step=1); A(S, cx, 246, cx, 520, c=AB, w=5, step=1)
    S.dot(cx, 246, c=AB, r=9, step=1)
    FV(S, cx + 40, 76, None, z=34, step=1, sub='n'); S.sy(cx + 120, 76, parts('= n'), z=34, al='l', step=1)
    FV(S, cx + 40, 470, None, z=34, step=1, sub='g')
    return S


def f_k3_49():          # a block on an incline : F_n is perpendicular to the surface
    S = Sc(640, 560, 1.7)
    th = 15; t = math.tan(math.radians(th))
    by = 440; x0, x1 = 30, 600
    S.ln(x0, by, x1, by, c='ink', w=3)
    S.ln(x0, by - (x1 - x0) * t, x1, by, c='#1e4f8f', w=9)
    c = (330, by - (x1 - 330) * t)
    d, n = tilt(S, c, deg=th)
    pts = [(-70, -140), (70, -140), (70, 4), (-70, 4)]
    S.pl(rot(pts, th, c[0], c[1]), f='#dfe4f2', c='#c3cbe0', w=2, z=True)
    O = (c[0], c[1] - 110)
    S.ln(c[0], 20, c[0], O[1], c='ink', w=3, d=[14, 12])
    A(S, c[0], O[1], c[0] + n[0] * 200, O[1] + n[1] * 200, c='#1e4f8f', w=6, step=1, h=26)
    A(S, c[0], O[1], c[0], by + 60, c='#1e4f8f', w=6, step=1, h=26)
    S.arc(c[0], O[1], 120, -90, -90 + th, c='ink', w=2.6, step=1)
    S.tx(c[0] + 52, O[1] - 134, 'θ', z=34, f='e', step=1)
    S.arc(x1, by, 150, -180, -180 + th, c='ink', w=2.6)
    S.tx(x1 - 196, by - 12, 'θ', z=34, f='e')
    FV(S, c[0] + n[0] * 200 + 18, O[1] + n[1] * 200 + 6, None, z=34, step=1, sub='n')
    FV(S, c[0] + 28, by + 80, None, z=34, step=1, sub='g')
    return S


def f_k3_56():          # forces on a box : axes, F_n, F_g, F_k, F_a at 30 degrees
    S = Sc(640, 560, 1.7)
    o = (330, 270)
    S.ar(o[0], 540, o[0], 20, c='ink', w=3, h=16); S.ln(60, o[1], 600, o[1], c='ink', w=3)
    S.sy(o[0] - 36, 38, parts('y'), z=32, al='r'); S.sy(608, o[1] + 30, parts('x'), z=32, al='l')
    S.pl([(o[0] - 52, o[1] - 52), (o[0] + 52, o[1] - 52), (o[0] + 52, o[1] + 52), (o[0] - 52, o[1] + 52)], f='#ece0c8', c='#c9b98f', w=2, z=True)
    S.ln(o[0], o[1], o[0], o[1], c='ink', w=1)
    A(S, o[0], o[1], o[0], 70, step=1); FV(S, o[0] + 26, 100, None, z=34, step=1, sub='n')
    A(S, o[0], o[1], o[0], 500, step=2); FV(S, o[0] + 26, 470, None, z=34, step=2, sub='g')
    A(S, o[0], o[1], 150, o[1], step=3); FV(S, 156, o[1] - 34, None, z=34, step=3, sub='k')
    a = math.radians(30)
    A(S, o[0], o[1], o[0] + 200 * math.cos(a), o[1] - 200 * math.sin(a), step=4); FV(S, o[0] + 150, o[1] - 130, None, z=34, step=4, sub='a')
    S.arc(o[0], o[1], 110, -30, 0, c='ink', w=2.6, step=4); S.sy(o[0] + 126, o[1] - 18, parts('30{°}'), z=28, al='l', step=4)
    return S


def f_k3_62():          # (a) a falling object with air resistance, (b) a block pulled along a surface
    S = Sc(640, 400, 1.7)
    cx = 490
    S.ci(cx, 200, 34, f='#ffffff', c='ink', w=2.6)
    A(S, cx, 166, cx, 60, c='#c1121f', w=5, step=1); S.sy(cx + 12, 66, parts('F_{هەوا}'), z=40, al='l', c=NV, step=1)
    A(S, cx, 234, cx, 340, c='#111827', w=5, step=1); S.sy(cx + 14, 372, parts('F_g'), z=40, al='l', c=NV, step=1)
    S.tx(590, 210, '(أ)', z=34)
    bx = 150
    S.pl([(bx - 50, 170), (bx + 50, 170), (bx + 50, 230), (bx - 50, 230)], f='#111827', c='#111827', w=2, z=True)
    A(S, bx, 200, bx, 66, c='#4a7fc8', w=5, step=2); S.sy(bx + 12, 66, parts('F_{هەوا}'), z=40, al='l', c=NV, step=2)
    A(S, bx, 200, bx, 340, c='#111827', w=5, step=2); S.sy(bx + 14, 372, parts('F_g'), z=40, al='l', c=NV, step=2)
    A(S, bx, 200, 24, 200, c='#6aa84f', w=5, step=2); S.sy(24, 250, parts('F_k'), z=40, al='l', c=NV, step=2)
    A(S, bx, 200, 290, 200, c='#7c3aed', w=5, step=2); S.sy(250, 250, parts('F_a'), z=40, al='l', c=NV, step=2)
    S.tx(340, 210, '(ب)', z=34)
    return S


FIGS = {n[2:].replace('_', '-'): f for n, f in list(globals().items()) if n.startswith('f_k') and callable(f)}
