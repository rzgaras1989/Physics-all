"""figures of sections 5 and 6, second batch: mirror pairs, geometry of the concave mirror, wave fronts at a boundary, microscope, telescope"""
import math
from scene_lib import Sc, norm, sub, add, mul
from sc_more import wrap_ls, _capH


def _hit_v(P, Q, x):
    """point of the segment P-Q (extended) at x"""
    t = (x - P[0]) / (Q[0] - P[0])
    return (x, P[1] + (Q[1] - P[1]) * t)


def _hit_h(P, Q, y):
    t = (y - P[1]) / (Q[1] - P[1])
    return (P[0] + (Q[0] - P[0]) * t, y)


def _lbl(S, x, y, name, sub_=None, z=29, c='ink', **kw):
    if sub_ is None:
        f = kw.pop('f', 'm')
        return S.tx(x, y, name, z, f=f, c=c, **kw)
    kw.pop('f', None)
    return S.sy(x, y, [(name, sub_)], z, c=c, **kw)


# --------------------------------------------------------------------------- two mirrors at right angles: three images
def two_mirrors_fig(W=560, H=430, cap=None):
    lines = wrap_ls(cap[1], W, 22) if cap else []
    S = Sc(W, H + (_capH(lines) if cap else 0))
    S.clip = (4, 4, W - 4, H - 4)
    C = (300, 262)
    S.pm(C[0], 40, C[0], C[1] + 6, back=1)               # mirror 1 (vertical), reflecting face on its left
    S.pm(52, C[1], C[0] + 6, C[1], back=-1)              # mirror 2 (horizontal), reflecting face above it
    O = (190, 170)
    E = (70, 190)
    I2 = (2 * C[0] - O[0], O[1])
    I1 = (O[0], 2 * C[1] - O[1])
    I3 = (I2[0], I1[1])
    S.dot(O[0], O[1], '#1d6fb8', 9)
    _lbl(S, O[0] - 4, O[1] - 26, 'O', None, 31, f='m')
    S.ey(E[0], E[1], 1.0)
    S.tx(300 + 14, 30, 'ئاوێنەی 1', 24, al='l', c='guide')
    S.tx(14, C[1] + 44, 'ئاوێنەی 2', 24, al='l', c='guide')
    # image 2 (in mirror 1)
    h1 = _hit_v(E, I2, C[0])
    S.ray([O, h1, E], 1, 'ray', 3.8, b=.9)
    S.ray([h1, I2], 1, 'ray', 3.2, d=[9, 7], na=True, a=.6, b=1)
    S.dot(I2[0], I2[1], 'img', 8, step=1, a=.7, b=1)
    _lbl(S, I2[0] + 4, I2[1] - 26, 'I', '2', 29, 'img', step=1, a=.7, b=1)
    # image 1 (in mirror 2)
    h2 = _hit_h(E, I1, C[1])
    S.ray([O, h2, E], 2, 'ray', 3.8, b=.9)
    S.ray([h2, I1], 2, 'ray', 3.2, d=[9, 7], na=True, a=.6, b=1)
    S.dot(I1[0], I1[1], 'img', 8, step=2, a=.7, b=1)
    _lbl(S, I1[0] + 4, I1[1] + 40, 'I', '1', 29, 'img', step=2, a=.7, b=1)
    # image 3 (two reflections): the eye looks at I3, first the ray meets mirror 2
    h3 = _hit_h(E, I3, C[1])
    h4 = _hit_v(h3, I2, C[0])
    S.ray([O, h4, h3, E], 3, 'ray', 3.8, b=.9)
    S.ray([h3, I3], 3, 'ray', 3.2, d=[9, 7], na=True, a=.6, b=1)
    S.dot(I3[0], I3[1], 'img', 8, step=3, a=.7, b=1)
    _lbl(S, I3[0] + 4, I3[1] + 40, 'I', '3', 29, 'img', step=3, a=.7, b=1)
    if cap:
        S.cap(W / 2, H + 26, cap[0], lines, z=28, t=22, lh=32)
    return S.to_dict()


# --------------------------------------------------------------------------- two parallel mirrors: a row of images
def parallel_mirrors_fig(W=760, H=470):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    x1, x2, y0, y1 = 300, 470, 52, 372
    S.pm(x1, y0, x1, y1, back=-1)                         # M1: reflecting face on its right
    S.pm(x2, y0, x2, y1, back=1)                          # M2: reflecting face on its left
    Ay = 150
    S.ln(16, Ay, W - 16, Ay, 'guide', 2, d=[6, 8])
    O = (380, Ay)
    E = (385, 424)
    S.ey(E[0], E[1], .9)
    S.dot(O[0], O[1], '#1d6fb8', 9)
    _lbl(S, O[0], Ay - 30, 'O', None, 31, f='m')
    S.sy(x1 - 8, y0 - 12, [('M', '1')], 31)
    S.sy(x2 + 8, y0 - 12, [('M', '2')], 31)
    S.tx(x1 - 46, y0 - 16, 'ئاوێنەی 1', 24, al='r', c='guide')
    S.tx(x2 + 46, y0 - 16, 'ئاوێنەی 2', 24, al='l', c='guide')
    I1 = (2 * x1 - O[0], Ay)
    I2 = (2 * x2 - O[0], Ay)
    I21 = (2 * x1 - I2[0], Ay)
    I12 = (2 * x2 - I1[0], Ay)
    def path(img, first_x, second_x, step, name):
        P = _hit_v(E, img, first_x)
        if second_x is None:
            S.ray([O, P, E], step, 'ray', 3.6, b=.9)
            S.ray([P, img], step, 'ray', 3.0, d=[9, 7], na=True, a=.6, b=1)
        else:
            Q = _hit_v(P, (2 * second_x - img[0] if False else 0, 0), 0) if False else None
        return P
    # single reflections
    P2 = _hit_v(E, I2, x2)
    S.ray([O, P2, E], 1, 'ray', 3.6, b=.9)
    S.ray([P2, I2], 1, 'ray', 3.0, d=[9, 7], na=True, a=.6, b=1)
    P1 = _hit_v(E, I1, x1)
    S.ray([O, P1, E], 2, 'ray', 3.6, b=.9)
    S.ray([P1, I1], 2, 'ray', 3.0, d=[9, 7], na=True, a=.6, b=1)
    # double reflections: the eye sees I12 in M2 (path O -> M1 -> M2 -> eye) and I21 in M1 (O -> M2 -> M1 -> eye)
    Pa = _hit_v(E, I12, x2)                      # last mirror before the eye is M2
    Pb = _hit_v(Pa, I1, x1)                      # before it the ray was at M1 (coming from O)
    S.ray([O, Pb, Pa, E], 3, 'ray', 3.6, b=.9)
    S.ray([Pa, I12], 3, 'ray', 3.0, d=[9, 7], na=True, a=.6, b=1)
    Pc = _hit_v(E, I21, x1)
    Pd = _hit_v(Pc, I2, x2)
    S.ray([O, Pd, Pc, E], 4, 'ray', 3.6, b=.9)
    S.ray([Pc, I21], 4, 'ray', 3.0, d=[9, 7], na=True, a=.6, b=1)
    for (I, nm, st) in ((I2, ('2',), 1), (I1, ('1',), 2), (I12, ('1,2',), 3), (I21, ('2,1',), 4)):
        S.dot(I[0], I[1], 'img', 8, step=st, a=.7, b=1)
        _lbl(S, I[0], Ay - 30, 'I', nm[0], 29, 'img', step=st, a=.7, b=1)
    return S.to_dict()


# --------------------------------------------------------------------------- geometry of the concave mirror: R, f, p, q, h, h'
def concave_geom_fig(W=560, H=620):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    V = (480, 250)
    R = 250.0
    Cc = (V[0] - R, V[1])
    F = (V[0] - R / 2, V[1])
    S.mr(Cc[0], Cc[1], R, 0, 38, back=1)
    S.ln(18, V[1], W - 18, V[1], 'ink', 3.4)
    S.tx(18, V[1] + 34, 'تەوەری بنچینەیی', 24, al='l', hl=1)
    xo, h = 90, 86
    T = (xo, V[1] - h)
    S.ob(xo, V[1], h, 'obj')
    S.tx(xo + 36, V[1] - h - 8, 'تەن', 25, c='obj')
    S.tx(V[0] - 18, 34, 'ئاوێنە', 25, c='guide', al='r')
    S.dot(Cc[0], Cc[1], 'ink', 6)
    _lbl(S, Cc[0] - 6, V[1] - 22, 'C', None, 29)
    S.dot(F[0], F[1], 'ink', 5.5)
    _lbl(S, F[0] + 4, V[1] - 22, 'F', None, 29)
    # ray 1: parallel to the axis, then through F
    def circ_x(y):
        return Cc[0] + math.sqrt(R * R - (y - Cc[1]) ** 2)
    xm = circ_x(T[1])
    M1 = (xm, T[1])
    S.ray([T, M1], 1, 'ray', 3.6, b=.5)
    d = norm(sub(F, M1))
    # intersection with the ray through C
    dC = norm(sub(Cc, T))
    # solve M1 + a d = T + b dC
    ax, ay, bx, by = d[0], d[1], -dC[0], -dC[1]
    rx, ry = T[0] - M1[0], T[1] - M1[1]
    det = ax * by - ay * bx
    a_ = (rx * by - ry * bx) / det
    Iv = (M1[0] + a_ * d[0], M1[1] + a_ * d[1])
    S.ray([M1, F, add(F, mul(d, 150))], 1, 'ray', 3.6, a=0, b=.9)
    # ray 2: through C, falls perpendicularly on the mirror and returns along itself
    ang = math.atan2(Cc[1] - T[1], Cc[0] - T[0])
    Mp = (Cc[0] + R * math.cos(ang), Cc[1] + R * math.sin(ang))
    S.ray([T, Cc, Mp], 2, 'ray', 3.6, b=.6)
    S.ray([Mp, T], 2, 'ray', 3.2, a=.6, b=1, d=[1, 0])  if False else None
    S.ray([Mp, Iv], 2, 'ray', 3.6, a=.6, b=1)
    # the image
    hi = Iv[1] - V[1]
    S.ob(Iv[0], V[1], -hi, 'img', step=2, a=.7, b=1)
    S.tx(Iv[0] - 34, V[1] + hi + 6, 'وێنە', 25, c='img', step=2, a=.7, b=1, hl=1)
    # dimensions
    yd = 392
    def dim(x1, x2, y, label, step):
        S.ln(x1, V[1] + 14, x1, y + 12, 'guide', 1.8, d=[6, 6], step=step)
        S.ln(x2, V[1] + 14, x2, y + 12, 'guide', 1.8, d=[6, 6], step=step)
        S.dm(x1, y, x2, y, 'ink', 2.6, step=step)
        S.sy((x1 + x2) / 2, y - 12, [(label,)], 29, step=step, hl=1)
    dim(Cc[0], V[0], yd, 'R', 3)
    dim(F[0], V[0], yd + 54, 'f', 3)
    dim(xo, V[0], yd + 108, 'p', 3)
    dim(Iv[0], V[0], yd + 162, 'q', 3)
    # heights
    S.dm(46, V[1], 46, T[1], 'ink', 2.6, step=3)
    S.sy(26, V[1] - h / 2, [('h',)], 29, step=3)
    xi = Iv[0] + 84
    S.ln(Iv[0] + 12, Iv[1], xi + 14, Iv[1], 'guide', 1.8, d=[5, 5], step=3)
    S.dm(xi, V[1], xi, Iv[1], 'ink', 2.6, step=3)
    S.sy(xi + 24, V[1] + hi / 2 + 8, [('h', '', '′')], 29, step=3)
    return S.to_dict()


# --------------------------------------------------------------------------- a plane wave crosses the boundary air | glass (wave fronts, speeds, wavelengths)
def wave_refraction_fig(W=700, H=520, n=1.5, thi=48.0, lam_a=96.0, speed=60.0):
    S = Sc(W, H)
    S.per = 1
    S.rest = 1.2
    yi = 280
    thr = math.degrees(math.asin(math.sin(math.radians(thi)) / n))
    ti, tr = math.radians(thi), math.radians(thr)
    lam_g = lam_a / n
    Lam = lam_a / math.sin(ti)                              # distance between two wave fronts along the boundary
    V = speed / math.sin(ti)                                # speed of the meeting point along the boundary
    S.sl(0, yi, W, H - yi, 'glass', edge=0)
    S.ln(0, yi, W, yi, 'ink', 3.4)
    # wave fronts in air: from the boundary up and to the right (perpendicular to the direction of travel d = (sin, cos))
    S.add('wf', 0, x0=60, y0=yi, Lam=Lam, V=V, dx=math.cos(ti), dy=-math.sin(ti), len=330, box=[0, 20, W, yi], c='#c1121f', w=3.2, d=[10, 8])
    S.add('wf', 0, x0=60, y0=yi, Lam=Lam, V=V, dx=-math.cos(tr), dy=math.sin(tr), len=300, box=[0, yi, W, H], c='#c1121f', w=3.2, d=[10, 8])
    # the directions
    dA = (math.sin(ti), math.cos(ti))
    dG = (math.sin(tr), math.cos(tr))
    P = (462, yi)
    S.ar(P[0] - dA[0] * 190, P[1] - dA[1] * 190, P[0] - dA[0] * 40, P[1] - dA[1] * 40, 'ink', 4.2, h=22)
    S.ar(P[0] + dG[0] * 30, P[1] + dG[1] * 30, P[0] + dG[0] * 150, P[1] + dG[1] * 150, 'ink', 4.2, h=22)
    S.ln(P[0], P[1] - 150, P[0], P[1] + 170, 'guide', 2, d=[8, 8])
    S.sy(P[0] - dA[0] * 200 - 12, P[1] - dA[1] * 200 + 6, [('v', 'هەوا')], 30, al='r', hl=1)
    S.sy(P[0] + dG[0] * 160 + 10, P[1] + dG[1] * 160 + 22, [('v', 'شووشە')], 30, al='l', hl=1)
    S.tx(W - 14, 44, 'هەوا', 28, al='r')
    S.tx(W - 14, yi + 44, 'شووشە', 28, al='r')
    # wavelengths
    xa, ya = 150, 150
    ea = (ya, 0)
    # between two neighbouring fronts in air, measured along the direction of travel
    A0 = (92, 118)
    S.dm(A0[0], A0[1], A0[0] + dA[0] * lam_a, A0[1] + dA[1] * lam_a, 'ink', 2.6)
    S.sy(A0[0] + dA[0] * lam_a + 44, A0[1] + dA[1] * lam_a + 20, [('λ', 'هەوا')], 30, al='l', hl=1)
    G0 = (150, yi + 110)
    S.dm(G0[0], G0[1], G0[0] + dG[0] * lam_g, G0[1] + dG[1] * lam_g, 'ink', 2.6)
    S.sy(G0[0] + dG[0] * lam_g + 22, G0[1] + dG[1] * lam_g + 34, [('λ', 'شووشە')], 30, al='l', hl=1)
    return S.to_dict()


# --------------------------------------------------------------------------- compound microscope
def microscope_fig(W=900, H=520):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    Ay = 210
    xo, xe = 290, 690
    fo, fe = 120, 200
    S.ln(18, Ay, W - 60, Ay, 'axis', 2.6)
    S.ls(xo, Ay - 120, Ay + 120, kd='v', t=18)
    S.ls(xe, Ay - 120, Ay + 120, kd='v', t=18)
    S.tx(xo, 52, 'هاوێنتەن', 29)
    S.tx(xe, 52, 'هاوێنچاو', 29)
    po = 230
    xobj = xo - po
    h = 56
    T = (xobj, Ay - h)
    qo = 1 / (1 / fo - 1 / po)
    x1 = xo + qo
    h1 = h * qo / po
    S.ob(xobj, Ay, h, 'obj')
    _lbl(S, xobj - 22, Ay - h - 12, 'O', None, 31, f='m')
    S.dot(xo - fo, Ay, 'ink', 5)
    _lbl(S, xo - fo, Ay + 38, 'F', 'o', 30, f='m')
    Fe = xe - fe
    S.dot(Fe, Ay, 'ink', 5)
    _lbl(S, Fe, Ay - 22, 'F', 'e', 30)
    I1 = (x1, Ay + h1)
    # rays through the objective
    Ma = (xo, T[1])
    S.ray([T, Ma], 1, 'ray', 3.4, b=.5)
    Fo2 = (xo + fo, Ay)
    da = norm(sub(Fo2, Ma))
    Ea = add(Ma, mul(da, (xe - xo) / da[0]))
    S.ray([Ma, Ea], 1, 'ray', 3.4, a=0, b=.9)
    Mb = (xo, Ay)
    db = norm(sub(Mb, T))
    Eb = add(Mb, mul(db, (xe - xo) / db[0]))
    S.ray([T, Mb, Eb], 1, 'ray', 3.4, b=.9)
    S.ob(I1[0], Ay, -h1, 'img', step=2, a=.0, b=.3)
    _lbl(S, I1[0] + 30, Ay + h1 / 2, 'I', '1', 30, 'img', step=2, a=.0, b=.3)
    # the eyepiece makes a virtual, larger image I2
    pe = xe - x1
    qe = 1 / (1 / fe - 1 / pe)                                    # negative: virtual
    x2 = xe + qe
    h2 = h1 * (-qe) / pe
    I2 = (x2, Ay + h2)
    S.ob(I2[0], Ay, -h2, 'img', d=True, step=3, a=.0, b=.4)
    _lbl(S, I2[0] + 30, Ay + h2 * .55, 'I', '2', 30, 'img', step=3, a=.0, b=.4)
    for E_ in (Ea, Eb):
        far = (E_[0] + 150, E_[1] + (E_[1] - I2[1]) / (E_[0] - I2[0]) * 150)
        S.ray([E_, far], 3, 'ray', 3.4, a=0, b=.9)
        S.ray([E_, I2], 3, 'ray', 2.8, d=[9, 7], na=True, a=0, b=.9)
    S.ey(W - 46, (Ea[1] + Eb[1]) / 2 + (Ea[1] - I2[1]) / (Ea[0] - I2[0]) * (W - 46 - Ea[0]), .9)
    return S.to_dict()


# --------------------------------------------------------------------------- refracting telescope
def telescope_fig(W=700, H=330, cap=None):
    lines = wrap_ls(cap[1], W, 22) if cap else []
    S = Sc(W, H + (_capH(lines) if cap else 0))
    S.clip = (4, 4, W - 4, H - 4)
    Ay = 140
    xo, xe = 150, 500
    fo, fe = 250, 100
    S.ln(16, Ay, W - 70, Ay, 'axis', 2.4)
    S.ls(xo, Ay - 100, Ay + 100, kd='v', t=16)
    S.ls(xe, Ay - 70, Ay + 70, kd='v', t=14)
    S.tx(xo, 34, 'هاوێنتەن', 27)
    S.tx(xe, 34, 'هاوێنچاو', 27)
    Fc = xo + fo
    S.dot(Fc, Ay, 'ink', 5)
    S.sy(Fc - 6, Ay - 22, [('F', 'e'), (' ', ), ('F', 'o')], 25, hl=1)
    s_in = .1
    hs = (-52, 0, 52)
    Iy = Ay + s_in * fo
    for k, hy in enumerate(hs):
        y0 = Ay + hy
        S.ray([(20, y0 - s_in * (xo - 20)), (xo, y0), (Fc, Iy)], 1, 'ray', 3.0, b=.9)
    S.ob(Fc, Ay, -(Iy - Ay), 'img', step=2, a=0, b=.3)
    se = -(Iy - Ay) / fe
    for k, hy in enumerate(hs):
        yE = Iy + (Ay + hy + s_in * (xe - xo) - Iy) * 0 + (xe - Fc) * (Iy - Ay) / (Fc - xe) * 0
    # rays after the eyepiece: all parallel (slope se)
    I2 = (xo - 62, Ay + 92)
    for hy in hs:
        yE = Iy + (xe - Fc) * ((Ay + hy + s_in * (xo - xo) - Iy) / (xo - Fc)) if False else Iy + (xe - Fc) * ((Ay + hy - Iy) / (xo - Fc))
        P = (xe, yE)
        S.ray([P, (P[0] + 120, P[1] + se * 120)], 3, 'ray', 3.0, a=0, b=.9)
        S.ray([P, I2], 3, 'ray', 2.6, d=[9, 7], na=True, a=0, b=.9)
    S.ob(I2[0], Ay, -(I2[1] - Ay), 'img', d=True, step=3, a=0, b=.4)
    S.ey(W - 44, Ay - 4, .85)
    if cap:
        S.cap(W / 2, H + 26, cap[0], lines, z=28, t=22, lh=32)
    return S.to_dict()
