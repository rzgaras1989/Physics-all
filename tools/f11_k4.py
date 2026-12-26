"""grade 11, section 4: work, energy and power"""
import math
from scene_lib import Sc
from fig11lib import parts
from f11_k3 import car
from f11_k5 import VL

NV = '#3b72d9'            # blue labels : readable on a white and on a dark card
NVD = '#1e3a8a'           # the same blue on a pastel box
GR = '#14a44d'            # force of the book's first figure
BL = '#1d8fd1'            # force arrows
RD = '#c1121f'
SKIN = '#f1c7a0'
SLV = '#8f9aa8'


def mv_range(S, i0, i1, kf, T):
    for it in S.items[i0:i1]:
        it['mv'] = {'kf': kf, 'T': T}


def kf_slide(d, a=.16, b=.7):
    """wait, slide d to the right, hold"""
    return [[0, 0, 0], [a, 0, 0], [b, d, 0], [.92, d, 0], [1, d, 0]]


def rect(x, y, w, h):
    return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]


def block(S, x, y, w, h, f='#c1121f', c='#111111', wd=5, d=None, step=0):
    """a block standing on the ground: (x, y) = middle of its bottom edge"""
    return S.pl(rect(x, y - h / 2, w, h), f=f, c=c, w=wd, z=True, d=d, step=step)


def hand(S, x, y, ang):
    """a hand with a sleeve; (x, y) = the hand, the arm comes from the direction ang (screen degrees)"""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    S.ln(x + ux * 46, y + uy * 46, x + ux * 14, y + uy * 14, c=SKIN, w=22)
    S.ln(x + ux * 78, y + uy * 78, x + ux * 42, y + uy * 42, c=SLV, w=30)
    S.ci(x, y, 17, f=SKIN, c='#b98a63', w=2.2)
    S.ci(x - ux * 3 - uy * 5, y - uy * 3 + ux * 5, 6, f='#e8b88c', c=None)


# ------------------------------------------------------------------ 4-1 : work, the angle between F and d
def f_k4_02():
    S = Sc(760, 340, 1.6)
    T = 5.4
    gy, x0, d = 232, 105, 335
    bw, bh = 112, 76
    S.ln(30, gy, 735, gy, c='ink', w=6)
    block(S, x0, gy, bw, bh, f='rgba(193,18,31,.12)', c='#8a8f98', wd=3, d=[9, 7])             # where the block was at the start
    S.ln(x0, gy + 8, x0, 300, c='#8a8f98', w=2, d=[5, 5]); S.ln(x0 + d, gy + 8, x0 + d, 300, c='#8a8f98', w=2, d=[5, 5])
    S.dm(x0, 292, x0 + d, 292, c='ink', w=3, h=15)
    S.sy(x0 + d / 2, 336, parts('d'), z=46)
    i0 = len(S.items)
    block(S, x0, gy, bw, bh)
    tx_, ty_ = x0 + bw / 2 + 6, gy - bh / 2 - 14
    th = math.radians(32); L = 175
    ex, ey = tx_ + L * math.cos(th), ty_ - L * math.sin(th)
    S.ln(tx_, ty_, ex + 70, ty_, c='ink', w=2.4, d=[8, 6])                                    # the horizontal through the tail
    S.ar(tx_, ty_, ex, ey, c=GR, w=7, h=26)
    S.ar(tx_, ty_, ex, ty_, c='#f08c00', w=5, h=18)
    S.ln(ex, ey + 6, ex, ty_ - 4, c='#f08c00', w=2.2, d=[5, 5])
    S.arc(tx_, ty_, 62, -32, 0, c='ink', w=2.8)
    S.sy(tx_ + 78, ty_ - 8, parts('θ'), z=34, al='l', c=NV)
    S.sy(ex + 14, ey + 2, parts('F'), z=44, al='l', c=NV)
    S.sy((tx_ + ex) / 2 - 10, ty_ + 34, parts('F {cos} θ'), z=30, c='#b45f06')
    mv_range(S, i0, len(S.items), kf_slide(d), T)
    S.per = True; S.rest = .84 * T
    return S


# ------------------------------------------------------------------ 4-1 : the sign of the work (four quadrants)
def f_k4_08():
    S = Sc(880, 600, 1.6)
    T = 6.0
    cx, cy = 440, 305
    X0, X1, Y0, Y1 = 105, 775, 90, 530
    D = 70
    K = .5
    for (xa, ya, xb, yb, f) in ((X0, Y0, cx, cy, '#e3edf4'), (cx, Y0, X1, cy, '#fbf3d0'), (X0, cy, cx, Y1, '#e3edf4'), (cx, cy, X1, Y1, '#fbf3d0')):
        S.pl([(xa, ya), (xb, ya), (xb, yb), (xa, yb)], f=f, c=0, z=True)
    S.pl([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], c='#111', w=4, z=True)
    S.ln(cx, Y0, cx, Y1, c='#111', w=4); S.ln(X0, cy, X1, cy, c='#111', w=4)
    S.tx((cx + X1) / 2, 54, 'ئیشی پۆزەتیڤ (+)', z=34, c='#c98400')
    S.tx((X0 + cx) / 2, 54, 'ئیشی نێگەتیڤ (−)', z=34, c='#2b86c9')
    S.sy(cx, Y0 - 8, parts('90°'), z=28, c='ink'); S.sy(cx, Y1 + 32, parts('270°'), z=28, c='ink')
    S.sy(X0 - 10, cy + 10, parts('180°'), z=28, al='r', c='ink'); S.sy(X1 + 10, cy + 10, parts('0°'), z=28, al='l', c='ink')
    S.arc(cx, cy, 72, -145, 0, c='#111', w=3)
    S.ln(cx, cy, cx + 118 * math.cos(math.radians(145)), cy - 118 * math.sin(math.radians(145)), c='ink', w=3, d=[9, 7])
    S.sy(cx + 20, cy - 16, parts('θ'), z=30, al='l', c=NV)
    cars = [(495, 240, 'tr'), (288, 240, 'tl'), (248, 468, 'bl'), (540, 468, 'br')]
    ang = math.radians(35)
    for (x, yb, q) in cars:
        S.ar(x, yb + 40, x + D, yb + 40, c='#111', w=3.4, h=14)
        VL(S, x + D / 2 - 8, yb + 34, 'd', None, z=26, c='#111', al='l')
        i0 = len(S.items)
        car(S, x, yb, K, col='#d6242b')
        if q in ('tr', 'tl'):
            sg = 1 if q == 'tr' else -1
            bx, by = x + sg * 118 * K, yb - 32 * K          # the bumper
            hx, hy = bx + sg * 86 * math.cos(ang), by - 86 * math.sin(ang)
            S.ln(bx, by, hx, hy, c='#d9a406', w=3)
            S.ar(bx + sg * 8 * math.cos(ang), by - 8 * math.sin(ang), bx + sg * 76 * math.cos(ang), by - 76 * math.sin(ang), c=BL, w=6, h=20)
            hand(S, hx, hy, -35 if sg > 0 else 180 + 35)
            mx, my = bx + sg * 42 * math.cos(ang), by - 42 * math.sin(ang)
            VL(S, mx + (-14 if sg > 0 else 6), my - 30, 'F', None, z=34, c=NV, al='l')
        else:
            sg = 1 if q == 'br' else -1
            px, py = x + sg * 4, yb - 80 * K - 4            # the palm on the roof
            ux, uy = -sg * math.cos(ang), -math.sin(ang)     # the arm comes from the middle of the picture
            S.ln(px + ux * 70, py + uy * 70, px + ux * 18, py + uy * 18, c=SKIN, w=22)
            S.ln(px + ux * 112, py + uy * 112, px + ux * 62, py + uy * 62, c=SLV, w=30)
            S.ci(px, py, 19, f=SKIN, c='#b98a63', w=2.2)
            S.ar(px + ux * 92, py + uy * 92, px + ux * 30, py + uy * 30, c=BL, w=6, h=20)
            VL(S, px + ux * 62 + (24 if sg > 0 else -52), py + uy * 62 - 22, 'F', None, z=34, c=NV, al='l')
        mv_range(S, i0, len(S.items), kf_slide(D), T)
    S.per = True; S.rest = .84 * T
    return S


# ------------------------------------------------------------------ 4-2 : work-energy theorem on a conveyor
def f_k4_22():
    S = Sc(760, 330, 1.6)
    T = 6.0
    by = 218
    S.pl([(30, by), (730, by), (730, by + 54), (30, by + 54)], f='#2b313a', c='#111', w=3, z=True)
    S.pl([(30, by), (730, by), (730, by + 14), (30, by + 14)], f='#8c97a5', c=0, z=True)
    for x in range(40, 730, 14):
        S.ln(x, by + 18, x + 7, by + 18, c='#c9d1db', w=4)
    xs, xe = 190, 530
    gh = lambda x, f: S.pl(rect(x, by - 52, 74, 104), f=f, c='#3b4350', w=3, z=True)
    gh(xs, 'rgba(180,188,198,.55)'); gh(xe, 'rgba(60,66,76,.45)')
    S.ln(xs, by + 20, xs, 296, c='ink', w=2, d=[5, 5]); S.ln(xe, by + 20, xe, 296, c='ink', w=2, d=[5, 5])
    S.dm(xs, 290, xe, 290, c='ink', w=3, h=14)
    S.sy((xs + xe) / 2, 326, parts('Δx'), z=36)
    VL(S, xs - 58, 72, 'v', 'i', z=36, c=NV, al='l'); S.ar(xs - 58, 86, xs + 4, 86, c=NV, w=3.6, h=14)
    VL(S, xe - 8, 72, 'v', 'f', z=36, c=NV, al='l'); S.ar(xe - 64, 86, xe + 50, 86, c=NV, w=3.6, h=14)
    i0 = len(S.items)
    S.pl(rect(xs, by - 52, 74, 104), f='#9aa3af', c='#3b4350', w=3, z=True)
    S.pl([(xs - 37, by - 22), (xs + 37, by - 22), (xs + 37, by - 8), (xs - 37, by - 8)], f='#808a97', c=0, z=True)
    S.ar(xs + 44, by - 60, xs + 150, by - 60, c=BL, w=6, h=20)
    VL(S, xs + 104, by - 74, 'F', None, z=34, c=NV, al='l')
    d = xe - xs
    kf = [[0, 0, 0], [.14, 0, 0]] + [[.14 + .66 * k / 8, d * (k / 8) ** 2, 0] for k in range(1, 9)] + [[.92, d, 0], [1, d, 0]]
    mv_range(S, i0, len(S.items), kf, T)
    S.per = True; S.rest = .86 * T
    return S


# ------------------------------------------------------------------ 4-2 : a sled that stops because of friction
def f_k4_25():
    S = Sc(740, 300, 1.6)
    T = 6.0
    gy, x0, d = 200, 300, 260
    S.ln(30, gy, 710, gy, c='#2f7fd0', w=6)
    S.ln(x0, gy + 14, x0, 262, c='ink', w=2, d=[5, 5]); S.ln(x0 + d, gy + 14, x0 + d, 262, c='ink', w=2, d=[5, 5])
    S.ar(x0, 260, x0 + d, 260, c='ink', w=3.4, h=14)
    S.sy(x0 + d / 2, 296, parts('d'), z=44)
    VL(S, x0 - 36, 40, 'v', 'i', z=38, c=RD, al='l'); S.ar(x0 - 70, 62, x0 + 130, 62, c=RD, w=5, h=20)
    i0 = len(S.items)
    k = 1.45
    P = lambda px, py: (x0 + px * k, gy + py * k)

    def Q(pts):
        return [P(*q) for q in pts]
    S.pl(Q([(-90, -22), (74, -22), (74, -40), (-90, -40)]), f='#f5e6c0', c='#9b2a2a', w=3.4, z=True)
    S.pl(Q([(-96, -4), (70, -4), (94, -6), (108, -22), (100, -40), (82, -50)]), c='#b4232a', w=8)
    for xx in (-70, 40):
        S.ln(*P(xx, -6), *P(xx, -24), c='#b4232a', w=6)
    S.ci(*P(-2, -31), 6, f='#111', c=None)
    S.ar(*P(-70, -64), *P(-140, -64), c=BL, w=7, h=22)
    VL(S, P(-196, -58)[0], P(-196, -58)[1], 'F', 'k', z=38, c=NV, al='l')
    kf = [[0, 0, 0], [.1, 0, 0], [.25, .35 * d, 0], [.4, .617 * d, 0], [.55, .8 * d, 0], [.7, .923 * d, 0], [.82, .987 * d, 0], [.9, d, 0], [1, d, 0]]
    mv_range(S, i0, len(S.items), kf, T)
    S.per = True; S.rest = .9 * T
    return S


# ------------------------------------------------------------------ 4-2 : gravitational potential energy, the zero level
def f_k4_31():
    S = Sc(760, 440, 1.6)
    yA, yB, yC = 58, 218, 378
    S.ln(0, yC, 440, yC, c='ink', w=3)
    wall = '#4753b3'
    S.pl([(250, yA), (430, yA), (430, yC), (250, yC)], f=wall, c='#2f3a8c', w=2, z=True)
    S.pl([(20, yB), (250, yB), (250, yC), (20, yC)], f=wall, c='#2f3a8c', w=2, z=True)
    for (wx, wy) in ((340, 130), (135, 290)):
        S.pl(rect(wx, wy, 90, 60), f='#ffffff', c='#2f3a8c', w=3, z=True)
        S.ln(wx, wy - 30, wx, wy + 30, c='#2f3a8c', w=3); S.ln(wx - 45, wy, wx + 45, wy, c='#2f3a8c', w=3)
    for y, l in ((yA, 'A'), (yB, 'B'), (yC, 'C')):
        S.ln(430, y, 650, y, c='ink', w=2.6, d=[12, 9])
        S.sy(672, y + 12, parts(l), z=40, al='l', c=NV)
    S.dm(512, yA, 512, yB, c='ink', w=2.6, h=12); S.dm(582, yA, 582, yC, c='ink', w=2.6, h=12)
    S.sy(512 - 14, (yA + yB) / 2 + 8, parts('h_{AB}'), z=26, al='r', c='ink')
    S.sy(582 + 14, yB + 62, parts('h_{AC}'), z=26, al='l', c='ink')
    # the ball falls from A to B
    bx, r = 130, 18
    y0, y1 = yA - 4, yB - r - 4
    S.ci(bx, y1, r, f='rgba(240,200,90,.25)', c='#8a6d12', w=2)
    i0 = len(S.items)
    S.ci(bx, y0, r, f='#f2c94c', c='#7a5c00', w=3)
    S.ci(bx - 6, y0 - 6, 5, f='rgba(255,255,255,.55)', c=None)
    kf = [[0, 0, 0], [.1, 0, 0]] + [[.1 + .6 * k / 8, 0, (y1 - y0) * (k / 8) ** 2] for k in range(1, 9)] + [[.88, 0, y1 - y0], [1, 0, y1 - y0]]
    mv_range(S, i0, len(S.items), kf, 5.0)
    S.per = True; S.rest = .86 * 5.0
    return S


# ------------------------------------------------------------------ 4-2 : the elastic spring : compressed, natural length
def coil(S, x1, x2, y, n, amp, c='#2f6f8f', w=4, step=0):
    pts = [(x1, y)]
    N = n * 2
    for k in range(1, N):
        pts.append((x1 + (x2 - x1) * k / N, y + (amp if k % 2 else -amp)))
    pts.append((x2, y))
    return S.pl(pts, c=c, w=w, step=step)


def f_k4_32():
    S = Sc(780, 400, 1.8)
    gy = 262
    wall = '#c9903f'
    xc, xn = 150, 640            # the block's left edge when compressed / at natural length
    bw = 112
    S.pl([(16, 40), (50, 40), (50, gy), (16, gy)], f=wall, c='#8c5f1f', w=3, z=True)
    S.ln(20, gy + 2, 760, gy + 2, c='#9aa3ad', w=3)
    # step 1 : the compressed spring
    coil(S, 50, xc, 142, 7, 28, c='#2f6f8f', w=5, step=1)
    S.pl([(xc, 82), (xc + bw, 82), (xc + bw, gy), (xc, gy)], f='#d9a24a', c='#8c5f1f', w=3, z=True, step=1)
    S.ln(50, 296, xc, 296, c='ink', w=2.8, step=1); S.ln(50, 286, 50, 306, c='ink', w=2.8, step=1); S.ln(xc, 286, xc, 306, c='ink', w=2.8, step=1)
    S.tx(100, 332, 'درێژی پەستێنراو', z=24, step=1)
    # step 2 : the natural length
    S.pl([(xn, 82), (xn + bw, 82), (xn + bw, gy), (xn, gy)], f='rgba(217,162,74,.45)', c='#8c5f1f', w=3, z=True, d=[9, 7], step=2)
    coil(S, xc + bw, xn, 142, 14, 24, c='#6fa6c2', w=3.4, step=2)
    S.ln(xn, 70, xn, 296, c='ink', w=2.4, d=[7, 7], step=2)
    S.dm(xc, 40, xn, 40, c='ink', w=3, h=13, step=2)
    S.tx((xc + xn) / 2, 74, 'دووری پەستێنراو', z=28, c=NV, step=2)
    # step 3 : the natural length of the spring
    S.dm(50, 372, xn, 372, c='ink', w=3, h=13, step=3)
    S.ln(50, 358, 50, 388, c='ink', w=2.4, step=3)
    S.tx(350, 362, 'درێژی بنەڕەتی', z=28, c=NV, step=3)
    return S


# ------------------------------------------------------------------ 4-2 : bungee jump
def f_k4_34():
    S = Sc(780, 600, 1.7)
    top, water = 100, 540
    k = (water - top) / 50.0            # pixels per metre
    y15, y44 = top + 15 * k, top + 44 * k
    bx = 400
    S.pl([(230, top - 22), (620, top - 22), (620, top), (230, top)], f='#0f8f5a', c='#0b6b43', w=3, z=True)
    S.ln(160, top, 160, water, c='ink', w=3); S.ln(146, top, 174, top, c='ink', w=3); S.ln(146, water, 174, water, c='ink', w=3)
    S.sy(146, (top + water) / 2 + 12, parts('50.0 {m}'), z=34, al='r')
    pts = [(210 + i * 5, water + 6 * math.sin(i * .5)) for i in range(0, 86)]
    S.pl(pts, c='#1559b8', w=7)
    S.ln(bx, top, bx, water, c='ink', w=2.2, d=[8, 7])

    def man(y, step, col='#e8590c'):
        S.ci(bx, y - 20, 11, f=col, c='#7a2d05', w=2, step=step)
        S.ln(bx, y - 8, bx, y + 18, c=col, w=9, step=step)
        S.ln(bx - 14, y + 4, bx + 14, y + 4, c=col, w=6, step=step)
        S.ln(bx, y + 18, bx - 9, y + 36, c=col, w=6, step=step); S.ln(bx, y + 18, bx + 9, y + 36, c=col, w=6, step=step)
    man(top - 58, 1)
    # step 2 : the rope is just straight (natural length 15.0 m)
    S.ln(bx, top, bx, y15 - 14, c='#d97706', w=4, step=2)
    S.ci(bx, y15, 12, f='#e8590c', c='#7a2d05', w=2.4, step=2)
    S.ln(bx + 200, top, bx + 200, y15, c='ink', w=2.6, step=2)
    S.ln(bx + 186, top, bx + 214, top, c='ink', w=2.6, step=2); S.ln(bx + 186, y15, bx + 214, y15, c='ink', w=2.6, step=2)
    S.tx(bx + 180, (top + y15) / 2 - 16, 'درێژی بنەڕەتی', z=26, al='r', c=NV, step=2)
    S.sy(bx + 180, (top + y15) / 2 + 22, parts('= 15.0 {m}'), z=30, al='r', step=2)
    # step 3 : the lowest point
    S.ln(bx, y15 + 12, bx, y44 - 12, c=RD, w=5, step=3)
    S.ci(bx, y44, 12, f='#e8590c', c='#7a2d05', w=2.4, step=3)
    S.ar(bx - 40, y15 + 4, bx - 40, y44 - 4, c='#111', w=3.4, h=14, step=3); S.ar(bx - 40, y44 - 4, bx - 40, y15 + 4, c='#111', w=3.4, h=14, step=3)
    S.sy(bx - 56, (y15 + y44) / 2 + 12, parts('x'), z=38, al='r', step=3)
    S.ar(bx - 40, water - 4, bx - 40, y44 + 4, c='#111', w=3.4, h=14, step=3); S.ar(bx - 40, y44 + 4, bx - 40, water - 4, c='#111', w=3.4, h=14, step=3)
    S.sy(bx - 56, (y44 + water) / 2 + 12, parts('h'), z=38, al='r', step=3)
    S.ln(bx + 290, top, bx + 290, y44, c='ink', w=2.6, step=3)
    S.ln(bx + 276, top, bx + 304, top, c='ink', w=2.6, step=3); S.ln(bx + 276, y44, bx + 304, y44, c='ink', w=2.6, step=3)
    S.tx(bx + 270, (top + y44) / 2 - 16, 'درێژی دوای ڕاکێشان', z=26, al='r', c=NV, step=3)
    S.sy(bx + 270, (top + y44) / 2 + 22, parts('= 44.0 {m}'), z=30, al='r', step=3)
    return S


# ------------------------------------------------------------------ 4-3 : the kinds of energy (a tree)
def f_k4_42():
    S = Sc(740, 450, 1.5)

    def bx(x, y, w, txt, f, c, step, sym=None):
        S.pl(rect(x, y, w, 52), f=f, c=c, w=3, z=True, step=step)
        if sym:
            S.tx(x + 26, y + 13, txt, z=30, c='#16212b', step=step)
            S.sy(x - w / 2 + 16, y + 12, parts(sym), z=28, al='l', c=NVD, step=step)
        else:
            S.tx(x, y + 13, txt, z=30, c='#16212b', step=step)

    def link(x1, y1, x2, y2, step):
        S.ln(x1, y1 + 26, x2, y2 - 26, c='ink', w=3, step=step)
    bx(330, 40, 210, 'وزە', '#fdf3c4', '#8a7a2a', 1)
    link(330, 40, 110, 140, 2); link(330, 40, 400, 140, 2)
    bx(110, 140, 190, 'نامیکانیکی', '#cdeefe', '#3b7aa3', 2)
    bx(400, 140, 190, 'میکانیکی', '#cdeefe', '#3b7aa3', 2)
    link(400, 140, 270, 245, 3); link(400, 140, 520, 245, 3)
    bx(270, 245, 160, 'جووڵە', '#cbd0ea', '#5a64a0', 3)
    bx(520, 245, 160, 'ماتە', '#cbd0ea', '#5a64a0', 3)
    link(520, 245, 390, 350, 4); link(520, 245, 610, 350, 4)
    bx(390, 350, 170, 'جیڕی', '#c9ece1', '#3c8f78', 4, sym='PE_e')
    bx(610, 350, 210, 'کێشکردن', '#c9ece1', '#3c8f78', 4, sym='PE_g')
    return S


# ------------------------------------------------------------------ 4-3 : a block pushed along a surface : the energy goes in every direction
def f_k4_49b():
    S = Sc(460, 356, 1.4)
    gy = 188
    S.ln(10, gy, 450, gy, c='#14213d', w=6)
    S.pl(rect(235, gy - 15, 160, 30), f='#f4e4b0', c='#b8a05a', w=2.4, z=True)
    S.ar(78, gy - 38, 258, gy - 38, c='ink', w=3.6, h=15)
    S.sy(88, gy - 52, parts('d'), z=34, al='l', c='ink')
    for (sx, sy_, ex, ey) in ((172, gy - 28, 70, 36), (298, gy - 28, 400, 36), (172, gy + 4, 70, 296), (298, gy + 4, 400, 296)):
        dx, dy = (ex - sx) * .24, (ey - sy_) * .24
        S.ar(sx, sy_, ex, ey, c='#e5483a', w=7, h=24, mv={'dx': dx, 'dy': dy, 'T': 3.2, 'm': 'hold', 'f': .75})
    S.tx(230, 336, '(ب)', z=30)
    return S


FIGS = {}
FIGS['k4-02'] = f_k4_02
FIGS['k4-08'] = f_k4_08
FIGS['k4-22'] = lambda: [(f_k4_22(), '4-4', 'ئەو ئیشەی کە هێزێکی نەگۆڕ لەسەر تەنێك بەڕێی دەکات یەکسانە بە سەرئەنجامی لێکدانی بارستایی تەنەکە و تاودانەکەی ولادانەکەی.')]
FIGS['k4-25'] = f_k4_25
FIGS['k4-31'] = lambda: [(f_k4_31(), '7-4', 'ئەگەر خاڵی {B} ئاستی سفری بێت، ئەوا هەموو ماتە وزەکە دەگۆڕێت بۆ جووڵە وزە لە کاتی کەوتنە خوارەوەی گۆیەکە لە {A} بۆ {B} . بەڵام ئەگەر خاڵی {C} ئاستی سفری بێت، ئەوا تەنها بەشێك لە هەموو ماتە وزەکە دەگۆڕێت بۆ جووڵەوزە لە کاتی کەوتنە خوارەوەی گۆیەکە لە {A} بۆ {B} .')]
FIGS['k4-32'] = f_k4_32
FIGS['k4-34'] = f_k4_34
FIGS['k4-42'] = f_k4_42
