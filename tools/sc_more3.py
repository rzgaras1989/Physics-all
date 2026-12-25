"""figures of section 6, third batch: the eye (short and long sight, with the corrective lens) and the rainbow"""
import math
from scene_lib import Sc, norm, sub, add, mul
from sc_more import _refract
from sc_more2 import _lbl

EC = (330, 150)
ER = 112


def _eye_body(S):
    S.ln(EC[0] + ER - 14, EC[1] + 26, EC[0] + ER + 62, EC[1] + 52, '#d9c27a', 20)
    S.ci(EC[0], EC[1], ER, f='#fbe0d3', c='#b7503a', w=4.4)
    S.arc(EC[0], EC[1], ER - 7, -48, 48, '#b3121f', 5.5)
    S.arc(EC[0] + 56, EC[1], 148, 180 - 34, 180 + 34, '#3b7fc4', 5)
    S.ls(238, EC[1] - 40, EC[1] + 40, kd='v', t=9)
    S.ci(224, EC[1] - 42, 5, f='#c98f86', c=0)
    S.ci(224, EC[1] + 42, 5, f='#c98f86', c=0)


def eye_fig(kind='hyper', corrected=False, W=540, H=310):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    Ay = EC[1]
    xl = 238
    xr = EC[0] + ER                     # the retina on the axis
    _eye_body(S)
    if kind == 'hyper':
        xf = xr if corrected else xr + 62          # where the eye alone would focus
        S0 = (16, Ay)
        if corrected:
            xc = 118
            S.ls(xc, Ay - 76, Ay + 76, kd='v', t=14)
            ys_c = (Ay - 40, Ay + 40)
            for yc in ys_c:
                S.ray([S0, (xc, yc)], 1, 'ray', 3.4, b=.9)
                yl = yc + (yc - Ay) * .12
                S.ray([(xc, yc), (xl, yl)], 1, 'ray', 3.4, a=.0, b=.9)
                S.ray([(xl, yl), (xf, Ay)], 2, 'ray', 3.4, b=.9)
        else:
            for sg in (-1, 1):
                yl = Ay + sg * 40
                S.ray([S0, (xl, yl)], 1, 'ray', 3.4, b=.9)
                S.ray([(xl, yl), (xr, yl + (Ay - yl) * (xr - xl) / (xf - xl))], 2, 'ray', 3.4, b=.9)
                S.ray([(xr, yl + (Ay - yl) * (xr - xl) / (xf - xl)), (xf, Ay)], 2, 'ray', 3.0, d=[9, 7], na=True, a=.6, b=1)
        S.dot(S0[0], S0[1], '#d9381e', 8)
        S.dot(xf, Ay, 'ray', 6, step=2, a=.5, b=1)
        title = 'چارەسەرکرا بە بەکارهێنانی هاوێنکۆ' if corrected else 'دووربینی'
    else:
        xf = xr if corrected else xr - 58
        if corrected:
            xc = 118
            S.ls(xc, Ay - 76, Ay + 76, kd='c', t=14)
            for sg in (-1, 1):
                yc = Ay + sg * 22
                S.ray([(14, yc), (xc, yc)], 1, 'ray', 3.4, b=.9)
                yl = Ay + sg * 40
                S.ray([(xc, yc), (xl, yl)], 1, 'ray', 3.4, b=.9)
                S.ray([(xl, yl), (xf, Ay)], 2, 'ray', 3.4, b=.9)
        else:
            for sg in (-1, 1):
                yl = Ay + sg * 40
                S.ray([(14, yl), (xl, yl)], 1, 'ray', 3.4, b=.9)
                S.ray([(xl, yl), (xf, Ay)], 2, 'ray', 3.4, b=.9)
                slope = (Ay - yl) / (xf - xl)
                S.ray([(xf, Ay), (xr, Ay + slope * (xr - xf))], 2, 'ray', 3.4, a=.0, b=.9)
        S.dot(xf, Ay, 'ray', 6, step=2, a=.5, b=1)
        title = 'چارەسەرکرا بە بەکارهێنانی هاوێنپەرتێ' if corrected else 'نزیکبینی'
    S.tx(W / 2, H - 14, title, 25)
    return S.to_dict()


def _circle_hit(P, d, C, R, skip_first=False):
    """the far intersection of the line P + t d with the circle"""
    fx, fy = P[0] - C[0], P[1] - C[1]
    b = fx * d[0] + fy * d[1]
    c = fx * fx + fy * fy - R * R
    disc = b * b - c
    t = -b + math.sqrt(max(0, disc))
    return (P[0] + d[0] * t, P[1] + d[1] * t)


def drop_paths(C, R, ang_deg, n):
    """a ray travelling to the right hits the drop at the angle of incidence ang_deg; returns the points of its path (in, back reflection, out) and the final direction"""
    a = math.radians(ang_deg)
    d0 = (1.0, 0.0)
    n1 = (-math.cos(a), -math.sin(a))
    P1 = (C[0] + R * n1[0], C[1] + R * n1[1])
    d1 = _refract(d0, n1, 1.0, n)
    P2 = _circle_hit(P1, d1, C, R)
    n2 = norm(sub(P2, C))
    dot = d1[0] * n2[0] + d1[1] * n2[1]
    d2 = (d1[0] - 2 * dot * n2[0], d1[1] - 2 * dot * n2[1])
    P3 = _circle_hit(P2, d2, C, R)
    n3 = norm(sub(P3, C))
    d3 = _refract(d2, n3, n, 1.0)
    return P1, P2, P3, d3


def rainbow_fig(W=600, H=430):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    cols = ['#e53935', '#fb8c00', '#fdd835', '#43a047', '#1e88e5', '#3949ab', '#8e24aa']
    Cb = (330, 478)
    r0 = 272
    for k, c in enumerate(cols):
        S.arc(Cb[0], Cb[1], r0 - k * 6.6, 208, 332, c, 7.4, a=0, b=.85, step=1)
    E = (52, 356)
    S.ey(E[0], E[1], 1.0)
    al = math.radians(24)
    u = (math.cos(al), math.sin(al))                    # direction of the sunlight (down and to the right)
    res = {}
    for nm, dev, col, L in (('r', 138.0, 'ray', 402), ('v', 140.4, '#7b2fd1', 350)):
        v = (math.cos(al + math.radians(dev)), math.sin(al + math.radians(dev)))
        D = (E[0] - v[0] * L, E[1] - v[1] * L)
        res[nm] = (D, v, col)
        S.ray([(D[0] - u[0] * 300, D[1] - u[1] * 300), D], 1, 'ink', 3.0, b=.9)
        S.ray([D, E], 2, col, 3.6, b=.9)
        S.dot(D[0], D[1], col, 7, step=2, a=0, b=.2)
    # the sun
    S.tx(24, 34, 'تیشکی خۆر', 26, al='l')
    # the angles at the eye
    Dr, vr, _ = res['r']
    Dv, vv, _ = res['v']
    S.sy(256, 268, [('42°',)], 26, c='ray', step=2, a=.5, b=1, hl=1)
    S.sy(214, 306, [('40°',)], 26, c='#7b2fd1', step=2, a=.5, b=1, hl=1)
    return S.to_dict()


def drop_fig(W=420, H=420):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    C = (200, 190)
    R = 128
    S.ci(C[0], C[1], R, f='rgba(150,200,240,.35)', c='#3b7fc4', w=3.6)
    out = {}
    for nm, ang, n, col in (('r', 59.0, 1.30, 'ray'), ('v', 59.0, 1.43, '#7b2fd1')):
        P1, P2, P3, d3 = drop_paths(C, R, ang, n)
        S.ray([(14, P1[1]), P1, P2, P3, (P3[0] + d3[0] * 150, P3[1] + d3[1] * 150)], 1, col, 3.6, b=.95)
        out[nm] = (P3, d3)
    for nm, lab in (('r', 'R'), ('v', 'V')):
        P3, d3 = out[nm]
        e = (P3[0] + d3[0] * 150, P3[1] + d3[1] * 150)
        S.tx(e[0] - 6, e[1] + (-14 if nm == 'v' else 38), lab, 30, f='m', c=('ray' if nm == 'r' else '#7b2fd1'), step=1, a=.9, b=1)
    S.tx(18, 52, 'ڕووناکی سپی', 24, al='l', c='ink')
    return S.to_dict()
