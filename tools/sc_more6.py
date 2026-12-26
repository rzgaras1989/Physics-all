"""figures of section 7 that remain: the colour of a leaf (absorption / reflection) and polarised / unpolarised light in a tube"""
import math
from scene_lib import Sc, norm, sub, add, mul

RED = '#d11524'
CAN = [('R', '#d11524'), ('O', '#ee8a2a'), ('Y', '#e8c800'), ('G', '#1fa35a'), ('B', '#1b5fc4'), ('V', '#8a2fa6')]


def spline(pts, closed=False, sharp=(), n=8):
    """a smooth curve through pts (Catmull-Rom); the points whose index is in `sharp` stay corners"""
    N = len(pts)
    out = []
    if closed:
        cuts = sorted(sharp) or [0]
        order = []
        for a, b in zip(cuts, cuts[1:] + [cuts[0] + N]):
            order.append([pts[i % N] for i in range(a, b + 1)])
    else:
        order = [pts]
    for seg in order:
        P = [seg[0]] + seg + [seg[-1]]
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            for k in range(n):
                t = k / n
                t2, t3 = t * t, t * t * t
                out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(seg[-1] if not closed else out[0])
    return out


def leaf_pts():
    right = [(0, -118), (16, -78), (30, -42), (46, -28), (80, -30), (114, -6), (94, 16), (62, 24), (72, 52), (62, 86), (32, 96), (0, 106)]
    left = [(-x, y) for x, y in reversed(right[1:-1])]
    return right + left


def draw_leaf(S, cx, cy, k=1.0):
    P = leaf_pts()
    n = len(P)
    sp = sorted({0, 3, 5, 7, 11, n - 7, n - 5, n - 3})
    C = spline(P, True, sp, 8)
    pts = [(cx + x * k, cy + y * k) for x, y in C]
    S.pl([(cx + x * k, cy + y * k) for x, y in [(0, 100), (-14, 130), (-34, 150)]], c='#7b4a26', w=7 * k)
    S.pl(pts, f='#2e9a4d', c='#1b6a36', w=3.6, z=True)
    # veins
    veins = [[(0, 104), (0, -104)],
             [(0, 40), (50, 10), (104, -4)], [(0, 40), (-50, 10), (-104, -4)],
             [(0, 8), (22, -20), (40, -52)], [(0, 8), (-22, -20), (-40, -52)],
             [(0, 62), (34, 60), (56, 78)], [(0, 62), (-34, 60), (-56, 78)]]
    for v in veins:
        S.pl([(cx + x * k, cy + y * k) for x, y in spline(v, False, (), 6)], c='#9ad9a6', w=3.2 if v is veins[0] else 2.2)


def ell_pts(cx, cy, rx, ry, a0=0, a1=360, n=72):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def leaf_fig(W=700, H=486):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    draw_leaf(S, 112, 214, 1.0)
    LB = (198, 206)                                   # the little circle on the leaf
    S.ci(LB[0], LB[1], 21, f=None, c='#1a9be0', w=3.4)
    ex, ey, rx, ry = 448, 214, 205, 150               # the big circle (the magnified part)
    # the green surface inside the big circle
    yb = 304
    hw = rx * math.sqrt(1 - ((yb - ey) / ry) ** 2)
    a_r = math.degrees(math.atan2((yb - ey) / ry, hw / rx))      # parameter angle of the right end of the surface line
    a_l = 180 - a_r
    top = []
    xl, xr = ex - hw, ex + hw
    for i in range(0, 41):
        x = xl + (xr - xl) * i / 40
        top.append((x, yb + 4 * math.sin(i * .9) + 3 * math.sin(i * .37 + 1)))
    arc = ell_pts(ex, ey, rx, ry, a_l, a_r, 60)
    S.pl(list(reversed(top)) + arc, f='#2fb36b', c=0, z=True)
    S.pl(ell_pts(ex, ey, rx, ry, 0, 360, 96), c='#1a9be0', w=4, z=True)
    # curved arrow from the small circle to the big one
    q0, q1, q2 = (LB[0] + 10, LB[1] - 20), (232, 100), (ex - rx + 10, ey - 74)
    cur = [((1 - t) ** 2 * q0[0] + 2 * (1 - t) * t * q1[0] + t * t * q2[0], (1 - t) ** 2 * q0[1] + 2 * (1 - t) * t * q1[1] + t * t * q2[1]) for t in [i / 24 for i in range(25)]]
    S.pl(cur, c='#1a9be0', w=3.6)
    a = math.atan2(cur[-1][1] - cur[-3][1], cur[-1][0] - cur[-3][0])
    tx, ty = cur[-1]
    S.pl([(tx, ty), (tx - 17 * math.cos(a) + 8 * math.sin(a), ty - 17 * math.sin(a) - 8 * math.cos(a)), (tx - 17 * math.cos(a) - 8 * math.sin(a), ty - 17 * math.sin(a) + 8 * math.cos(a))], f='#1a9be0', c=0, z=True)
    # rays
    def inside(p):
        return ((p[0] - ex) / rx) ** 2 + ((p[1] - ey) / ry) ** 2 <= 1

    def exit_pt(p, d):
        lo, hi = 0.0, 600.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if inside((p[0] + d[0] * mid, p[1] + d[1] * mid)):
                lo = mid
            else:
                hi = mid
        return (p[0] + d[0] * lo, p[1] + d[1] * lo)
    s2 = math.sqrt(.5)
    xs = [ex - 90 + 38 * i for i in range(6)]
    for k, (nm, c) in enumerate(CAN):
        hit = (xs[k], yb + 1)
        st = exit_pt(hit, (s2, -s2))
        S.ray([st, hit], 1, c, 4.2, e=True, a=.02 * k, b=.62 + .02 * k)
        lab = (st[0] + 17, st[1] - 14)
        S.tx(lab[0] + 2, lab[1] + 8, nm, 30, f='n', c=('#c9a300' if nm == 'Y' else c), step=1, a=.1, b=.5)
        if nm == 'G':
            en = exit_pt(hit, (-s2, -s2))
            S.ray([hit, en], 2, c, 4.2, e=True, a=.05, b=.9)
        else:
            S.ci(hit[0], hit[1], 10, f=c, c=0, step=2, a=.02, b=.4)
    S.tx(W - 12, 38, 'ڕووناکی سپی', 28, al='r', step=1, a=.02, b=.4)
    S.tx(W - 12, H - 92, 'گەڵاکە هەموو ڕەنگەکان هەڵدەمژێت', 27, al='r', step=2, a=.1, b=.5)
    S.tx(W - 12, H - 56, 'جگە لە سەوز، کە دەیداتەوە', 27, al='r', c='#1a8f4a', step=2, a=.3, b=.8)
    S.tx(W - 12, H - 20, 'بۆیە گەڵاکە بە سەوز دەردەکەوێت', 27, al='r', c='#1a8f4a', step=2, a=.4, b=.9)
    return S.to_dict()


# --------------------------------------------------------------------------- polarised / unpolarised light in a tube
VX, VY = .55, .30                       # the screen direction of the horizontal axis of the cross-section


def tube(S, cx, cy, R, xl, step=0):
    """a tube seen obliquely: the end face (right) is an ellipse, the beam runs from the left to the face"""
    def E(t, x0):
        return (x0 + R * math.sin(t) * VX, cy + R * (-math.cos(t) + math.sin(t) * VY))
    tt = -math.atan(VY)                      # parameter of the topmost point, tt + pi is the lowest one
    tb = tt + math.pi
    n = 40
    left = [E(tb + (tt + 2 * math.pi - tb) * i / n, xl) for i in range(n + 1)]            # left end, from the bottom to the top (through the left side)
    face_l = [E(tt + 2 * math.pi - (tt + 2 * math.pi - tb) * i / n, cx) for i in range(n + 1)]   # left half of the face, from the top to the bottom
    S.pl(left + face_l, f='rgba(255,208,90,.14)', c=0, z=True, step=step)
    S.pl(left, c='#8a6d1f', w=3.4, step=step)
    S.pl([left[-1], face_l[0]], c='#8a6d1f', w=3.4, step=step)
    S.pl([left[0], face_l[-1]], c='#8a6d1f', w=3.4, step=step)
    S.pl([E(2 * math.pi * i / 100, cx) for i in range(101)], f='rgba(255,208,90,.5)', c='#8a6d1f', w=3.6, z=True, step=step)


def tube_fig(W=720, H=760):
    S = Sc(W, H)
    S.per = 1
    S.rest = 0
    R = 84
    cx = 560
    # legend
    S.tx(W - 12, 30, 'بواری کارەبایی لەراوە', 27, al='r', c='#1e6fd9')
    S.tx(W - 12, 66, 'بواری موگناتیسی لەراوە', 27, al='r', c='#1f9a55')
    S.tx(W - 12, 102, 'ئاڕاستەی بڵاوبوونەوەی شەپۆل', 27, al='r', c=RED)
    for ti, (cy, ths, title, star) in enumerate([(290, [24, 72, 132], 'گورزەیەک ڕووناکی جەمسەر نەگیراو', True),
                                                 (596, [0, 0, 0], 'گورزەیەک ڕووناکی جەمسەرگیراو', False)]):
        xl = 44
        S.tx(300, cy - R - 38, title, 27)
        tube(S, cx, cy, R, xl)
        for k, th in enumerate(ths):
            yy = cy + (k - 1) * 52
            S.add('ew', 0, x0=xl + 22, x1=cx - 70, y=yy, lam=66, Ae=30, Ab=25, sp=84, th=th, vx=VX, vy=VY, sh=k * 71, ph=k * .37, fl=5)
        # the end face: the directions in which E oscillates
        ang = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330] if star else [0, 180]
        r = R * .8
        for a in ang:
            t = math.radians(a)
            dx = math.sin(t) * VX * r
            dy = (-math.cos(t) + math.sin(t) * VY) * r
            S.ar(cx + dx * .16, cy + dy * .16, cx + dx, cy + dy, RED, 2.8, h=9)
        S.dot(cx, cy, RED, 6.5)
    S.tx(W - 12, 290 + R + 46, 'ئاڕاستەکانی لەرینی بواری کارەبایی لە ڕووی گورزەکەدا', 24, al='r')
    S.tx(W - 12, 596 + R + 46, 'بواری کارەبایی تەنها لە یەک ئاستدا دەلەرێتەوە', 24, al='r')
    return S.to_dict()


# --------------------------------------------------------------------------- Huygens: a circular wave front (exercise 4 of chapter 5)
def huygens_circ_fig(W=540, H=450):
    S = Sc(W, H)
    cx, cy, rA, rw = 190, 262, 108, 68
    rB = rA + rw
    # what the book draws
    S.ci(cx, cy, rA, f=None, c=RED, w=3.6)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        S.ar(cx + math.cos(a) * 12, cy + math.sin(a) * 12, cx + math.cos(a) * (rA - 6), cy + math.sin(a) * (rA - 6), RED, 3.6, h=15)
    S.dot(cx, cy, RED, 10)
    S.tx(12, 40, 'سەرچاوە', 28, al='l')
    S.ln(70, 54, cx - 6, cy - 12, 'ink', 2)
    S.tx(cx + 112, cy - 92, 'A', 30, f='m', hl=1)
    # step 1: points of the wave front A become new sources
    n = 16
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        px, py = cx + rA * math.cos(a), cy + rA * math.sin(a)
        pts.append((px, py, math.degrees(a)))
        S.dot(px, py, '#1a6fd0', 6.5, step=1, a=.02, b=.5)
    # step 2: every point sends a small wavelet
    for px, py, ad in pts:
        S.arc(px, py, rw, ad - 78, ad + 78, '#e8912d', 3, step=2, a=.02, b=.55)
    # step 3: the new wave front is the envelope
    S.ci(cx, cy, rB, f=None, c='#1a6fd0', w=4.2, d=[10, 7], step=3, a=.02, b=.6)
    S.tx(cx + 118, cy - 160, 'B', 30, f='m', c='#1a6fd0', step=3, a=.2, b=.7)
    S.tx(W - 10, 40, 'شوێنی بەرەی شەپۆلی نوێ', 28, al='r', c='#1a6fd0', step=3, a=.1, b=.6)
    S.ln(W - 150, 54, cx + rB * math.cos(math.radians(-48)) + 2, cy + rB * math.sin(math.radians(-48)) - 2, '#1a6fd0', 2, step=3, a=.1, b=.6)
    return S.to_dict()


# --------------------------------------------------------------------------- two plane mirrors at 90 degrees (exercise 25 of chapter 5)
def two_mirror_angle_fig(W=540, H=470):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    yA, xB = 372, 452
    S.pm(40, yA, xB + 6, yA, back=1)
    S.pm(xB, 40, xB, yA + 6, back=-1)
    S.tx(250, yA + 44, 'ئاوێنە A', 29)
    S.tx(W - 8, 30, 'ئاوێنە B', 29, al='r')
    s35, c35 = math.sin(math.radians(35)), math.cos(math.radians(35))
    P = (290, yA)
    Q = (xB, yA - (xB - P[0]) * c35 / s35)
    S_ = (P[0] - 300 * s35, P[1] - 300 * c35)
    E_ = (Q[0] - 112 * s35, Q[1] - 112 * c35)
    # step 1: the incident ray and the normal of A
    S.ln(P[0], P[1], P[0], P[1] - 150, 'ink', 2.4, d=[8, 6], step=1, a=.02, b=.3)
    S.ray([S_, P], 1, RED, 4.2, e=True, a=.02, b=.8)
    S.arc(P[0], P[1], 70, -125, -90, 'ink', 2.6, step=1, a=.5, b=.9)
    S.tx(P[0] - 34, P[1] - 106, '35°', 26, f='n', step=1, a=.5, b=.9)
    # step 2: reflection at A, towards B
    S.ray([P, Q], 2, '#168a4a', 4.4, e=True, a=.02, b=.8)
    S.arc(P[0], P[1], 70, -90, -55, 'ink', 2.6, step=2, a=.5, b=.9)
    S.tx(P[0] + 36, P[1] - 106, '35°', 26, f='n', step=2, a=.5, b=.9)
    # step 3: normal of B and the last ray
    S.ln(Q[0], Q[1], Q[0] - 150, Q[1], 'ink', 2.4, d=[8, 6], step=3, a=.02, b=.3)
    S.ray([Q, E_], 3, '#168a4a', 4.4, e=True, a=.02, b=.8)
    S.arc(Q[0], Q[1], 66, 125, 180, 'ink', 2.6, step=3, a=.5, b=.9)
    S.arc(Q[0], Q[1], 66, 180, 235, 'ink', 2.6, step=3, a=.5, b=.9)
    S.tx(Q[0] - 104, Q[1] + 52, '55°', 26, f='n', step=3, a=.5, b=.9)
    S.tx(Q[0] - 104, Q[1] - 34, '55°', 26, f='n', step=3, a=.5, b=.9)
    S.tx(W - 12, H - 14, 'تیشکی دەرچوو هاوتەریبە لەگەڵ تیشکی لێدەر', 25, al='r', c='#168a4a', step=4, a=.1, b=.6)
    return S.to_dict()


# --------------------------------------------------------------------------- the two kinds of lens with parallel rays
def lens_pair_fig(W=760, H=336):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    Ay = 148
    ORG = '#e0901a'
    hs = [-64, -32, 0, 32, 64]
    for kd, Lx, st in (('v', 190, 1), ('c', 570, 2)):
        S.ln(Lx - 176, Ay, Lx + 176, Ay, '#8899aa', 2)
        S.ls(Lx, Ay - 104, Ay + 104, kd=kd, t=16 if kd == 'v' else 18)
        f = 122 if kd == 'v' else 112
        for h in hs:
            y = Ay + h
            if kd == 'v':
                s = -h / f
                far = Lx + 176
                S.ray([(Lx - 172, y), (Lx, y), (far, y + s * (far - Lx))], st, ORG, 4, a=.02, b=.85, na=1)
            else:
                s = h / f
                far = Lx + 160
                S.ray([(Lx - 172, y), (Lx, y), (far, y + s * (far - Lx))], st, ORG, 4, a=.02, b=.85, na=1)
                S.ray([(Lx, y), (Lx - f, Ay)], st, ORG, 2.6, d=[7, 6], a=.5, b=.95)
        if kd == 'v':
            S.dot(Lx + f, Ay, 'ink', 6.5, step=st, a=.6, b=.9)
            S.dot(Lx - f, Ay, 'ink', 6.5)
            S.sy(Lx + f, Ay + 38, [('F',)], 28, hl=1)
            S.sy(Lx - f, Ay + 38, [('F',)], 28, hl=1)
        else:
            S.dot(Lx - f, Ay, 'ink', 6.5, step=st, a=.6, b=.9)
            S.sy(Lx - f, Ay + 38, [('F',)], 28, hl=1, step=st, a=.6, b=.9)
    S.tx(190, H - 20, '(أ) هاوێنکۆ', 28)
    S.tx(570, H - 20, '(ب) هاوێن پەرت', 28)
    return S.to_dict()
