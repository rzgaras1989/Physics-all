"""figures of section 7: mixing of coloured lights and pigments, polarisation"""
import math
from scene_lib import Sc, norm, sub, add, mul
from sc_more import wrap_ls, _capH
from sc_more2 import _lbl

RED = '#d11524'


def dbl(S, x, y, ang, L=17, c=RED, w=2.8, step=0, **kw):
    """a double headed arrow (the direction in which the electric field oscillates) centred on (x, y)"""
    a = math.radians(ang)
    dx, dy = math.cos(a) * L, math.sin(a) * L
    S.ar(x, y, x + dx, y + dy, c, w, h=9, step=step, **kw)
    S.ar(x, y, x - dx, y - dy, c, w, h=9, step=step, **kw)


def star(S, x, y, r=34, n=12, c=RED, step=0):
    for k in range(n):
        a = 2 * math.pi * k / n
        S.ar(x + math.cos(a) * 7, y + math.sin(a) * 7, x + math.cos(a) * r, y + math.sin(a) * r, c, 2.6, h=8, step=step)
    S.dot(x, y, c, 6, step=step)


def ell(cx, cy, rx, ry, rot, n=40):
    r = math.radians(rot)
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        px, py = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + px * math.cos(r) - py * math.sin(r), cy + px * math.sin(r) + py * math.cos(r)))
    return pts


def rgb_fig(W=420, H=360):
    S = Sc(W, H)
    S.bg = '#000000'
    r = 96
    for st, (x, y, c) in enumerate([(210, 130, '#f01818'), (275, 238, '#12d64a'), (145, 238, '#2250ff')], 1):
        S.ci(x, y, r, f=c, c=0, cm='lighter', step=st, a=.02, b=.4)
    S.tx(210, 30, 'سور', 26, c='#ffffff', step=1, a=.1, b=.45)
    S.tx(375, 330, 'سەوز', 26, c='#ffffff', step=2, a=.1, b=.45)
    S.tx(45, 330, 'شین', 26, c='#ffffff', step=3, a=.1, b=.45)
    return S.to_dict()


def cmy_fig(W=420, H=372):
    S = Sc(W, H)
    S.bg = '#ffffff'
    r = 96
    for st, (x, y, c) in enumerate([(210, 130, '#ffe800'), (145, 238, '#00b4f0'), (275, 238, '#ee1a8c')], 1):
        S.ci(x, y, r, f=c, c=0, cm='multiply', step=st, a=.02, b=.4)
    S.tx(210, 30, 'زەرد', 26, c='#222222', step=1, a=.1, b=.45)
    S.tx(112, 358, 'شینی ئاسمانی', 25, c='#222222', step=2, a=.1, b=.45)
    S.tx(308, 358, 'ئەرخەوانی', 25, c='#222222', step=3, a=.1, b=.45)
    return S.to_dict()


def reflect_pol_fig(W=620, H=470):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    O = (290, 330)
    S.pl([(14, O[1]), (W - 14, O[1]), (W - 14, O[1] + 34), (14, O[1] + 34)], f='#d9ebf9', c=None, z=True)
    S.ln(14, O[1], W - 14, O[1], '#7aaad6', 3)
    S.tx(24, O[1] + 26, 'ڕووی دانەوە', 26, al='l')
    th = math.radians(53)
    s, c = math.sin(th), math.cos(th)
    A = (O[0] - s * 280, O[1] - c * 280)
    B = (O[0] + s * 280, O[1] - c * 280)
    S.ray([A, O], 1, RED, 3.8, b=.9)
    S.ray([O, B], 2, RED, 3.8, b=.9)
    pa = math.degrees(math.atan2(-s, c))
    for k in range(1, 6):
        t = k / 6.0
        x, y = A[0] + (O[0] - A[0]) * t, A[1] + (O[1] - A[1]) * t
        S.dot(x, y, RED, 6, step=1, a=.3 + t * .5, b=.9)
        dbl(S, x, y, pa, 27, step=1, a=.3 + t * .5, b=.95)
    for k in range(1, 7):
        t = k / 7.0
        x, y = O[0] + (B[0] - O[0]) * t, O[1] + (B[1] - O[1]) * t
        S.dot(x, y, RED, 7, step=2, a=.3 + t * .5, b=.95)
    S.pl(ell(B[0] + 8, B[1] - 6, 20, 56, 38), f='rgba(170,205,235,.8)', c='#6d97c2', w=2.4, z=True, step=2, a=.7, b=1)
    S.tx(470, 34, 'لەوحی جەمسەرگەر ئاستی', 24, al='r')
    S.tx(470, 64, 'جەمسەرگەریەکەی ستوونە بۆ', 24, al='r')
    S.tx(470, 94, 'جەمسەرگەری ڕووناکی دراوەکە', 24, al='r')
    S.tx(24, 142, 'ڕووناکی جەمسەر نەگیراو', 25, al='l')
    S.tx(W - 14, 420, 'ڕووناکی دراوە (جەمسەرگیراوە و ستوونە لەسەر پەڕەکە)', 24, al='r', step=2)
    return S.to_dict()


def scatter_fig(W=520, H=530):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    Sx, Sy = 130, 130
    M = (330, 230)
    star(S, Sx, Sy, 38)
    S.ray([(Sx + 40, Sy + 4), M], 1, RED, 3.4, b=.9)
    S.dot(M[0], M[1], '#1d8fd8', 9)
    S.tx(W - 14, M[1] - 56, 'گەردە گازییەکانی هەوا', 25, al='r')
    S.tx(W - 14, 46, 'ڕووناکی خۆری جەمسەر نەگیراو', 25, al='r')
    S.ray([M, (M[0], 440)], 2, RED, 3.4, b=.95)
    for k in range(0, 6):
        y = 262 + k * 32
        dbl(S, M[0], y, -35, 30, step=2, a=.1 + k * .1, b=.95)
    S.tx(M[0] - 40, 330, 'تیشکی پەرشبووەی', 25, al='r', step=2)
    S.tx(M[0] - 40, 364, 'جەمسەرگیراو', 25, al='r', step=2)
    S.pl([(M[0] - 14, 446), (M[0] + 14, 446), (M[0], 470)], f='#ffffff', c='ink', w=3, z=True, step=2)
    S.tx(M[0], 506, 'چاودێرێك', 25, step=2)
    return S.to_dict()


def two_polaroids_fig(W=640, H=330):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    Ay = 150
    star(S, 56, 78, 34)
    S.tx(W - 14, 30, 'تیشکی ڕووناکی جەمسەر نەگیراو', 24, al='r')
    p1 = (210, Ay - 6)
    ang2 = 28
    p2 = (470, Ay + 40)
    S.ar(100, 84, 150, 106, RED, 3, h=12)
    S.ray([(150, 105), (630, 232)], 1, RED, 3.6, b=.9)
    S.pl(ell(p1[0], p1[1], 22, 66, 8), f='rgba(170,205,235,.7)', c='#6d97c2', w=2.6, z=True)
    S.pl(ell(p2[0], p2[1], 22, 66, 8 - ang2 + 0), f='rgba(170,205,235,.7)', c='#6d97c2', w=2.6, z=True)
    S.ln(p1[0] + 18, p1[1] - 62, p1[0] - 4, p1[1] + 64, '#1a5f7a', 2.4)
    S.ln(p2[0] + 40, p2[1] - 58, p2[0] - 6, p2[1] + 62, '#1a5f7a', 2.4)
    S.tx(262, 74, 'لەوحی جەمسەرگەری', 24, al='l')
    S.ln(268, 82, p1[0] + 10, p1[1] - 52, '#1a5f7a', 1.8)
    S.tx(340, 214, 'ڕووناکی', 23)
    S.tx(340, 242, 'جەمسەرگیراو', 23)
    S.tx(120, 302, 'ئاستی جەمسەرگەری', 24)
    S.ln(150, 286, p1[0] - 4, p1[1] + 62, '#1a5f7a', 1.8)
    dbl(S, 252, 130, -75, 22, step=1, a=.1, b=.9)
    dbl(S, 380, 150, -75, 22, step=1, a=.4, b=.95)
    dbl(S, 540, 204, -45, 17, step=1, a=.5, b=1)
    S.tx(W - 14, 280, 'ڕووناکی تێپەڕبوو جەمسەرگیراوە', 22, al='r')
    S.tx(W - 14, 306, 'لە لەوحی جەمسەرگەری دووەم', 22, al='r')
    S.sy(p2[0] + 52, p2[1] - 8, [('θ',)], 28)
    return S.to_dict()


def calcite_fig(W=640, H=372):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    x0, y0 = 90, 70
    # a crystal drawn as a parallelogram
    S.pl([(x0 + 30, y0), (W - 90, y0), (W - 90 - 30, y0 + 190), (x0, y0 + 190)], f='rgba(200,205,235,.6)', c='#8a93b8', w=2.4, z=True)
    S.pl([(x0 + 70, y0 + 190), (x0 + 275, y0 + 12), (x0 + 296, y0 + 12), (x0 + 96, y0 + 190)], f='rgba(120,130,190,.35)', c=None, z=True)
    S.tx(x0 + 52, y0 + 38, '68°', 26, f='n', c='#8a93b8')
    Ay = 134
    S.ray([(14, Ay), (x0 + 6, Ay), (W - 70, Ay - 14)], 1, RED, 3.8, b=.9)
    S.ray([(x0 + 6, Ay), (x0 + 250, Ay - 20), (x0 + 330, y0 - 18)], 2, RED, 3.8, a=0, b=.95)
    for k in range(1, 7):
        x = x0 + 40 + k * 66
        dbl(S, x, Ay - 14 + k * .6, 90, 19, c='ink', w=2.4, step=1, a=.1 + .1 * k, b=.95)
    for k in range(2):
        dbl(S, 44 + k * 44, Ay, 90, 19, c='ink', w=2.4)
    for k in range(1, 5):
        S.dot(x0 + 50 + k * 56, Ay - 3 - k * 3, 'ink', 5, step=2, a=.2 + .1 * k, b=.95)
    S.tx(W / 2, H - 16, 'بەللورەی (کریستالی) کالسایت', 27)
    S.tx(70, 40, 'ڕووناکی جەمسەرنەگیراو (ئاسایی)', 22, al='l') if False else None
    S.tx(14, 44, 'ڕووناکی جەمسەر نەگیراو', 22, al='l')
    S.tx(14, 70, '(ئاسایی)', 22, al='l')
    S.tx(W - 14, 36, 'تیشکی جەمسەرگیراوی دراوە', 22, al='r', step=2)
    S.tx(W - 14, 300, 'تیشکی جەمسەرگیراوی تێپەڕبوو', 23, al='r', step=1)
    S.ln(W - 60, 270, W - 78, Ay - 8, '#555555', 1.8, step=1)
    return S.to_dict()
