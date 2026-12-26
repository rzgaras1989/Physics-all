"""grade 11, section 6: electric charge, Coulomb's law, electric field and field lines"""
import math
from scene_lib import Sc
from fig11lib import parts
from f11_k3 import A, FV, NV
from f11_k5 import VL
from f11_k1 import smooth

POS, POSD = '#e0343c', '#8f1d22'          # positive charge
NEG, NEGD = '#2f9de0', '#1769a5'          # negative charge
GOLD = '#e8a317'                          # field lines
BLUE = '#1d8fd1'                          # force arrows
PUR = '#5b3b8c'
DASH = [10, 7]


def chg(S, x, y, r, s, step=0, **kw):
    """a charge: a shaded ball with a + or a − sign"""
    f, c = (POS, POSD) if s > 0 else (NEG, NEGD)
    S.ci(x, y, r, f=f, c=c, w=max(2, r * .12), step=step, **kw)
    S.ci(x - r * .3, y - r * .34, r * .3, f='rgba(255,255,255,.32)', c=None, step=step, **kw)
    k = r * .5
    w = max(3, r * .26)
    S.ln(x - k, y, x + k, y, c='#ffffff', w=w, step=step, **kw)
    if s > 0:
        S.ln(x, y - k, x, y + k, c='#ffffff', w=w, step=step, **kw)


def lab(S, x, y, s, z=30, al=None, c='ink', step=0):
    """a formula label  (q_1, F_{2,3}, ... ) through the formula engine"""
    return S.sy(x, y, parts(s), z=z, al=al, c=c, step=step)


def line_pts(path, a, b):
    """a part of a polyline: the points between arc length a and b"""
    out = []; L = 0
    for i in range(1, len(path)):
        d = math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1])
        if L + d >= a and not out:
            f = (a - L) / d if d else 0
            out.append((path[i - 1][0] + (path[i][0] - path[i - 1][0]) * f, path[i - 1][1] + (path[i][1] - path[i - 1][1]) * f))
        if out and L + d >= b:
            f = (b - L) / d if d else 0
            out.append((path[i - 1][0] + (path[i][0] - path[i - 1][0]) * f, path[i - 1][1] + (path[i][1] - path[i - 1][1]) * f))
            return out
        if out: out.append(path[i])
        L += d
    return out


def plen(path):
    return sum(math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]) for i in range(1, len(path)))


# ---------------------------------------------------------------- field lines from the real field of point charges
def trace(Q, start, sgn, box, step=3.0, maxn=4000, rs=9):
    """follow the line  sgn * E  from start;  Q = [(x, y, q)];  stops at the frame, or at a charge of the opposite kind"""
    x, y = start; pts = [(x, y)]
    def E(px, py):
        ex = ey = 0.0
        for cx, cy, q in Q:
            dx, dy = px - cx, py - cy; r2 = dx * dx + dy * dy + 1e-9; r = math.sqrt(r2)
            ex += q * dx / (r2 * r); ey += q * dy / (r2 * r)
        n = math.hypot(ex, ey) or 1e-12
        return sgn * ex / n, sgn * ey / n
    for _ in range(maxn):
        a = E(x, y); b = E(x + a[0] * step / 2, y + a[1] * step / 2)
        x += b[0] * step; y += b[1] * step; pts.append((x, y))
        if not (box[0] <= x <= box[2] and box[1] <= y <= box[3]): break
        if any(math.hypot(x - cx, y - cy) < rs for cx, cy, q in Q if q * sgn < 0 and False): break
        for cx, cy, q in Q:
            if math.hypot(x - cx, y - cy) < rs and (q > 0) != (sgn > 0): return pts
    return pts


def field_lines(Q, counts, box, r0=12, off=.5, rs=11):
    """Q = [(x, y, q)], counts = lines per charge ( >0 : from a positive charge ).  Returns paths that run along the field."""
    paths = []
    for (cx, cy, q), n in zip(Q, counts):
        if not n: continue
        for k in range(n):
            a = math.radians(360.0 * (k + off) / n)
            st = (cx + r0 * math.cos(a), cy + r0 * math.sin(a))
            p = trace(Q, st, 1 if q > 0 else -1, box, rs=rs)
            if q < 0: p = p[::-1]
            paths.append(p)
    return paths


def draw_lines(S, paths, c=GOLD, w=3.4, ah=14, fr=(.5,), dots=True, T=5.5, dc='#d11524', step=0, clip=None, dr=4.2):
    """the lines with arrow heads at the given fractions of their length, and small test charges drifting along them"""
    for i, p in enumerate(paths):
        if len(p) < 3: continue
        q = [(round(x, 1), round(y, 1)) for x, y in p[::2]] + [p[-1]]
        S.pl(q, c=c, w=w, step=step)
        L = plen(p)
        for f in fr:
            s = L * f
            seg = line_pts(p, max(0, s - 11), s)
            if len(seg) >= 2: S.ar(seg[0][0], seg[0][1], seg[-1][0], seg[-1][1], c=c, w=w, h=ah, step=step)
        if dots and L > 40:
            flat = [v for pt in q[::3] for v in pt]
            S.add('cur', step, p=[round(v, 1) for v in flat], n=1, T=T + (i % 3) * .7, r=dr, c=dc)


# ---------------------------------------------------------------- 6-1 : the two kinds of charge, the balloons
def f_k6_01():
    S = Sc(400, 190, 1.6)
    S.pl([(4, 4), (396, 4), (396, 186), (4, 186)], f='#cfeaf8', c=0, z=True)
    chg(S, 340, 52, 26, -1, 1); S.tx(292, 66, 'بارگەی نێگەتیڤ', z=40, al='r', c='#0f3d63', step=1)
    chg(S, 340, 138, 26, 1, 2); S.tx(292, 152, 'بارگەی پۆزەتیڤ', z=40, al='r', c='#7a1118', step=2)
    return S


def f_k6_04():          # (a) a balloon rubbed on hair : electrons go from the hair to the balloon
    S = Sc(360, 380, 1.8)
    S.pl([(4, 4), (356, 4), (356, 376), (4, 376)], f='#f8e4d2', c=0, z=True)
    # the hair (a dark band on the left)
    hair = smooth([(40, 60), (70, 130), (84, 210), (70, 290), (44, 370)], 12)
    S.pl(hair, c='#6b1717', w=40)
    S.pl([(x + 9, y) for x, y in hair], c='#8a2323', w=14)
    # the balloon rubber on the right
    bal = smooth([(356, 60), (250, 60), (228, 140), (222, 220), (232, 300), (252, 372)], 10) + [(356, 372)]
    S.pl(bal, f='#c8102e', c='#8f0b20', w=3, z=True)
    S.tx(300, 272, 'پڤدان', z=34, c='#ffffff', step=0)
    for y in (120, 215, 310):
        chg(S, 116, y, 21, 1)                                         # + stays on the hair
        chg(S, 150, y, 21, -1, mv={'dx': 90, 'T': 5, 'm': 'hold', 'f': .7})   # the electron goes to the balloon
    S.tx(336, 62, '(أ)', z=38, al='r'); S.tx(64, 44, 'قژ', z=30, c='#6b1717')
    S.per = True
    return S


def f_k6_03():          # (b) two balloons that carry the same (negative) charge push each other away
    S = Sc(360, 380, 1.8)
    S.pl([(4, 4), (356, 4), (356, 376), (4, 376)], f='#f8e4d2', c=0, z=True)
    L = smooth([(4, 60), (96, 60), (116, 140), (122, 220), (112, 300), (92, 372)], 10)
    S.pl([(4, 60)] + L + [(4, 372)], f='#c8102e', c='#8f0b20', w=3, z=True)
    R = smooth([(356, 60), (262, 60), (244, 140), (238, 220), (248, 300), (268, 372)], 10)
    S.pl([(356, 60)] + R + [(356, 372)], f='#c8102e', c='#8f0b20', w=3, z=True)
    for y in (120, 215, 310):
        chg(S, 80, y, 21, -1, 1); chg(S, 282, y, 21, -1, 1)
    for y in (120, 215, 310):                                          # the two negative charges push away from each other
        A(S, 180, y, 138, y, c='#8f1d22', w=5, h=17, step=2); A(S, 180, y, 222, y, c='#8f1d22', w=5, h=17, step=2)
    S.tx(180, 38, 'لێکدوورکەوتنەوە', z=22, c='#8f1d22', step=2)
    S.tx(346, 62, '(ب)', z=38, al='r')
    return S


# ---------------------------------------------------------------- Millikan's apparatus
def f_k6_05():
    S = Sc(830, 500, 1.8)
    # the chamber
    S.pl([(270, 150), (270, 400), (630, 400), (630, 150)], f='#bdbdb3', c='#555a5e', w=3, z=True)
    S.pl([(280, 160), (280, 392), (620, 392), (620, 160)], f='#3a3a38', c=0, z=True)
    S.ci(450, 150, 180, f=None, c=0) if False else None
    S.pl([(270, 150), (300, 134), (600, 134), (630, 150)], f='#d6d6cc', c='#555a5e', w=3, z=True)
    S.pl([(270, 400), (300, 414), (600, 414), (630, 400)], f='#d6d6cc', c='#555a5e', w=3, z=True)
    for y, nm in ((270, 'up'), (386, 'dn')):                                     # the two plates
        S.pl([(280, y - 8), (620, y - 8), (620, y + 6), (280, y + 6)], f='#a9bfd2', c='#5d768c', w=2, z=True)
    S.pl([(444, 262), (456, 262), (456, 276), (444, 276)], f='#3a3a38', c=0, z=True)          # the little hole
    # the atomizer
    S.pl([(170, 138), (232, 138), (232, 214), (170, 214)], f='#c9762f', c='#7a4410', w=3, z=True)
    S.ci(150, 178, 20, f='#a02828', c='#5c1212', w=3)
    S.pl([(166, 172), (240, 172), (240, 182), (166, 182)], f='#111111', c='#111111', w=2, z=True)
    S.ln(240, 177, 286, 190, c='#111111', w=5)
    # the sprayed oil drops
    S.pl([(286, 190), (440, 250), (440, 150)], f='rgba(224,52,60,.18)', c=0, z=True)
    for i, (a, b, c_, d_, T) in enumerate(((292, 187, 430, 215, 3.2), (294, 192, 432, 240, 2.8), (290, 186, 420, 170, 3.6), (296, 190, 436, 200, 3.0), (290, 190, 410, 232, 3.4))):
        S.add('fl', 0, x1=a, y1=b, x2=c_, y2=d_, n=3, T=T, r=4, c='#e0343c')
    # a drop falls through the hole into the space between the plates
    S.add('fl', 0, x1=450, y1=270, x2=450, y2=376, n=2, T=6, r=5, c='#ffd84a')
    S.ci(450, 322, 7, f='#ffd84a', c='#e8a317', w=2)
    S.per = True
    # the microscope
    S.pl([(632, 316), (700, 316), (700, 352), (632, 352)], f='#333a40', c='#111', w=2, z=True)
    S.pl([(700, 300), (726, 300), (726, 368), (700, 368)], f='#1b1f23', c='#111', w=2, z=True)
    S.pl([(726, 322), (744, 322), (744, 346), (726, 346)], f='#6b747c', c='#111', w=2, z=True)
    # the battery and the switch with their wires
    S.pl([(40, 296), (122, 296), (122, 360), (40, 360)], f='#f3d03a', c='#6e5a05', w=3, z=True)
    S.pl([(56, 282), (72, 282), (72, 296), (56, 296)], f='#d08a2c', c='#6e5a05', w=2, z=True)
    S.pl([(92, 282), (108, 282), (108, 296), (92, 296)], f='#d08a2c', c='#6e5a05', w=2, z=True)
    S.pl([(64, 282), (64, 250), (150, 250), (200, 262), (270, 270)], c='#111', w=3)
    S.pl([(100, 282), (100, 262)], c='#111', w=3)
    S.pl([(40, 330), (20, 330), (20, 420), (60, 436)], c='#111', w=3)
    S.pl([(60, 428), (150, 428), (150, 444), (60, 444)], f='#c97b30', c='#7a4410', w=3, z=True)
    S.pl([(150, 436), (270, 436), (270, 386)], c='#111', w=3)
    # the names
    z = 24
    S.tx(172, 66, 'پرژێنەر', z=z, al='r'); S.ln(120, 78, 200, 138, w=1.8)
    S.tx(430, 66, 'دلۆپە زەیتەکان', z=z, al='r'); S.ln(350, 78, 350, 176, w=1.8)
    S.tx(660, 66, 'کونێکی بچووک', z=z, al='r'); S.ln(580, 78, 452, 264, w=1.8)
    S.tx(822, 244, 'لەوحێکی بارگاوی', z=z, al='r'); S.ln(680, 252, 622, 268, w=1.8)
    S.tx(822, 452, 'لەوحێکی بارگاوی', z=z, al='r'); S.ln(680, 440, 622, 390, w=1.8)
    S.tx(822, 340, 'وردبین', z=z, al='r'); S.ln(770, 330, 744, 334, w=1.8)
    S.tx(130, 410, 'پاتری', z=z, al='r')
    S.tx(260, 480, 'سویچی کارەبایی', z=z, al='r'); S.ln(200, 468, 130, 446, w=1.8)
    return S


# ---------------------------------------------------------------- charging by induction : four panels
def _sph(S, x, y, r, step):
    S.ci(x, y, r, f='#d3dae2', c='#6b7a8c', w=3, step=step)
    S.ci(x - r * .3, y - r * .34, r * .5, f='rgba(255,255,255,.35)', c=None, step=step)


def _rod(S, x, y, step, label=False):
    S.pl([(x - 64, y - 17), (x + 64, y - 17), (x + 64, y + 17), (x - 64, y + 17)], f='#7a4fb0', c='#4a2c78', w=3, z=True, step=step)
    for dx in (-38, 0, 38): chg(S, x + dx, y, 12, -1, step)
    if label: S.tx(x + 62, y - 36, 'لاستیك', z=24, al='r', step=step)


RIGHT8 = [(52, -26), (34, -50), (62, 4), (28, -6), (34, 30), (12, 52), (50, 42), (-4, -20)]       # + charges, pulled to the near side
LEFT8 = [(-56, -30), (-34, -52), (-62, 6), (-38, -12), (-34, 30), (-12, 52), (-48, 44), (-18, 14)]  # − charges, pushed to the far side
SPR_P = [(-40, -34), (6, -54), (46, -26), (-4, -4), (-48, 12), (42, 26), (-16, 44), (22, 50)]
SPR_N = [(-18, -52), (36, -48), (-32, -10), (22, -30), (-52, 36), (30, 4), (-2, 22), (52, 8)]


def f_k6_07():
    S = Sc(780, 500, 1.9)
    R = 84
    def panel(cx, cy, step, letter, lx, plus, minus, rod=None, rodlab=False):
        _sph(S, cx, cy, R, step)
        for px, py in plus: chg(S, cx + px, cy + py, 12, 1, step)
        for nx, ny in minus: chg(S, cx + nx, cy + ny, 12, -1, step)
        S.tx(lx, cy - R + 14, letter, z=34, al='r', step=step)
        if rod: _rod(S, rod, cy, step, rodlab)
    panel(480, 125, 1, '(أ)', 770, RIGHT8, LEFT8, 652, True)
    panel(480, 365, 2, '(ب)', 770, RIGHT8, LEFT8[:5], 652)
    panel(100, 125, 3, '(ج)', 350, RIGHT8, LEFT8[:5], 272)
    panel(100, 365, 4, '(د)', 350, SPR_P, SPR_N[:5])
    # (b) : the sphere is joined to the earth, three electrons leave through the wire
    wire = [(396, 352), (320, 352), (320, 438)]
    S.pl(wire, c='#222', w=3.4, step=2)
    S.ln(298, 438, 342, 438, c='#222', w=3.4, step=2); S.ln(306, 448, 334, 448, c='#222', w=3.4, step=2); S.ln(314, 458, 326, 458, c='#222', w=3.4, step=2)
    S.tx(290, 472, 'زەوی', z=22, al='r', step=2) if False else None
    S.add('cur', 2, p=[396, 352, 320, 352, 320, 436], n=3, T=3.4, r=7, c=NEG)
    S.per = True
    return S


def f_k6_15():          # the force between two point charges : same sign (push) and opposite signs (pull)
    S = Sc(780, 250, 1.7)
    for (x1, x2, s1, st) in ((100, 300, 1, 1), (500, 700, -1, 2)):
        S.ln(x1, 118, x2, 118, c='#555', w=2.4, d=[8, 6], step=st)
        chg(S, x1, 118, 19, s1, st); chg(S, x2, 118, 19, 1, st)
        lab(S, x1, 66, ('+' if s1 > 0 else '−') + 'q_1', z=34, al='c' if False else None, step=st)
        lab(S, x2, 66, '+q_2', z=34, step=st)
    # (left) repulsion
    A(S, 80, 118, 14, 118, c='ink', w=5, h=20, step=1); A(S, 320, 118, 386, 118, c='ink', w=5, h=20, step=1)
    VL(S, 26, 196, 'F', '21', z=34, step=1); VL(S, 346, 196, 'F', '12', z=34, step=1)
    # (right) attraction
    A(S, 524, 118, 590, 118, c='ink', w=5, h=20, step=2); A(S, 676, 118, 610, 118, c='ink', w=5, h=20, step=2)
    VL(S, 538, 196, 'F', '21', z=34, step=2); VL(S, 630, 196, 'F', '12', z=34, step=2)
    S.tx(205, 238, 'هاوبارگە: لێکدوورکەوتنەوە', z=24, step=1, c='#8f1d22')
    S.tx(600, 238, 'دژبارگە: یەکترکێشکردن', z=24, step=2, c='#1d5f94')
    return S

# ---------------------------------------------------------------- Coulomb's law : three charges at the corners of a triangle
def f_k6_21():
    S = Sc(680, 400, 1.8)
    q2, q3, q1 = (170, 120), (450, 120), (170, 330)
    S.ln(*q2, *q3, c='#333', w=2.4, d=DASH, step=1); S.ln(*q2, *q1, c='#333', w=2.4, d=DASH, step=1); S.ln(*q1, *q3, c='#333', w=2.4, d=DASH, step=1)
    S.dm(170, 70, 450, 70, c='#444', w=2, h=12, step=1); lab(S, 310, 56, '4.00 {m}', z=26, step=1)
    S.dm(122, 120, 122, 330, c='#444', w=2, h=12, step=1); lab(S, 114, 232, '3.00 {m}', z=26, al='r', step=1)
    lab(S, 356, 280, '5.00 {m}', z=26, al='l', step=1)
    chg(S, *q2, 15, -1, 1); chg(S, *q3, 15, 1, 1); chg(S, *q1, 15, 1, 1)
    lab(S, 210, 108, 'q_2', z=30, step=1); lab(S, 472, 160, 'q_3', z=30, step=1); lab(S, 194, 352, 'q_1', z=30, step=1)
    # F on q3 : q2 pulls it to the left, q1 pushes it up and to the right
    A(S, 432, 120, 322, 120, c=BLUE, w=6, h=20, step=2); FV(S, 322, 166, sub='2,3', z=30, step=2)
    S.ln(450, 120, 600, 120, c='#333', w=2.2, d=DASH, step=3)
    A(S, 460, 112, 544, 49, c=BLUE, w=6, h=20, step=3); FV(S, 552, 66, sub='1,3', z=30, step=3)
    S.arc(450, 120, 62, -37, 0, c='#333', w=2.4, step=3); S.tx(528, 108, 'θ', z=26, f='e', step=3)
    return [(S, '6-6', None)]


def f_k6_22():          # the two forces on q3 added tip to tail
    S = Sc(560, 440, 1.8)
    O = (40, 390); k = 340
    T = (O[0] + k * math.cos(math.radians(37)), O[1] - k * math.sin(math.radians(37)))
    E2 = (T[0] - k * .52, T[1])
    S.ln(*O, 440, 390, c='#333', w=3, d=DASH, step=1)
    A(S, *O, *T, c=BLUE, w=7, h=24, step=1); FV(S, 214, 336, sub='3,1', z=34, step=1)
    S.arc(O[0], O[1], 96, -37, 0, c='#333', w=2.6, step=1)
    lab(S, 130, 428, '{θ} = 37.0{°}', z=28, al='l', step=1)
    A(S, *T, *E2, c=BLUE, w=7, h=24, step=2); FV(S, 168, 150, sub='3,2', z=34, step=2)
    S.ln(*O, *E2, c=NV, w=6, d=DASH, step=3); S.ar(O[0] + (E2[0] - O[0]) * .93, O[1] + (E2[1] - O[1]) * .93, E2[0], E2[1], c=NV, w=6, h=22, step=3)
    FV(S, 10, 70, sub='3', z=34, step=3); S.tx(86, 70, 'بەرەنجام', z=28, al='l', c=NV, step=3)
    return S


def f_k6_24():
    S = Sc(540, 250, 1.8)
    xa, xb, xc = 60, 280, 430
    S.dm(xa, 62, xc, 62, c='#2a4d9b', w=2.6, h=14, d=[9, 6], step=2); lab(S, (xa + xc) / 2, 48, 'x_{1,3} = 5 {cm}', z=26, step=2)
    S.ln(xa, 150, xc, 150, c='#222', w=3, step=1)
    chg(S, xa, 150, 22, 1, 1); chg(S, xb, 150, 22, 1, 1); chg(S, xc, 150, 22, -1, 1)
    lab(S, (xa + xb) / 2, 118, 'x_{1,2} = 3 {cm}', z=22, step=2); lab(S, (xb + xc) / 2, 118, 'x_{2,3} = 2 {cm}', z=22, step=2)
    lab(S, xa, 218, 'q_1', z=30, step=1); lab(S, xb, 218, 'q_2', z=30, step=1); lab(S, xc, 218, 'q_3', z=30, step=1)
    return S


def _axis(W, signs, names, frac, tot, p, rest, forces, x0name='x = 0', x0at=0, H=372, fl=(0, 1)):
    """three charges on a line;  forces = (left name, right name) for the two forces on the middle charge, drawn towards the charge that pulls / away from the one that pushes"""
    S = Sc(W, H, 1.8)
    xa, xb = 70, W - 70
    xm = xa + (xb - xa) * frac
    y = 250
    for x, a, b in ((xa, 36, y - 12), (xb, 36, y - 12), (xm, 92, y - 12)):
        S.ln(x, a, x, b, c='#222', w=2.2, d=None if x != xm else None, step=1)
    S.ln(xa - 30, y, xb + 30, y, c='#111', w=3.4, step=1)
    S.ln(xa, 40, xb, 40, c='#222', w=1.8, step=1) if False else None
    S.dm(xa, 40, xb, 40, c='#222', w=2.2, h=12, step=1)
    S.pl([(xa + (xb - xa) * .4 - 80, 28), (xa + (xb - xa) * .4 + 80, 28), (xa + (xb - xa) * .4 + 80, 52), (xa + (xb - xa) * .4 - 80, 52)], f='#ffffff', c=0, z=True, step=1) if False else None
    lab(S, (xa + xb) / 2, 28, tot, z=28, step=1)
    S.dm(xa, 98, xm, 98, c='#222', w=2.2, h=12, step=1); lab(S, (xa + xm) / 2, 86, p, z=28, step=1)
    S.dm(xm, 98, xb, 98, c='#222', w=2.2, h=12, step=1); lab(S, (xm + xb) / 2, 86, rest, z=28, step=1)
    chg(S, xa, y, 20, signs[0], 1); chg(S, xm, y, 20, signs[1], 1); chg(S, xb, y, 20, signs[2], 1)
    for x, n in ((xa, names[0]), (xm, names[1]), (xb, names[2])): lab(S, x, y + 62, n, z=30, step=1)
    lab(S, xa - 40, y + 104, x0name, z=26, al='l', step=1)
    # forces on the middle charge  (fl: direction of the left arrow, of the right arrow : -1 left, +1 right)
    (nl, nr), (dl, dr) = forces, fl
    A(S, xm + dl * 26, y, xm + dl * 130, y, c=BLUE, w=6, h=20, step=2)
    A(S, xm + dr * 26, y, xm + dr * 130, y, c=BLUE, w=6, h=20, step=2)
    FV(S, xm - 128, y + 62, z=28, step=2, sub=nl); FV(S, xm + 84, y + 62, z=28, step=2, sub=nr)
    return S


def f_k6_27():          # q3 (negative) between two positive charges : both attract it
    return _axis(640, (1, -1, 1), ('q_2', 'q_3', 'q_1'), .39, '2.0 {m}', 'p', '2.0 {m} − p', ('3,2', '3,1'), fl=(-1, 1))


def f_k6_29():          # all three positive : q1 pushes q3 to the right, q2 pushes it to the left
    return _axis(640, (1, 1, 1), ('q_1', 'q_3', 'q_2'), .41, '1.5 {m}', 'p', '1.5 − p', ('2,3', '1,3'), fl=(-1, 1))


def f_k6_31():          # q1, q2 negative and q3 positive : the middle charge is pulled to both
    return _axis(640, (-1, 1, -1), ('q_1', 'q_3', 'q_2'), .62, '0.4 {m}', 'p', '0.4 − p', ('1,3', '2,3'), fl=(-1, 1))


# ---------------------------------------------------------------- Coulomb's torsion balance
def ell(cx, cy, rx, ry, a0=0, a1=360, n=48):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def f_k6_36():
    S = Sc(700, 380, 1.8)
    # the glass cylinder (seen a little from the side)
    S.pl([(150, 120), (470, 120), (470, 340), (150, 340)], f='rgba(214,230,242,.55)', c='#7d8b99', w=3, z=True, step=1)
    S.pl(ell(150, 230, 44, 110), f='rgba(236,244,250,.8)', c='#7d8b99', w=3, z=True, step=1)
    S.pl(ell(470, 230, 44, 110), f='#6d737b', c='#43484e', w=3, z=True, step=1)
    # the graduated ring
    S.pl(ell(262, 230, 34, 104), c='#b01822', w=9, step=1)
    for a in range(0, 360, 12):
        r = math.radians(a)
        S.ln(262 + 34 * math.cos(r), 230 + 104 * math.sin(r), 262 + 27 * math.cos(r), 230 + 93 * math.sin(r), c='#ffffff', w=2, step=1)
    # the fibre, the rod, the movable charged ball and its balance weight
    S.ln(250, 124, 250, 168, c='#444', w=2, step=1)
    S.ln(250, 160, 250, 292, c='#7a1c1c', w=6, step=1)
    S.ln(238, 230, 262, 230, c='#8a8f96', w=4, step=1)
    chg(S, 250, 152, 12, 1, 1)
    S.ci(250, 304, 17, f='#d6dade', c='#7b8188', w=3, step=1); S.ci(244, 298, 6, f='rgba(255,255,255,.7)', c=None, step=1)
    # the second charged ball is pushed in through the top
    S.pl([(322, 62), (338, 62), (338, 120), (322, 120)], f='#cfd6dd', c='#7d8b99', w=2, z=True, step=1)
    S.ln(330, 66, 330, 150, c='#555', w=3, step=1)
    S.pl([(318, 50), (342, 50), (342, 64), (318, 64)], f='#8c4a1a', c='#4d2608', w=2, z=True, step=1)
    chg(S, 330, 160, 17, 1, 1)
    # the side tube with the scale
    S.pl([(514, 196), (610, 196), (610, 264), (514, 264)], f='#e5e9ee', c='#7d8b99', w=3, z=True, step=1)
    S.pl([(610, 206), (650, 206), (650, 254), (610, 254)], f='#cfd6dd', c='#7d8b99', w=3, z=True, step=1)
    S.pl([(650, 220), (676, 220), (676, 240), (650, 240)], f='#9aa3ad', c='#5d6770', w=2, z=True, step=1)
    # the names
    S.tx(236, 54, 'گۆیەکی بارگاوی', z=26, al='r', step=2); S.ln(164, 66, 236, 142, w=1.8, step=2)
    S.tx(690, 60, 'تەنێکی بارگاوی', z=26, al='r', step=2); S.ln(560, 70, 350, 156, w=1.8, step=2)
    S.tx(690, 160, 'ئەو بارگەیەی بەرتەنی', z=26, al='r', step=2) if False else None
    return S


# ---------------------------------------------------------------- the electric field of a charged sphere on a test charge
def fat(S, x1, x2, y, c='#f5d020', e='#1d5f94', step=0, hh=24, sh=11, hl=44):
    d = 1 if x2 > x1 else -1
    xb = x2 - d * hl
    S.pl([(x1, y - sh), (xb, y - sh), (xb, y - hh), (x2, y), (xb, y + hh), (xb, y + sh), (x1, y + sh)], f=c, c=e, w=3, z=True, step=step)


def _efield(s, letter, flip=False):
    S = Sc(540, 310, 1.8)
    f = (POS, POSD) if s > 0 else (NEG, NEGD)
    S.ci(120, 150, 104, f=f[0], c=f[1], w=3, step=1)
    S.ci(86, 112, 44, f='rgba(255,255,255,.28)', c=None, step=1)
    import random
    rnd = random.Random(7 if s > 0 else 9)
    pts = []
    while len(pts) < 14:
        a = rnd.random() * 6.28; r = rnd.random() ** .5 * 80
        p = (120 + r * math.cos(a), 150 + r * math.sin(a))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 34 for q in pts): pts.append(p)
    for x, y in pts:
        S.ln(x - 10, y, x + 10, y, c='#111', w=3.4, step=1)
        if s > 0: S.ln(x, y - 10, x, y + 10, c='#111', w=3.4, step=1)
    lab(S, 22, 46, 'Q', z=48, step=1)
    q0x = 330 if s > 0 else 410
    chg(S, q0x, 150, 19, 1, 2); lab(S, q0x - 12, 100, 'q_0', z=34, step=2)
    if s > 0: fat(S, 372, 520, 150, step=3); VL(S, 438, 226, 'E', '', z=36, step=3)
    else: fat(S, 378, 236, 150, step=3); VL(S, 296, 226, 'E', '', z=36, step=3)
    S.tx(500, 286, letter, z=34, step=3)
    # the force on the test charge : small drifting charges show the direction of the field
    if s > 0: S.add('fl', 3, x1=372, y1=150, x2=520, y2=150, n=2, T=3.2, r=6, c='#d11524')
    else: S.add('fl', 3, x1=378, y1=150, x2=236, y2=150, n=2, T=3.2, r=6, c='#d11524')
    S.per = True
    return S


def f_k6_42(): return [(_efield(1, '(أ)'), None, None), (_efield(-1, '(ب)'), None, None)]      # k6-44 (the second picture) is dropped, it is shown here


# ---------------------------------------------------------------- the field of two charges at a point P
def _two_fields(W, H, q1, q2, P, k, hyp, dv, dh, d2, ang_at, E1len, E2len, e2dir):
    S = Sc(W, H, 1.8)
    S.ln(*P, *q1, c='#222', w=2.6, d=DASH, step=1); S.ln(*q1, *q2, c='#222', w=2.6, d=DASH, step=1); S.ln(*P, *q2, c='#222', w=2.6, d=DASH, step=1)
    chg(S, *q1, 16, 1, 1); chg(S, *q2, 16, -1, 1)
    S.ci(*P, 8, f='#111', c='#111', step=1); lab(S, P[0] - 44, P[1] - 4, 'P', z=34, step=1)
    lab(S, q1[0] - 12, q1[1] + 54, 'q_1', z=34, al='r', step=1); lab(S, q2[0] + 8, q2[1] + 54, 'q_2', z=34, step=1)
    # dimensions
    S.dm(q1[0] - 54, P[1], q1[0] - 54, q1[1], c='#222', w=2.2, h=12, step=1); lab(S, q1[0] - 64, (P[1] + q1[1]) / 2, dv, z=28, al='r', step=1)
    S.dm(q1[0], q1[1] + 112, q2[0], q1[1] + 112, c='#222', w=2.2, h=12, step=1); lab(S, (q1[0] + q2[0]) / 2, q1[1] + 100, dh, z=28, step=1)
    mx, my = (P[0] + q2[0]) / 2, (P[1] + q2[1]) / 2
    lab(S, mx + 26, my - 18, hyp, z=28, al='l', step=1)
    # the fields
    A(S, P[0], P[1] - 8, P[0], P[1] - 8 - E1len, c='#e8872b', w=9, h=26, step=2); VL(S, P[0] + 26, P[1] - E1len + 6, 'E', '1', z=34, step=2)
    ux, uy = (q2[0] - P[0]) / math.hypot(q2[0] - P[0], q2[1] - P[1]), (q2[1] - P[1]) / math.hypot(q2[0] - P[0], q2[1] - P[1])
    A(S, P[0] + 6 * ux, P[1] + 6 * uy, P[0] + E2len * ux, P[1] + E2len * uy, c='#e8872b', w=9, h=26, step=3)
    VL(S, P[0] + E2len * ux + 18, P[1] + E2len * uy - 6, 'E', '2', z=34, step=3)
    return S, ux, uy


def f_k6_45():
    q1 = (210, 520); q2 = (420, 520); P = (210, 240)
    S, ux, uy = _two_fields(620, 660, q1, q2, P, 700, '0.500 {m}', '0.400 {m}', '0.300 {m}', None, None, 150, 78, None)
    th = math.degrees(math.atan2(0.4, 0.3))
    S.arc(q2[0], q2[1], 62, 180, 180 + th, c='#222', w=2.6, step=1); S.tx(q2[0] - 100, q2[1] - 30, 'θ', z=28, f='e', step=1)
    return [(S, '12-6', None)]


def f_k6_47():
    q1 = (200, 470); q2 = (590, 470); P = (200, 230)
    S, ux, uy = _two_fields(690, 600, q1, q2, P, 500, '0.94 {m}', '0.5 {m}', '0.800 {m}', None, None, 150, 56, None)
    th = math.degrees(math.atan2(0.8, 0.5))
    S.arc(P[0], P[1], 64, 90 - th, 90, c='#222', w=2.6, step=1); S.tx(P[0] + 36, P[1] + 98, 'θ', z=28, f='e', step=1)
    return S


# ---------------------------------------------------------------- field lines
def f_k6_51():          # (a) a positive point charge : lines go outwards   (b) a negative point charge : lines come in
    S = Sc(440, 800, 1.8)
    for cy, s, letter in ((200, 1, '(أ)'), (590, -1, '(ب)')):
        cx = 220
        for k in range(12):
            a = math.radians(30 * k)
            p0 = (cx + 36 * math.cos(a), cy + 36 * math.sin(a)); p1 = (cx + 160 * math.cos(a), cy + 160 * math.sin(a))
            if s > 0:
                S.ln(*p0, *p1, c=GOLD, w=3.6, step=1); S.ar(cx + 100 * math.cos(a), cy + 100 * math.sin(a), cx + 160 * math.cos(a), cy + 160 * math.sin(a), c=GOLD, w=3.6, h=18, step=1)
                S.add('cur', 1, p=[round(v, 1) for v in (*p0, *p1)], n=1, T=3.6 + (k % 3) * .5, r=4.6, c='#d11524')
            else:
                S.ln(*p0, *p1, c=GOLD, w=3.6, step=1); S.ar(cx + 160 * math.cos(a), cy + 160 * math.sin(a), cx + 90 * math.cos(a), cy + 90 * math.sin(a), c=GOLD, w=3.6, h=18, step=1)
                S.add('cur', 1, p=[round(v, 1) for v in (*p1, *p0)], n=1, T=3.6 + (k % 3) * .5, r=4.6, c='#d11524')
        chg(S, cx, cy, 30, s, 1)
        S.tx(400, cy + 170, letter, z=34, step=1)
    S.per = True
    return S


def f_k6_55():          # +2q and −q : twice as many lines leave the positive charge
    W, H = 600, 540
    S = Sc(W, H, 1.8)
    Q = [(220, 270, 2), (390, 270, -1)]
    paths = field_lines(Q, [16, 0], (0, 0, W, H), r0=24, off=0, rs=22)
    draw_lines(S, paths, step=1)
    chg(S, 220, 270, 24, 1, 1); chg(S, 390, 270, 24, -1, 1)
    lab(S, 168, 262, '+2q', z=34, al='r', step=1); lab(S, 424, 262, '−q', z=34, al='l', step=1)
    S.per = True
    return S


def _lines_box(sg, labels=('+4', '+1'), counts=(16, 4), W=460, H=460):
    S = Sc(W, H, 1.8)
    Q = [(150, 230, sg * 4), (330, 230, sg * 1)]
    paths = field_lines(Q, list(counts), (6, 6, W - 6, H - 6), r0=10, off=.5, rs=10)
    S.pl([(6, 6), (W - 6, 6), (W - 6, H - 6), (6, H - 6)], f='#ffffff', c='#222', w=3.4, z=True)
    draw_lines(S, paths, c='#222', w=2.4, ah=12, fr=(.4,), dc='#d11524', dr=4)
    for (x, y, q), t in zip(Q, labels):
        S.ci(x, y, 6, f='#111', c='#111')
        lab(S, x + 2, y - 16, t, z=28, c='#c0141c', al='l')
    S.per = True
    return S


def f_k6_60(): return _lines_box(1, ('+4', '+1'))
def f_k6_59(): return _lines_box(-1, ('−4', '−1'))


def f_k6_62():
    W, H = 460, 600
    S = Sc(W, H, 1.8)
    Q = [(230, 250, 8), (230, 520, -3)]
    paths = field_lines(Q, [16, 0], (4, 4, W - 4, H - 4), r0=40, off=.5, rs=34)
    draw_lines(S, paths, step=1, ah=16, w=4)
    for (x, y), r, n in (((230, 250), 38, 'q_2'), ((230, 520), 32, 'q_1')):
        S.ci(x, y, r, f='#cfd3d8', c='#8b9097', w=3, step=1); S.ci(x - r * .3, y - r * .34, r * .45, f='rgba(255,255,255,.55)', c=None, step=1)
        lab(S, x, y + 10, n, z=34, step=1)
    S.per = True
    return [(S, '19-6', None)]


def f_k6_56():          # charge on an irregular conductor : it crowds at the pointed end, where the field is strongest
    S = Sc(620, 340, 1.8)
    top = [(60, 170), (84, 96), (150, 56), (250, 66), (360, 108), (470, 140), (538, 150), (566, 170)]
    low = [(538, 190), (470, 200), (360, 232), (250, 274), (150, 284), (84, 244)]
    out = smooth(top + low + [(60, 170), (84, 96)], 10)
    out = out[:out.index(min(out, key=lambda p: math.hypot(p[0] - 84, p[1] - 96)), 40)] if False else out
    S.pl(out[:-10], f='#8fa9b6', c='#5d7482', w=3.4, z=True, step=1)
    S.ci(210, 120, 60, f='rgba(255,255,255,.18)', c=None, step=1)
    for x, y in ((118, 112), (96, 214), (140, 168)): chg(S, x, y, 15, -1, 1)
    for x, y in ((520, 160), (524, 182), (486, 172), (490, 146), (498, 196)): chg(S, x, y, 13, -1, 1)
    # the field leaves the surface at right angles : weak where the charge is thin, strong at the point
    poly = out[:-10]
    cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)
    for (tx_, ty_, L) in ((84, 90, 40), (56, 150, 40), (56, 200, 40), (96, 254, 40), (150, 284, 40), (230, 62, 34), (330, 98, 40),
                          (520, 144, 84), (566, 170, 96), (520, 196, 84), (470, 202, 70), (440, 134, 66)):
        k = min(range(len(poly)), key=lambda t: (poly[t][0] - tx_) ** 2 + (poly[t][1] - ty_) ** 2)
        p0 = poly[k]; pa = poly[k - 2]; pb = poly[(k + 2) % len(poly)]
        tx2, ty2 = pb[0] - pa[0], pb[1] - pa[1]; nn = math.hypot(tx2, ty2) or 1
        nx, ny = ty2 / nn, -tx2 / nn
        if (p0[0] + nx - cx) ** 2 + (p0[1] + ny - cy) ** 2 < (p0[0] - cx) ** 2 + (p0[1] - cy) ** 2: nx, ny = -nx, -ny
        A(S, p0[0] + nx * 4, p0[1] + ny * 4, p0[0] + nx * (L + 4), p0[1] + ny * (L + 4), c='#1769a5', w=4, h=15, step=2)
    S.tx(130, 330, 'بواری کارەبایی لاوازە', z=22, c='#1769a5', step=2) if False else None
    return S


FIGS = {n[2:].replace('_', '-'): f for n, f in list(globals().items()) if n.startswith('f_k') and callable(f)}
