"""grade 11, section 1: motion graphs and diagrams"""
import math
from scene_lib import Sc
from fig11lib import parts

RD = '#c1121f'
BL = '#2457d6'


def _num(t):
    return '\u200e' + t.replace('-', '−')


class Plot:
    """axes in data units inside a scene: x right, y up"""
    def __init__(self, S, ox, oy, w, h, x0, x1, y0, y1, xt=None, yt=None, fmt=None, grid=False, step=0, tz=20, above=False, xfmt=None, yfmt=None, xlab=None, dyl=None):
        self.S, self.ox, self.oy, self.w, self.h = S, ox, oy, w, h
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.sx = w / (x1 - x0); self.sy = h / (y1 - y0)
        yz = oy - (0 - y0) * self.sy if y0 < 0 else oy                   # the x axis sits on y = 0 when the y range holds it
        self.ax = yz
        xa = ox + (0 - x0) * self.sx if x0 < 0 else ox
        self.ay = xa
        S.ar(self.ay, oy, self.ay, oy - h - 6, c='ink', w=3, h=15, step=step)
        S.ar(ox - 4 if x0 >= 0 else ox, yz, ox + w + 8, yz, c='ink', w=3, h=15, step=step)
        for v in (xt or []):
            x = self.X(v)
            S.ln(x, yz, x, yz + 7, c='ink', w=2.2, step=step)
            ly = xlab if xlab is not None else (yz - (dyl or 12) if above else yz + 28)
            S.tx(x, ly, _num((xfmt or fmt or '{:g}').format(v)), z=tz, step=step)
        for v in (yt or []):
            y = self.Y(v)
            S.ln(self.ay - 7, y, self.ay, y, c='ink', w=2.2, step=step)
            S.tx(self.ay - 12, y + 6, _num((yfmt or fmt or '{:g}').format(v)), z=tz, al='r', step=step)

    def X(self, x): return self.ox + (x - self.x0) * self.sx
    def Y(self, y): return self.oy - (y - self.y0) * self.sy
    def curve(self, pts, c=RD, w=4.2, step=0, **kw): return self.S.pl([(self.X(x), self.Y(y)) for x, y in pts], c=c, w=w, step=step, **kw)
    def dots(self, pts, c=RD, r=5.5, step=0):
        for x, y in pts: self.S.dot(self.X(x), self.Y(y), c=c, r=r, step=step)
    def xl(self, s, dx=0, dy=60, al=None, step=0): return self.S.tx(self.ox + self.w / 2 + dx, self.oy + dy, s, z=26, al=al, step=step)


def smooth(pts, n=10):
    """Catmull-Rom through the points"""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def f_k1_04():
    S = Sc(620, 200, 1.6)
    S.tx(40, 82, 'h', z=44, f='e'); S.tx(310, 82, 'min', z=44, f='e'); S.tx(580, 82, 's', z=44, f='e')
    S.ar(78, 66, 250, 66, c='green', w=5, h=20, step=1); S.tx(165, 44, '× 60', z=30, f='e', step=1)
    S.ar(368, 66, 540, 66, c='green', w=5, h=20, step=2); S.tx(455, 44, '× 60', z=30, f='e', step=2)
    S.ar(55, 128, 565, 128, c='red', w=5, h=20, step=3); S.tx(310, 172, '× 3600', z=30, f='e', step=3)
    return S


def f_k1_05():
    S = Sc(620, 200, 1.6)
    S.sy(60, 78, parts('{km}'), z=44); S.ln(24, 98, 96, 98, c='ink', w=3); S.sy(60, 146, parts('{h}'), z=44)
    S.sy(560, 78, parts('{m}'), z=44); S.ln(524, 98, 596, 98, c='ink', w=3); S.sy(560, 146, parts('{s}'), z=44)
    S.ar(130, 100, 490, 100, c='green', w=5, h=20, step=1)
    S.tx(190, 100, '×', z=40, f='e', step=1); S.tx(310, 64, '1000', z=36, f='e', step=1); S.ln(250, 84, 370, 84, c='ink', w=3, step=1); S.tx(310, 136, '3600', z=36, f='e', step=1)
    return S


def f_k1_06():
    S = Sc(560, 460, 1.7)
    P = Plot(S, 80, 380, 420, 300, 0, 8.4, 0, 16, xt=[0, 2, 4, 6, 8], yt=[0, 4, 8, 12, 16], fmt='{:.1f}', tz=22)
    P.curve([(0, 0), (8, 8)], step=1); P.dots([(4, 4), (8, 8)], step=1)
    S.tx(290, 438, 'کات', z=26); S.sy(335, 438, parts('({s})'), z=26, al='l') if False else None
    S.sy(360, 438, parts('({s})'), z=26, al='l'); S.tx(18, 215, 'لادان', z=26, al='l') if False else None
    S.tx(32, 40, 'لادان', z=26, al='l'); S.sy(120, 40, parts('({m})'), z=26, al='l')
    return S


def f_k1_07():
    S = Sc(560, 460, 1.7)
    ox, oy = 80, 400
    S.ar(ox, oy, ox, 40, c='ink', w=3, h=15); S.ar(ox, oy, ox + 440, oy, c='ink', w=3, h=15)
    S.tx(300, 442, 'کات', z=26); S.tx(40, 60, 'لادان', z=26, al='l')
    S.ln(175, 224, 432, 40, c='ink', w=3.2, step=1); S.tx(372, 50, 'تەنی 1', z=24, step=1)
    S.ln(195, 249, 495, 249, c='ink', w=3.2, step=2); S.tx(395, 230, 'تەنی 2', z=24, step=2)
    S.ln(201, 275, 492, 367, c='ink', w=3.2, step=3); S.tx(440, 312, 'تەنی 3', z=24, step=3)
    return S


def f_k1_13():
    S = Sc(520, 360, 1.7)
    P = Plot(S, 60, 300, 400, 250, 0, 1.05, 0, 1.0)
    pts = [(0, 0), (.03, .35), (.08, .65), (.13, .8), (.2, .9), (.28, .93), (.45, .93), (.5, .86), (.6, .72), (.65, .6), (.72, .5), (.82, .38), (.9, .2), (1, 0)]
    P.curve(smooth(pts), step=1)
    for (x, y), nm in (((.08, .65), 'A'), ((.37, .93), 'B'), ((.7, .52), 'C')):
        S.dot(P.X(x), P.Y(y), c='ink', r=6.5, step=1); S.tx(P.X(x) - 4, P.Y(y) - 20, nm, z=26, f='e', step=1)
    S.tx(260, 342, 'کات', z=26); S.tx(70, 24, 'خێرایی', z=26, al='l')
    return [(S, '10-1', 'لە خاڵی {A} دا خێرایی زیاد دەکات و پۆزەتیڤە، تاودانیش پۆزەتیڤ دەبێت. لە خاڵی {B} دا خێرایی نەگۆڕ دەبێت و تاودانیش سفرە. لە خاڵی {C} دا خێرایی ڕوو لە کەم بوونە و پۆزەتیڤە، بەڵام تاودان نێگەتیڤ دەبێت.')]


def f_k1_18():
    S = Sc(560, 470, 1.7)
    P = Plot(S, 90, 390, 420, 320, 0, 600, -8, 8, xt=[100, 200, 300, 400, 500, 600], yt=[-8, -6, -4, -2, 2, 4, 6, 8], xfmt='{:g}', yfmt='{:.1f}', tz=17, xlab=414)
    P.S.tx(P.X(0) - 6, P.Y(0) + 6, '0', z=17, al='r')
    pts = [(0, 0), (30, 0), (45, 1.2), (60, 2.9), (70, 3.05), (125, 3.05), (140, 2.7), (215, 0), (270, 0), (285, -.9), (300, -1.5), (500, -5.0), (580, -4.1)]
    P.curve(smooth(pts, 6), step=1)
    S.tx(300, 448, 'کات', z=26); S.sy(345, 448, parts('({s})'), z=26, al='l'); S.tx(34, 36, 'خێرایی', z=26, al='l'); S.sy(120, 36, parts('({m}/{s})'), z=26, al='l')
    return S


def f_k1_22():
    S = Sc(560, 470, 1.7)
    P = Plot(S, 90, 390, 420, 320, 0, 2.5, -12, 12, xt=[.5, 1.0, 1.5, 2.0, 2.5], yt=[-12, -10, -8, -6, -4, -2, 2, 4, 6, 8, 10, 12], fmt='{:g}', tz=16, xlab=412)
    P.curve([(0, 10.2), (2.2, 10.2 - 9.8 * 2.2)], step=1)
    S.tx(300, 448, 'کات', z=26); S.sy(345, 448, parts('({s})'), z=26, al='l'); S.tx(34, 36, 'خێرایی', z=26, al='l'); S.sy(120, 36, parts('({m}/{s})'), z=26, al='l')
    return S


def f_k1_24():
    S = Sc(560, 450, 1.7)
    P = Plot(S, 100, 410, 420, 330, 0, 1.5, -5.5, .8, xt=[.2, .4, .6, .8, 1.0, 1.2, 1.4], yt=[-5, -4.5, -4, -3.5, -3, -2.5, -2, -1.5, -1, -.5, .5], fmt='{:g}', tz=15, above=True, dyl=36)
    P.curve([(t / 100, 2.8 * t / 100 - 4.9 * (t / 100) ** 2) for t in range(0, 143, 3)], step=1)
    S.sy(500, 40, parts('({s})'), z=26, al='r'); S.tx(456, 40, 'کات', z=26, al='r'); S.tx(34, 40, 'لادان', z=26, al='l'); S.sy(120, 40, parts('({m})'), z=26, al='l')
    return S


def f_k1_09():          # two graphs : the position of a runner every 5 minutes
    S = Sc(540, 840, 1.7)
    dA = [(0, 0), (5, 200), (10, 520), (15, 800), (20, 880), (25, 1200), (30, 1600), (35, 1900), (40, 2080), (45, 1800), (50, 1380), (55, 1480), (60, 1600)]
    dB = [(0, 50), (5, 150), (10, 180), (15, 620), (20, 920), (25, 960), (30, 1150), (35, 1380), (40, 1730), (45, 1870), (50, 2230), (55, 2520), (60, 2680)]
    for k, (d, nm) in enumerate(((dA, 'ناسک (أ)'), (dB, 'ناسک (ب)'))):
        y0 = 6 + k * 420; ox = 100; st = k + 1
        S.pl([(8, y0), (532, y0), (532, y0 + 408), (8, y0 + 408)], f='#efe3c8', c='#cdb98e', w=1.5, z=True, step=st)
        P = Plot(S, ox, y0 + 330, 400, 230, 0, 62, 0, 3000, xt=[0, 10, 20, 30, 40, 50, 60], yt=[0, 500, 1000, 1500, 2000, 2500, 3000], fmt='{:g}', tz=17, step=st)
        P.curve(smooth(d, 6), w=3.8, step=st); P.dots(d, r=5, step=st)
        S.tx(ox + 205, y0 + 388, 'کات', z=22, step=st); S.sy(ox + 250, y0 + 388, parts('({min})'), z=22, al='l', step=st)
        S.tx(500, y0 + 34, nm, z=26, al='r', step=st); S.tx(30, y0 + 76, 'لادان', z=22, al='l', step=st); S.sy(98, y0 + 76, parts('({m})'), z=22, al='l', step=st)
    return S


def f_k1_08():          # position-time curve x = 2 t^2 with the secant AB and the tangent (v = 12 m/s at t = 3 s)
    S = Sc(600, 440, 1.8)
    P = Plot(S, 80, 360, 440, 320, 0, 4.9, 0, 34, xt=[1, 2, 3, 4], yt=[10, 20, 30], fmt='{:.1f}', tz=17)
    cv = lambda t: 2 * t * t
    P.curve([(t / 20, cv(t / 20)) for t in range(0, 85)], step=1)
    ta, tb = 2.48, 3.67
    A, B = (ta, cv(ta)), (tb, cv(tb))
    S.ln(P.X(ta), P.Y(A[1]), P.X(tb), P.Y(B[1]), c='ink', w=3.2, step=2)
    S.ln(P.X(2.2), P.Y(12 * (2.2 - 3) + 18), P.X(3.9), P.Y(12 * (3.9 - 3) + 18), c='ink', w=2.4, d=[9, 6], step=3)
    for t, nm in ((ta, 'A'), (tb, 'B')):
        S.ln(P.X(t), P.Y(cv(t)), P.X(t), 360, c='ink', w=2, d=[7, 6], step=2)
    S.tx(P.X(ta) - 30, P.Y(A[1]) - 40, 'A', z=24, f='e', step=2); S.tx(P.X(tb) - 20, P.Y(B[1]) - 36, 'B', z=24, f='e', step=2)
    S.sy(P.X(ta), 392, parts('t_i'), z=22, step=2); S.sy(P.X(tb), 392, parts('t_f'), z=22, step=2)
    S.dot(P.X(3), P.Y(18), c=RD, r=6, step=3); S.sy(P.X(3) + 30, P.Y(18) + 50, parts('v = 12 {m/s}'), z=24, al='l', step=3)
    S.tx(300, 425, 'کات', z=26); S.sy(345, 425, parts('({s})'), z=26, al='l'); S.tx(24, 34, 'لادان', z=26, al='l'); S.sy(100, 34, parts('({m})'), z=26, al='l')
    return S


def _ruler(S, ox, oy, w, lo, hi, lab, step=0, z=10):
    S.pl([(ox, oy), (ox + w, oy), (ox + w, oy + 34), (ox, oy + 34)], f='#e3b46a', c='#8a5a1e', w=1.6, z=True, step=step)
    n = hi - lo
    unit = 1 if n <= 40 else 2
    for k in range(0, n + 1, unit):
        v = lo + k
        big = v % lab == 0
        x = ox + k * w / n
        S.ln(x, oy, x, oy + (13 if big else 7), c='#5c3208', w=1.4, step=step)
        if big and 0 < k < n: S.tx(x, oy + 29, _num('%d' % v), z=z, c='#5c3208', step=step)


def f_k1_03():          # table 1-1 : displacement is positive (to the right) or negative (to the left)
    S = Sc(600, 1360, 1.7)
    S.pl([(0, 0), (600, 0), (600, 1360), (0, 1360)], f='#d6ecf8', c='#d6ecf8', w=1, z=True)
    S.tx(300, 44, 'خشتەی 1-1   لادانە پۆزەتیڤ و نێگەتیڤەکان', z=27)
    ex = [((0, 100, 10), (80, 10), '80 {cm} − 10 {cm} = +70 {cm}'),
          ((0, 20, 2), (12, 3), '12 {cm} − 3 {cm} = +9 {cm}'),
          ((-25, 25, 5), (6, -10), '6 {cm} − (−10 {cm}) = +16 {cm}'),
          ((0, 100, 10), (20, 80), '20 {cm} − 80 {cm} = −60 {cm}'),
          ((0, 20, 2), (0, 15), '0 {cm} − 15 {cm} = −15 {cm}'),
          ((-25, 25, 5), (-20, -10), '−20 {cm} − (−10 {cm}) = −10 {cm}')]
    y = 70
    for g, (nm, col) in enumerate((('پۆزەتیڤ', '#2e8b3a'), ('نێگەتیڤ', '#c0392b'))):
        S.pl([(30, y), (570, y), (570, y + 40), (30, y + 40)], f=col, c=col, w=1, z=True, step=g * 3 + 1)
        S.tx(300, y + 30, nm, z=25, c='#ffffff', step=g * 3 + 1)
        y += 58
        for r in range(3):
            lo, hi, lab = ex[g * 3 + r][0]; (xf, xi) = ex[g * 3 + r][1]; text = ex[g * 3 + r][2]
            ox, w = 30, 540; st = g * 3 + r + 1
            pos = lambda v: ox + 14 + (v - lo) / (hi - lo) * (w - 28)
            S.ar(pos(xi), y + 12, pos(xf), y + 12, c='ink', w=3.6, h=15, step=st)
            S.ln(pos(xi), y + 50, pos(xf), y + 50, c='#f2a29b', w=17, step=st)
            S.ci(pos(xf), y + 50, 12, f='#e0403a', c='#8a1a14', w=1.6, step=st)
            _ruler(S, ox + 14, y + 68, w - 28, lo, hi, lab, step=st)
            S.ln(pos(xi), y + 102, pos(xi), y + 122, c='ink', w=2, step=st); S.ln(pos(xf), y + 102, pos(xf), y + 122, c='ink', w=2, step=st)
            S.sy(pos(xi), y + 146, parts('x_i'), z=22, step=st); S.sy(pos(xf), y + 146, parts('x_f'), z=22, step=st)
            S.sy(300, y + 188, parts('Δx = x_f − x_i = ' + text), z=19, step=st)
            y += 212 if r < 2 else 218
    return S


def f_k1_21():          # a ball thrown up from the edge of a cliff : position and velocity every second
    S = Sc(640, 610, 1.7)
    y0 = 410; X = 90; K = 7
    S.pl([(20, y0 + 12), (X + 268, y0 + 12), (X + 262, 480), (X + 240, 540), (X + 246, 596), (20, 596)], f='#e6c79a', c='#8a6a3a', w=2, z=True)
    S.pl([(20, y0 + 2), (X + 270, y0 + 2), (X + 268, y0 + 22), (X + 200, y0 + 28), (20, y0 + 22)], f='#4aa83a', c='#2c6e22', w=2, z=True)
    for x in range(30, X + 262, 11): S.ln(x, y0 + 4, x - 3, y0 - 6, c='#2c6e22', w=2)
    for xx, yy in ((120, 440), (200, 500), (70, 540), (270, 450)): S.ln(xx, yy, xx + 18, yy + 40, c='#8a6a3a', w=2)
    S.ci(106, y0 - 52, 10, f='#f1c9a0', c='#7a4a20', w=2)
    S.ln(106, y0 - 42, 108, y0 - 14, c='#2457d6', w=9)
    S.ln(108, y0 - 14, 94, y0 - 2, c='#1a3f9e', w=7); S.ln(108, y0 - 14, 122, y0 - 2, c='#1a3f9e', w=7)
    S.ln(107, y0 - 36, 142, y0 - 62, c='#2457d6', w=7)
    h = lambda t: 30 * t - 5 * t * t
    pt = lambda t: (X + 250 + 115 * t / 6, y0 - K * h(t))
    S.pl([pt(i / 10) for i in range(0, 73)], c='#2c6e22', w=3, d=[9, 7], step=1)
    for t in range(0, 7):
        x, y = pt(t); v = 30 - 10 * t; st = t + 1
        S.dot(x, y, c='#c2185b', r=8, step=st)
        left = t <= 3
        tx = x - 18 if left else x + 18
        al = 'r' if left else 'l'
        if t == 3:
            S.sy(x - 14, y - 34, parts('3 {s}'), z=24, al='r', step=st); S.sy(x + 14, y - 34, parts('v = 0'), z=24, al='l', step=st)
            continue
        dy = -50 if t == 0 else -26
        S.sy(tx, y + dy, parts('%d {s}' % t), z=24, al=al, step=st)
        S.sy(tx, y + dy + 30, parts('v = %s {m/s}' % str(v).replace('-', '−')), z=24, al=al, step=st)
    return S



# ------------------------------------------------------------------------------------------------ the lizard (motion along a line)
def lizard(S, cx, cy, sc=1.0, ang=0.0, step=0):
    """a green lizard seen from above, heading along +x of its own frame (rotated by ang); about 140 units long at sc = 1"""
    ca, sa = math.cos(ang), math.sin(ang)
    T = lambda p: (cx + (p[0] * ca - p[1] * sa) * sc, cy + (p[0] * sa + p[1] * ca) * sc)
    OUT, BODY, HI, DK = '#1b5e20', '#43a83a', '#7fd26a', '#14501a'
    def wig(x):                                                     # the tail waves a little
        return 5.0 * math.sin((x + 80) / 15.0) * min(1.0, max(0.0, (-12 - x) / 22.0))
    def leg(a, b, c, toes):
        S.pl([T(a), T(b), T(c)], c=OUT, w=7.6 * sc + 2.2, step=step)
        S.pl([T(a), T(b), T(c)], c=BODY, w=7.6 * sc, step=step)
        for t in toes: S.ln(*T(c), *T(t), c=OUT, w=3.2 * sc, step=step)
    leg((24, -8), (35, -21), (47, -22), [(55, -27), (57, -21), (53, -17)])
    leg((24, 8), (14, 21), (26, 26), [(33, 31), (35, 25), (29, 21)])
    leg((-18, -9), (-30, -21), (-17, -27), [(-11, -33), (-9, -27), (-12, -22)])
    leg((-18, 9), (-8, 22), (-24, 27), [(-27, 34), (-21, 33), (-17, 28)])
    top = [(-80, 0.5), (-64, -1.5), (-48, -4), (-32, -7.5), (-17, -11), (-2, -12.5), (12, -12.5), (24, -11), (34, -9), (43, -8), (50, -6.5), (56, -3), (60, 0)]
    bot = [(60, 0), (56, 3), (50, 6.5), (43, 8), (34, 9), (24, 11), (12, 12.5), (-2, 12.5), (-17, 11), (-32, 7.5), (-48, 4), (-64, 1.5), (-80, 0.5)]
    tp = [(x, y + wig(x)) for x, y in top]; bp = [(x, y + wig(x)) for x, y in bot]
    pts = smooth(tp, 5) + smooth(bp, 5)[1:]
    S.pl([T(q) for q in pts], f=BODY, c=OUT, w=2.8 * sc + 1.0, z=True, step=step)
    # lighter back and dark spots
    back = smooth([(-52, wig(-52)), (-36, -2 + wig(-36)), (-18, -6), (0, -6.5), (18, -5.5), (36, -4.5), (46, -3)], 4)
    back2 = smooth([(46, 3), (36, 4.5), (18, 5.5), (0, 6.5), (-18, 6), (-36, 2 + wig(-36)), (-52, wig(-52))], 4)
    S.pl([T(q) for q in back + back2], f=HI, c=None, w=0, z=True, step=step)
    for k, x in enumerate(range(-46, 40, 13)):
        y = (-3.6 if k % 2 == 0 else 3.6) + wig(x) * 0.5
        S.ci(*T((x, y)), 2.6 * sc, f=DK, c=None, w=0, step=step)
    S.ln(*T((-70, wig(-70))), *T((-24, wig(-24))), c=DK, w=2.2 * sc, step=step)
    for sgn in (-1, 1):                                               # eyes and nostrils
        S.ci(*T((47, sgn * 5.2)), 3.1 * sc, f='#fffbe6', c=OUT, w=1.2, step=step)
        S.ci(*T((48, sgn * 5.2)), 1.7 * sc, f='#111111', c=None, w=0, step=step)
        S.ci(*T((57, sgn * 1.8)), 0.9 * sc, f=DK, c=None, w=0, step=step)


def _rock(S, pts, step=0):
    S.pl(pts, f='#9c99a6', c='#5d5a68', w=2.4, z=True, step=step)


def _wood(S, x0, y0, x1, y1):
    S.pl([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], f='#e8b878', c='#8a5a1e', w=2.2, z=True)


def f_k1_01():          # a lizard crawls along a ruler (0 ... 100): the initial and the final position, the displacement
    S = Sc(700, 306, 1.7)
    X = lambda v: 50 + 6.0 * v
    xi, xf = X(24), X(85)
    S.w = 460
    dy = -26
    # the stone ledge
    top = [(14, 178), (40, 168), (74, 173), (108, 163), (146, 171), (182, 162), (222, 170), (262, 163), (302, 171), (342, 164), (382, 172), (422, 163), (462, 170), (502, 162), (542, 169), (582, 163), (622, 171), (660, 164), (686, 172)]
    _rock(S, [(x, y + dy) for x, y in top] + [(686, 200 + dy), (14, 200 + dy)])
    for (a, b, c_) in ((60, 186, 14), (190, 190, 10), (330, 187, 13), (470, 190, 11), (600, 186, 12)):
        S.pl([(a - c_, b + dy), (a, b - 5 + dy), (a + c_, b - 1 + dy), (a + c_ - 3, b + 4 + dy), (a - c_ + 4, b + 5 + dy)], f='#7f7c8b', c=None, w=0, z=True)
    # the ruler 0 ... 100
    _wood(S, 30, 204 + dy, 670, 262 + dy)
    for k in range(0, 101):
        x = X(k)
        big = k % 10 == 0
        S.ln(x, 204 + dy, x, 204 + dy + (22 if big else (14 if k % 5 == 0 else 8)), c='#5c3208', w=2.2 if big else 1.4)
        if big: S.tx(x, 252 + dy, _num('%d' % k), z=19, c='#4a2808')
    # the first position
    lizard(S, xi, 142 + dy, 1.0, 0.0, step=1)
    S.ln(xi, 52, xi, 120 + dy, c='ink', w=2, d=[7, 5], step=1)
    S.ar(xi, 276, xi, 246, c='ink', w=3.2, h=14, step=1)
    S.sy(xi, 300, parts('x_i'), z=25, step=1)
    # the motion
    S.ar(xi + 46, 286, xf - 46, 286, c='#d6261f', w=9, h=26, step=2)
    # the last position
    lizard(S, xf, 142 + dy, 1.0, 0.0, step=3)
    S.ln(xf, 52, xf, 120 + dy, c='ink', w=2, d=[7, 5], step=3)
    S.ar(xf, 276, xf, 246, c='ink', w=3.2, h=14, step=3)
    S.sy(xf, 300, parts('x_f'), z=25, step=3)
    # the displacement
    S.dm(xi, 54, xf, 54, c='ink', w=2.6, step=4)
    S.sy((xi + xf) / 2, 36, parts('Δx'), z=27, step=4)
    return S


def f_k1_02():          # a lizard climbs along a vertical ruler (0 ... 100)
    S = Sc(380, 590, 1.7)
    S.w = 200
    Y = lambda v: 552 - 5.0 * v
    yi, yf = Y(24), Y(85)
    # the stone wall at the right of the ruler
    rt = [(176, 26), (214, 36), (236, 66), (222, 104), (240, 146), (226, 190), (238, 236), (224, 284), (240, 330), (226, 378), (238, 424), (224, 470), (240, 516), (226, 568)]
    _rock(S, [(176, 26)] + rt[1:] + [(176, 568)])
    for (a, b, c_) in ((200, 80, 11), (214, 210, 9), (198, 300, 12), (212, 395, 10), (200, 500, 12)):
        S.pl([(a - 4, b - c_), (a + 6, b - 4), (a + 4, b + c_), (a - 6, b + 6)], f='#7f7c8b', c=None, w=0, z=True)
    # the ruler
    _wood(S, 96, 28, 176, 570)
    for k in range(0, 101):
        y = Y(k)
        big = k % 10 == 0
        S.ln(176, y, 176 - (22 if big else (14 if k % 5 == 0 else 8)), y, c='#5c3208', w=2.2 if big else 1.4)
        if big: S.tx(150, y + 7, _num('%d' % k), z=22, al='r', c='#4a2808')
    # the first and the last position
    lizard(S, 207, yi, 0.95, -math.pi / 2, step=1)
    S.ar(52, yi, 100, yi, c='ink', w=3.2, h=14, step=1)
    S.sy(44, yi + 9, parts('y_i'), z=30, al='r', step=1)
    S.ar(78, yi - 34, 78, yf + 40, c='#d6261f', w=9, h=26, step=2)
    lizard(S, 207, yf, 0.95, -math.pi / 2, step=3)
    S.ar(52, yf, 100, yf, c='ink', w=3.2, h=14, step=3)
    S.sy(44, yf + 9, parts('y_f'), z=30, al='r', step=3)
    # the displacement
    S.ln(246, yf, 300, yf, c='ink', w=2, step=4); S.ln(246, yi, 300, yi, c='ink', w=2, step=4)
    S.dm(292, yf, 292, yi, c='ink', w=2.6, step=4)
    S.sy(306, (yf + yi) / 2 + 10, parts('Δy'), z=30, al='l', step=4)
    return S


FIGS = {n[2:].replace('_', '-'): f for n, f in list(globals().items()) if n.startswith('f_k') and callable(f)}
