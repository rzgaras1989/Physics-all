"""grade 11, section 4: waves and sound"""
import math
from scene_lib import Sc
from fig11lib import parts

BL = '#12507d'
RD = '#d11524'


def _ring(S, cx, cy, r, step=0, c=BL, w=2.6): return S.ci(cx, cy, r, f=None, c=c, w=w, step=step)


def _src(S, x, y, r=13, step=0):
    S.ci(x, y, r, f='#5bbcf0', c='#1b6aa0', w=2.4, step=step); S.ci(x - r * .3, y - r * .3, r * .35, f='rgba(255,255,255,.7)', c=0, step=step)


def f_k4_01():          # numbered parts of a circular wave
    S = Sc(640, 450, 1.8)
    cx, cy = 205, 195
    for i, r in enumerate((58, 106, 154)): _ring(S, cx, cy, r, step=1 + i)
    for a in (140, 220):
        S.ar(cx, cy, cx + 190 * math.cos(math.radians(a)), cy - 190 * math.sin(math.radians(a)), c=RD, w=4, h=18, step=4)
    S.ar(cx, cy, cx + 250, cy, c=RD, w=4.5, h=18, step=4)
    _src(S, cx, cy)
    S.tx(cx + 290, cy - 8, 'تیشک', z=24, al='l', step=4)
    # the wave under the picture : crests where the rings cross the ray
    y0, A, lam = 395, 30, 48
    for k, x in enumerate((cx + 58, cx + 106, cx + 154)):
        S.ln(x, cy, x, y0 - A, c='ink', w=2, d=[7, 6], step=4)
    pts = [(cx + 58 - 24 + t, y0 - A * math.cos(2 * math.pi * (t - 24) / lam)) for t in range(0, 170, 2)]
    S.pl(pts, c=RD, w=4.5, step=4); S.ln(cx + 30, y0, cx + 250, y0, c='ink', w=2, step=4)
    # numbers
    S.tx(cx - 84, cy + 8, '1', z=26, al='r', step=1); S.ln(cx - 58, cy, cx - 12, cy, c='ink', w=2, step=1)
    S.tx(cx - 118, cy - 150, '2', z=26, step=3); S.ln(cx - 104, cy - 142, cx - 112, cy - 112, c='ink', w=2, step=3)
    S.tx(cx + 10, cy - 28, '3', z=26, step=1)
    S.tx(cx - 26, y0 + 4, '4', z=26, al='r', step=4); S.ln(cx - 18, y0, cx + 30, y0, c='ink', w=2, step=4)
    return S


def f_k4_02():
    S = Sc(440, 440, 2.0)
    S.per = True
    S.add('rw', 0, x=220, y=220, Lam=48, V=60, R=205, c=BL, w=2.6)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        S.ar(220, 220, 220 + 200 * math.cos(a), 220 - 200 * math.sin(a), c=RD, w=3.6, h=16)
    _src(S, 220, 220, 11)
    return S


def f_k4_03():          # a moving source: the fronts crowd up in front of it
    S = Sc(500, 420, 2.0)
    S.per = True
    S.add('rw', 0, x=275, y=210, Lam=40, V=70, vs=34, R=185, c=BL, w=2.4)
    _src(S, 275, 210, 11)
    S.ar(287, 210, 360, 210, c=RD, w=4, h=16)
    return S


def f_k4_04():          # a source moving faster and faster: (1) slower than the wave, (2) as fast as the wave, (3) faster -> the shock wave
    S = Sc(690, 330, 1.8)
    unit = 20
    for sx, v, no in ((520, .55, '1'), (290, 1.0, '2'), (30, 2.0, '3')):       # right to left like the book
        sy_ = 140
        for i in range(1, 5):
            r = i * unit; cx = sx + v * i * unit
            S.ci(cx, sy_, r, f='rgba(210,80,80,.10)' if v <= 1 else None, c='#a13a3a', w=2.2, step=i)
        S.pl([(sx - 2, sy_ - 6), (sx + 16, sy_), (sx - 2, sy_ + 6)], f='#111', c='#111', w=1, z=True)
        S.pl([(sx + 30, 262), (sx + 80, 262), (sx + 80, 304), (sx + 30, 304)], f='#111', c='#111', w=1, z=True)
        S.tx(sx + 55, 295, no, z=30, c='#ffffff', f='e')
    S.ln(30, 140, 30 + 250 * math.cos(math.radians(30)), 140 - 250 * math.sin(math.radians(30)), c='ink', w=2.4, step=5)
    S.ln(30, 140, 30 + 250 * math.cos(math.radians(30)), 140 + 250 * math.sin(math.radians(30)), c='ink', w=2.4, step=5)
    S.tx(310, 24, 'بەرە شەپۆلی ڕاتەکاندن', z=22, step=5); S.ln(270, 36, 150, 74, c='ink', w=1.8, step=5)
    return S


def f_k4_05():          # a sound wave: compressions and rarefactions and the graph of the pressure
    S = Sc(620, 300, 2.0)
    x0, lam, n = 30, 140, 4
    for k in range(0, 112):
        x = x0 + k * 5
        v = .5 + .5 * math.cos(2 * math.pi * (x - x0 - lam * .25) / lam)
        g = int(40 + 205 * v)
        S.pl([(x, 30), (x + 5.2, 30), (x + 5.2, 110), (x, 110)], f=f'rgb({g},{g},{g})', c=0, z=True)
    S.pl([(x0, 30), (x0 + 560, 30), (x0 + 560, 110), (x0, 110)], c='ink', w=2, z=True)
    ox, y0, A = x0, 190, 30
    pts = [(ox + t, y0 - A * math.cos(2 * math.pi * (t - lam * .25) / lam)) for t in range(0, 561, 3)]
    S.pl(pts, c=RD, w=4.6, step=1); S.ln(ox, y0, ox + 560, y0, c='ink', w=2.6)
    for k in range(5):
        x = ox + lam * (k + .75) - lam
        if ox <= x <= ox + 561: S.ln(x, 118, x, 232, c='ink', w=3, d=[9, 7], step=2)
    xa, xb = ox + lam * .75, ox + lam * 1.75
    S.ar(xa + 8, 250, xa + 70, 250, c=BL, w=4, h=15, step=2) if False else None
    S.dm(xa, 250, xb, 250, c=BL, w=4, h=15, step=2); S.sy((xa + xb) / 2, 286, parts('1 {m}'), z=30, step=2)
    return S


def _pendulums(numbers):
    S = Sc(520, 470, 2.0)
    S.per = True
    S.pl([(30, 36), (490, 36), (490, 50), (30, 50)], f='#c9ced6', c='#8a93a1', w=2, z=True)
    spec = [(430, 150, '#d11524', 1.55, '1'), (310, 250, '#5b3fbf', 2.02, '2'), (190, 290, '#1f7a4a', 2.18, '3'), (70, 250, '#5b3fbf', 2.02, '4')]
    for x, L, c, T, no in spec:
        S.add('pnd', 0, x=x, y=48, L=L, r=24, c=c, a=13, T=T)
    S.ln(40, 100, 470, 100, c='#e35d6a', w=5)
    if numbers:
        for x, L, c, T, no in spec: S.tx(x, 26, no, z=32, f='e')
    return S


def f_k4_06(): return _pendulums(False)
def f_k4_07(): return _pendulums(True)


def _string(n, W=600, H=190):
    S = Sc(W, H, 1.8)
    S.per = True
    x0, x1, y = 50, 550, H / 2
    S.add('sw', 0, x0=x0, x1=x1, y=y, n=n, A=62, T=3, c='#7a2a64', w=4.2, sn=7, ev=True)
    for x in (x0, x1): S.ln(x, y - 28, x, y + 28, c='#9a9a60', w=6); S.dot(x, y, c='ink', r=6)
    return S


def f_k4_08(): return _string(3)
def f_k4_09(): return _string(2)


def _pipe(n, cl=None, H=210, W=620, L=None, labels=False):
    S = Sc(W, H, 1.8)
    S.per = True
    x0, x1, y = 50, 570, H / 2 - (10 if L else 0)
    top, bot = y - 62, y + 62
    S.ln(x0, top, x1, top, c='ink', w=4); S.ln(x0, bot, x1, bot, c='ink', w=4)
    if cl:                                   # a closed pipe : the left end is shut
        S.ln(x0, top, x0, bot, c=RD, w=6)
    S.add('sw', 0, x0=x0, x1=x1, y=y, n=n, A=56, T=3, c=RD, w=4.2, ev=True, cl=('f' if cl else 'o'))
    # the nodes
    nodes = []
    for k in range(0, n + 1):
        s = ((k + .5) / (n - .5) / 1) if cl else ((k + .5) / n)
        if cl: s = k / (n - .5)
        if 0 <= s <= 1.0001: nodes.append(s)
    if cl: nodes = [k / (n - .5) / 1 for k in range(0, n)]
    else: nodes = [(k + .5) / n for k in range(n)]
    for s in nodes: S.dot(x0 + (x1 - x0) * s, y, c=RD, r=6.5)
    if L:
        S.dm(x0, H - 18, x1, H - 18, c=BL, w=4, h=15); S.tx((x0 + x1) / 2, H - 32, 'L', z=28, f='e', c=BL)
    return S


def f_k4_10():
    S = _pipe(1)
    S.tx(310, 192, 'node', z=22, f='e', c='#7a1f8e'); S.tx(52, 192, 'antinode', z=22, f='e', c='#7a1f8e', al='l')
    return S
def f_k4_11(): return _pipe(2)
def f_k4_12(): return _pipe(3)
def f_k4_13(): return _pipe(1, cl=True, H=250, L=True)
def f_k4_14(): return _pipe(2, cl=True, H=250, L=True)


FIGS = {n[2:].replace('_', '-'): f for n, f in list(globals().items()) if n.startswith('f_k') and callable(f)}
