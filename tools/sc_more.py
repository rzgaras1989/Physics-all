"""more figures drawn as data: waves, light, prisms, mirage, slab ... (see scene_lib / assets/js/scene.js)"""
import math
from scene_lib import Sc, norm, sub, add, mul

BR = {'ray': '#d11524', 'vio': '#7c3aed', 'blue': '#1d4ed8'}


def wrap_ls(lines, W, t, k=.5):
    """wrap the caption lines to the width of the figure (about)"""
    cap = max(12, int((W - 50) / (k * t)))
    out = []
    for ln in lines:
        words, cur = ln.split(), ''
        for w in words:
            if cur and len(cur) + 1 + len(w) > cap:
                out.append(cur)
                cur = w
            else:
                cur = (cur + ' ' + w).strip()
        if cur:
            out.append(cur)
    return out


def _capH(lines, t=22, lh=32):
    return 70 + lh * len(lines)


def _cmr(pts, n=14):
    """Catmull-Rom smoothing of a poly-line"""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


# --------------------------------------------------------------------------- the wave y(x): wavelength and period
def wave_fig(W=520, H=400, cap=None):
    lines = wrap_ls(cap[1], W, 22) if cap else []
    S = Sc(W, H + (_capH(lines) if cap else 0))
    Ay, lam, A = 215, 180.0, 92.0
    x0 = 44
    S.ar(x0, Ay + 150, x0, 20, 'ink', 4, h=20)
    S.ar(x0 - 14, Ay, W - 14, Ay, 'ink', 4, h=20)
    pts = [(x0 + x, Ay + A * math.sin(2 * math.pi * x / lam)) for x in range(0, int(2.3 * lam) + 1, 4)]
    S.ray(pts, 1, 'ray', 4.6, na=True, a=0, b=.9)
    c1, c2 = x0 + .75 * lam, x0 + 1.75 * lam
    ya = Ay - A - 46
    S.ln(c1, ya + 6, c1, Ay - A - 6, 'guide', 2, d=[5, 5], step=2)
    S.ln(c2, ya + 6, c2, Ay - A - 6, 'guide', 2, d=[5, 5], step=2)
    S.dm(c1, ya, c2, ya, 'ink', 3, step=2)
    S.sy((c1 + c2) / 2, ya - 14, [('λ',), (' (m)',)], 29, step=2)
    S.sy((c1 + c2) / 2, ya + 38, [('T',), (' (s)',)], 29, step=2)
    if cap:
        S.cap(W / 2, H + 26, cap[0], lines, z=28, t=22, lh=32)
    return S.to_dict()


# --------------------------------------------------------------------------- an electromagnetic wave (E and B fields travelling)
def em_fig(W=700, H=430):
    S = Sc(W, H)
    S.per = 1
    S.rest = 0
    S.add('emw', 0, x0=70, x1=560, y=250, lam=300, Ae=84, Ab=70, sp=70, fl=24, ce='#d99a06', cb='#1e88e5')
    S.tx(W - 14, 36, 'بواری موگناتیسی لەراوە', 28, al='r', c='#1e88e5')
    S.tx(14, 40, 'بواری کارەبایی لەراوە', 28, al='l', c='#b78305')
    S.tx(W - 14, H - 22, 'ئاراستەی بڵاوبوونەوەی شەپۆلەکە', 28, al='r')
    return S.to_dict()


# --------------------------------------------------------------------------- Huygens: a wave front as many point sources
def huygens_fig(W=520, H=590, cap=None):
    lines = wrap_ls(cap[1], W, 22) if cap else []
    S = Sc(W, H + (_capH(lines) if cap else 0))
    x0, r = 90, 150
    S.ln(x0, 40, x0, 500, 'ink', 4)
    ys = [110, 190, 270, 350, 430]
    for y in ys:
        S.dot(x0, y, '#1d6fb8', 6.5)
    for k, y in enumerate(ys):
        S.ray([(x0, y), (x0 + r - 14, y)], 1, 'rayb', 4, e=True, a=0, b=.7)
    for k, y in enumerate(ys):
        S.arc(x0, y, r, -36, 36, '#b3121f', 3.4, step=2)
    S.ln(x0 + r, 40, x0 + r, 500, 'ink', 4, step=3)
    S.tx(x0 + 4, 546, 'بەرەی شەپۆلی سەرەتایی', 26, al='l')
    S.tx(x0 + r + 18, 62, 'لێکەوت', 26, al='l', step=3)
    S.tx(x0 + r + 18, 100, '(بەرەی شەپۆلی تازە)', 26, al='l', step=3)
    if cap:
        S.cap(W / 2, H + 26, cap[0], lines, z=28, t=22, lh=32)
    return S.to_dict()


# --------------------------------------------------------------------------- the inverse-square law of light
def invsq_fig(W=700, H=500):
    S = Sc(W, H)
    sx, sy = 30, 190
    xs = [120, 250, 380]
    hs = [24, 48, 72]                         # half heights of the squares at 1, 2, 3 m
    dx, dy = 30, 20                           # the screens are drawn a little oblique
    S.ci(sx, sy, 28, f='rgba(255,224,60,.35)', c=0)
    S.ci(sx, sy, 12, f='#ffd21f', c='#e0a800')
    for k, (x, h) in enumerate(zip(xs, hs), 1):
        S.pl([(sx, sy), (x, sy - h), (x, sy + h)], f='rgba(255,214,40,.20)', c=None, z=True, step=k)
        S.ln(sx, sy, x, sy - h, '#e0a800', 2.4, step=k)
        S.ln(sx, sy, x, sy + h, '#e0a800', 2.4, step=k)
        S.pl([(x, sy - h), (x, sy + h), (x + dx, sy + h - dy), (x + dx, sy - h - dy)], f='rgba(255,232,120,.60)', c='#b38600', w=2.6, z=True, step=k)
        for i in range(1, k):                 # the grid on the screen: k x k squares
            yy = sy - h + 2 * h * i / k
            S.ln(x, yy, x + dx, yy - dy, '#8a6a00', 2, d=[7, 5], step=k)
            S.ln(x + dx * i / k, sy - h - dy * i / k, x + dx * i / k, sy + h - dy * i / k, '#8a6a00', 2, d=[7, 5], step=k)
        S.sy(x + dx / 2, 310, [(str(k) + ' m',)], 30, step=k)
        S.sy(x + dx / 2, 388, [(str(k * k),)], 34, step=k)
        S.sy(x + dx / 2, 450, [(('1/' + str(k * k)) if k > 1 else '1',)], 34, step=k, c='#b38600')
    S.tx(W - 14, 388, 'ڕووبەر', 28, al='r', c='guide')
    S.tx(W - 14, 450, 'ڕووناکی بۆ هەر یەکە', 26, al='r', c='guide')
    return S.to_dict()


# --------------------------------------------------------------------------- light going from water to air at growing angles
def tir_water_fig(W=520, H=480):
    n1, n2 = 1.33, 1.0
    thc = math.degrees(math.asin(n2 / n1))
    angs = [round(thc * .55), round(thc * .8), thc, thc + 10]
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    Hs = H * .40
    O = (W / 2 + 30, Hs)
    S.sl(0, Hs, W, H - Hs, 'water')
    S.ln(O[0], 20, O[0], H - 18, 'guide', 2.4, d=[9, 7])
    S.tx(O[0] + 14, 36, 'ستوون', 24, al='l', c='guide')
    S.tx(14, Hs - 14, 'هەوا', 26, al='l')
    S.tx(14, Hs + 38, 'ئاو', 26, al='l')
    L = 300
    for k, th in enumerate(angs, 1):
        din = (-math.sin(math.radians(th)), math.cos(math.radians(th)))
        A = (O[0] + din[0] * L, O[1] + din[1] * L)
        R = (O[0] - din[0] * L, O[1] + din[1] * L)
        crit = abs(th - thc) < 1e-6
        S.ray([A, O], k, 'ray', 3.9, b=.9)
        s = n1 * math.sin(math.radians(th)) / n2
        if s < 1 - 1e-9:
            tt = math.degrees(math.asin(s))
            T_ = (O[0] + math.sin(math.radians(tt)) * 260, O[1] - math.cos(math.radians(tt)) * 260)
            S.ray([O, T_], k, 'ray', 3.9, b=.9)
            S.ray([O, R], k, 'ray', 2.0, b=.9, a=.1)
        elif crit:
            S.ray([O, (O[0] + 260, O[1])], k, 'ray', 3.9, b=.9)
        else:
            S.ray([O, R], k, 'ray', 3.9, b=.9)
    th = thc
    S.arc(O[0], O[1], 120, 90, 90 + th, 'ink', 2.8, step=3, a=.7, b=1)
    S.sy(O[0] - 108, O[1] + 150, [('θ', 'c')], 30, step=3, a=.7, b=1)
    return S.to_dict()


# --------------------------------------------------------------------------- a mirage
def _palm(S, x, ytop, ybot, pale=False, step=0, inv=False):
    cl = '#c9d9c2' if pale else '#2f7d32'
    ct = '#cdbb9f' if pale else '#8a5a2b'
    S.ln(x, ytop, x, ybot, ct, 9, step=step)
    sg = -1 if inv else 1
    for dx, dy in ((-52, 16), (-34, -8), (0, -20), (34, -8), (52, 16), (-40, 36), (40, 36)):
        S.pl([(x, ytop), (x + dx * .6, ytop + sg * (dy - 12) * .9), (x + dx, ytop + sg * dy)], f=None, c=cl, w=7, step=step)


def mirage_fig(W=720, H=560):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    top, gy = 70, 300
    S.pl([(70, 120), (640, 120), (640, gy), (70, gy)], f='#f6e7b8', c=None, z=True)
    S.ln(70, gy, 640, gy, 'ink', 3)
    _palm(S, 70, top, gy)
    S.ey(676, top, 1.1)
    # A: straight
    S.ray([(78, top), (636, top)], 1, 'ray', 4, a=0, b=.8)
    S.tx(350, top - 18, 'A', 36, f='m', c='ink', step=1)
    # B: bent in the hot air
    pts = _cmr([(78, top + 4), (200, 172), (300, 258), (344, 283), (388, 258), (488, 170), (636, top + 4)], 14)
    S.ray(pts, 2, 'ray', 4, a=0, b=.8)
    S.tx(344, 338, 'B', 36, f='m', c='ink', step=2)
    # the virtual image: the last stretch of B extended back
    m = (170 - (top + 4)) / (488 - 636)
    xe = 78
    ye = (top + 4) + (xe - 636) * m
    S.ray([(636, top + 4), (xe, ye)], 3, 'ray', 3.2, d=[10, 8], na=True, a=0, b=.8)
    _palm(S, 70, gy + (gy - top) * .88 + 0, gy + 8, pale=True, step=3, inv=True)
    return S.to_dict()


# --------------------------------------------------------------------------- a prism splits white light
def _refract(d, nrm, n1, n2):
    c = -(d[0] * nrm[0] + d[1] * nrm[1])
    r = n1 / n2
    k = 1 - r * r * (1 - c * c)
    if k < 0:
        return None
    t = r * c - math.sqrt(k)
    return norm((r * d[0] + t * nrm[0], r * d[1] + t * nrm[1]))


def _hit(p, d, a, b):
    """intersection of the half line p + t d with the segment a-b"""
    ex, ey = b[0] - a[0], b[1] - a[1]
    den = d[0] * ey - d[1] * ex
    if abs(den) < 1e-9:
        return None
    t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / den
    return (p[0] + d[0] * t, p[1] + d[1] * t)


def prism_fig(W=560, H=360, cap=None, nr=1.50, nv=1.56):
    lines = wrap_ls(cap[1], W, 22) if cap else []
    S = Sc(W, H + (_capH(lines) if cap else 0))
    S.clip = (4, 4, W - 4, H - 4)
    A, B, C = (260, 40), (110, 300), (410, 300)
    S.pl([A, B, C], f='rgba(150,200,240,.38)', c='#2a5d93', w=3.2, z=True)
    a0 = math.radians(17)
    d0 = (math.cos(a0), -math.sin(a0))
    # entry point on the left face AB (the ray comes from below on the left)
    P = (A[0] + (B[0] - A[0]) * .5, A[1] + (B[1] - A[1]) * .5)
    nL = norm((B[1] - A[1], -(B[0] - A[0])))            # a normal of AB
    if nL[0] > 0:
        nL = (-nL[0], -nL[1])                           # pointing outwards (left)
    nR = norm((C[1] - A[1], -(C[0] - A[0])))
    if nR[0] < 0:
        nR = (-nR[0], -nR[1])                           # AC outwards (right)
    S.ray([(P[0] - d0[0] * 190, P[1] - d0[1] * 190), P], 1, 'ink', 4.2, b=.9)
    S.ln(P[0], P[1], P[0] + d0[0] * 330, P[1] + d0[1] * 330, 'ray', 2.6, d=[9, 7], step=2, a=.3, b=1)
    out = {}
    for nm, n, col in (('r', nr, 'ray'), ('v', nv, '#2f6fe0')):
        d1 = _refract(d0, nL, 1.0, n)
        Q = _hit(P, d1, A, C)
        d2 = _refract(d1, (-nR[0], -nR[1]), n, 1.0)
        S.ray([P, Q, (Q[0] + d2[0] * 260, Q[1] + d2[1] * 260)], 2, col, 3.8, b=.9)
        out[nm] = (Q, d2)
    S.tx(24, H - 40, 'ڕووناکی سپی', 25, al='l')
    ends = {k: (v[0][0] + v[1][0] * 260, v[0][1] + v[1][1] * 260) for k, v in out.items()}
    S.tx(W - 14, ends['r'][1] - 22, 'سور', 25, al='r', c='ray', step=2)
    S.tx(W - 14, ends['v'][1] + 36, 'شین', 25, al='r', c='#2f6fe0', step=2)
    if cap:
        S.cap(W / 2, H + 26, cap[0], lines, z=28, t=22, lh=32)
    return S.to_dict()


# --------------------------------------------------------------------------- the prism of a problem (angles 30 and 60)
def prism_problem_fig(W=520, H=520):
    S = Sc(W, H)
    A, B, C = (290, 80), (60, 480), (520 - 30, 480)
    B, C = (50, 470), (470, 470)
    A = ((B[0] + C[0]) / 2, 470 - (C[0] - B[0]) * math.sqrt(3) / 2)
    S.pl([A, B, C], f='rgba(150,200,240,.38)', c='ink', w=3.6, z=True)
    # the ray falls vertically on the left face
    t = .45
    P = (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
    S.ray([(P[0], 14), P], 1, 'ray', 4.4, b=.9)
    # the normal of the face (dashed), through P
    nrm = norm((-(C[1] - A[1]), (C[0] - A[0])))        # direction ~ perpendicular to AC; not used
    fa = norm((B[0] - A[0], B[1] - A[1]))
    nf = (-fa[1], fa[0])                               # perpendicular to AB
    if nf[0] > 0:
        nf = (-nf[0], -nf[1])
    S.ln(P[0] + nf[0] * 120, P[1] + nf[1] * 120, P[0] - nf[0] * 190, P[1] - nf[1] * 190, 'ink', 3, d=[14, 10])
    # arc between the ray (up) and the normal (up-left)
    a_n = math.degrees(math.atan2(nf[1], nf[0]))
    S.arc(P[0], P[1], 88, a_n % 360, 270, 'ink', 2.8, step=1, a=.7, b=1)
    S.sy(P[0] - 78, P[1] - 62, [('30°',)], 34, step=1, a=.7, b=1)
    S.sy(A[0], A[1] + 78, [('60°',)], 32)
    S.sy(B[0] + 62, B[1] - 22, [('60°',)], 32)
    S.sy(C[0] - 62, C[1] - 22, [('60°',)], 32)
    S.arc(A[0], A[1], 52, 120, 60, 'ink', 2.6) if False else None
    return S.to_dict()


# --------------------------------------------------------------------------- dispersion by a converging lens (red and violet focus differently)
def lens_disp_fig(W=560, H=340, cap=None):
    lines = wrap_ls(cap[1], W, 22) if cap else []
    S = Sc(W, H + (_capH(lines) if cap else 0))
    S.clip = (4, 4, W - 4, H - 4)
    Ay, Lx = 170, 130
    S.ln(16, Ay, W - 16, Ay, 'axis', 2.4)
    S.ls(Lx, Ay - 130, Ay + 130, kd='v', t=14)
    fr, fv = 250, 190
    FR, FV = (Lx + fr, Ay), (Lx + fv, Ay)
    for h in (-96, 96):
        y = Ay + h
        S.ray([(20, y), (Lx, y)], 1, 'ink', 3, b=.6)
        for c, F in (('ray', FR), ('#3b2fc4', FV)):
            d = norm(sub(F, (Lx, y)))
            end = (Lx + (W - 30 - Lx), y + d[1] / d[0] * (W - 30 - Lx))
            S.ray([(Lx, y), end], 2, c, 3.2, a=.0, b=.9)
    S.ray([(20, Ay), (W - 20, Ay)], 1, 'ray', 3, b=.6)
    S.dot(FR[0], FR[1], 'ray', 6, step=2)
    S.dot(FV[0], FV[1], '#3b2fc4', 6, step=2)
    S.sy(FR[0] + 30, Ay + 40, [('F', 'R')], 27, step=2, c='ray', hl=1)
    S.sy(FV[0] - 36, Ay + 40, [('F', 'V')], 27, step=2, c='#3b2fc4', hl=1)
    S.tx(W - 14, 66, 'سور', 24, al='r', c='ray', step=2)
    S.tx(W - 14, 112, 'وەنەوشەیی', 24, al='r', c='#3b2fc4', step=2)
    S.tx(W - 14, H - 44, 'سور', 24, al='r', c='ray', step=2)
    S.tx(W - 14, H - 12, 'وەنەوشەیی', 24, al='r', c='#3b2fc4', step=2)
    if cap:
        S.cap(W / 2, H + 26, cap[0], lines, z=28, t=22, lh=32)
    return S.to_dict()


# --------------------------------------------------------------------------- light in a thin glass slab (n = 1.48)
def slab_fig(W=660, H=300, n=1.48, ang=20.0):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    x0, x1, yt, yb = 150, 520, 128, 206
    S.pl([(x0 + 30, yb), (x0 + 30, yb + 26), (x0 + 66, yb + 26), (x0 + 66, yb)], f='#dfe3f3', c=None, z=True)
    S.pl([(x1 - 66, yb), (x1 - 66, yb + 26), (x1 - 30, yb + 26), (x1 - 30, yb)], f='#dfe3f3', c=None, z=True)
    S.pl([(14, yb + 26), (W - 14, yb + 26), (W - 14, yb + 50), (14, yb + 50)], f='#a9d3d3', c=None, z=True)
    S.pl([(x0, yt), (x1, yt), (x1, yb), (x0, yb)], f='#d8ecfa', c='ink', w=3.6, z=True)
    S.dm(x0, 92, x1, 92, 'ink', 2.6)
    S.ln(x0, 80, x0, 104, 'ink', 2.6)
    S.ln(x1, 80, x1, 104, 'ink', 2.6)
    S.sy((x0 + x1) / 2, 74, [('42.0 cm',)], 32, hl=1)
    S.sy(x1 - 92, 178, [('n',), (' = 1.48',)], 34)
    xd = x1 + 70
    S.ln(x1 + 30, yt, xd + 16, yt, 'ink', 2.4)
    S.ln(x1 + 30, yb, xd + 16, yb, 'ink', 2.4)
    S.dm(xd, yt, xd, yb, 'ink', 2.6)
    S.sy(xd, yt - 18, [('3.1 mm',)], 30, hl=1)
    # the ray enters through the left end (its normal is the axis) at 20 degrees, then zig-zags by total internal reflection
    a1 = math.radians(ang)
    a2 = math.asin(math.sin(a1) / n)
    P = (x0, yt + 12)
    A = (P[0] - 100, P[1] - 100 * math.tan(a1))
    S.ray([A, P], 1, 'ray', 4.4, b=.9)
    pts = [P]
    x, y, dy = P[0], P[1], 1
    ybot, ytop = yb - 2, yt + 2
    while True:
        yy = ybot if dy > 0 else ytop
        xx = x + abs(yy - y) / math.tan(a2)
        if xx >= x1:
            y = y + dy * (x1 - x) * math.tan(a2)
            pts.append((x1, y))
            break
        pts.append((xx, yy))
        x, y, dy = xx, yy, -dy
    pts.append((x1 + 40, pts[-1][1] + dy * 40 * math.tan(a1)))
    S.ray(pts, 2, 'ray', 4.4, a=0, b=.9)
    S.ln(x0 - 100, P[1], x0, P[1], 'ink', 3, d=[14, 10])
    S.arc(x0, P[1], 64, 180, 180 + ang, 'ink', 2.8, step=1, a=.6, b=1)
    S.sy(x0 - 92, P[1] - 50, [('20.0°',)], 32, step=1, a=.6, b=1)
    return S.to_dict()


# --------------------------------------------------------------------------- the law of reflection (the book's drawing (ب))
def reflect_law_fig(W=560, H=360):
    S = Sc(W, H)
    O = (W / 2, 250)
    S.ln(40, O[1], W - 40, O[1], 'ink', 4)
    S.ln(O[0], 56, O[0], O[1] + 14, 'guide', 2.8, d=[9, 7])
    S.tx(O[0], 40, 'ئەستوون', 26, c='guide')
    th = 40
    r = 190
    A = (O[0] - r * math.sin(math.radians(th)), O[1] - r * math.cos(math.radians(th)))
    B = (O[0] + r * math.sin(math.radians(th)), O[1] - r * math.cos(math.radians(th)))
    S.ray([A, O], 1, 'ray', 4.2, b=.9)
    S.ray([O, B], 2, 'ray', 4.2, b=.9)
    S.arc(O[0], O[1], 84, 270 - th, 270, 'ink', 3, step=1, a=.85, b=1)
    S.arc(O[0], O[1], 84, 270, 270 + th, 'ink', 3, step=2, a=.85, b=1)
    S.sy(O[0] - 52, O[1] - 112, [('θ',)], 33, step=1, a=.85, b=1)
    S.sy(O[0] + 50, O[1] - 112, [('θ', '', '′')], 33, step=2, a=.85, b=1)
    S.tx(A[0], A[1] - 22, 'تیشکی لێدەر', 26, c='ray')
    S.tx(B[0], B[1] - 22, 'تیشکی دراوە', 26, c='ray')
    S.tx(O[0], O[1] + 52, 'ڕووی ڕوناکی دەرەوە', 25)
    return S.to_dict()
