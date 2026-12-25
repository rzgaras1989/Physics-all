"""Ray diagrams for mirrors and lenses, built from the formulas (so the three principal rays meet exactly where the image is).
Every figure is a Sc scene (tools/scene_lib.py): ray 1, ray 2, ray 3 are the animation steps 1, 2, 3."""
import math
from scene_lib import Sc, norm, sub, add, mul, line_x, circle_hit

TOPY = 40


def _ext(p, d, x_end):
    """the point of the half line p + t d where x = x_end"""
    d = norm(d)
    if abs(d[0]) < 1e-9:
        return p
    t = (x_end - p[0]) / d[0]
    return (p[0] + d[0] * t, p[1] + d[1] * t)


def _badge_on(S, a, b, k, c='ray', dist=110, off=-24, step=None):
    """the number of a ray: on the ray, `dist` units from its start (above the line when off < 0)"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    t = min(.9, dist / L)
    x = a[0] + (b[0] - a[0]) * t
    y = a[1] + (b[1] - a[1]) * t
    S.bd(x, y + off, k, c, step=(step if step is not None else int(k)), a=0, b=.14)


def _fig_axes(S, W, Ay, label=True, Hf=None):
    S.ln(20, Ay, W - 20, Ay, 'axis', 3)
    if label:
        S.tx(24, (Hf - 22) if Hf else Ay + 150, 'تەوەری بنچینەیی', 22, al='l', c='guide', w=600)


# =========================================================================== lens
def lens_fig(kind, p, f, cap=None, W=780, H=None, hpx=66, units=None, dims=None, name_obj='تەن', name_img='وێنە', note=None, nums=(1, 2, 3)):
    """kind: 'v' converging (f > 0) or 'c' diverging (f in the same units, taken as a size); p: object distance"""
    f = abs(f)
    capH = 0 if cap is None else 120 + 34 * max(0, len(cap[1]) - 2)
    Hf = (H or 380)
    dext = 70 if dims else 0
    Ht = Hf + capH + dext
    S = Sc(W, Ht)
    S.clip = (6, 6, W - 6, Hf - 6)
    Ay = Hf / 2 + 6
    conv = kind == 'v'
    inf = conv and abs(p - f) < 1e-9
    q = None if inf else (f * p / (p - f) if conv else -f * p / (p + f))
    # scale
    Lext = max(p, (abs(q) if q is not None and q < 0 else 0), 2 * f if conv else f)
    Rext = max((q if q is not None and q > 0 else 0), 2 * f if conv else f, 0.6 * f)
    mrg = 50
    s = (W - 2 * mrg) / (Lext + Rext)
    if inf:
        s = (W - 2 * mrg) / (Lext + 2.2 * f)
    Lx = mrg + Lext * s
    ppx, fpx = p * s, f * s
    mimg = abs(q / p) if q is not None else 1
    if q is not None:
        hpx = min(hpx, 118 / max(mimg, .05))
    hpx = max(hpx, 30)
    xo = Lx - ppx
    T = (xo, Ay - hpx)
    lh = min(Hf / 2 - 14, 168)
    _fig_axes(S, W, Ay, Hf=Hf)
    S.ls(Lx, Ay - lh, Ay + lh, kd=kind, t=15 if conv else 17)
    # focal points
    Fr, Fl = (Lx + fpx, Ay), (Lx - fpx, Ay)
    for pt in (Fr, Fl):
        S.dot(pt[0], pt[1], 'ink', 5.5)
    S.sy(Fr[0], Ay + 36, [('F',)], 27, hl=1)
    S.sy(Fl[0], Ay + 36, [('F',)], 27, hl=1)
    if conv:
        for sgn in (-1, 1):
            x = Lx + sgn * 2 * fpx
            if 24 < x < W - 24:
                S.dot(x, Ay, 'ink', 5.5)
                S.sy(x, Ay + 36, [('2',), ('F',)], 27, hl=1)
    S.ob(xo, Ay, hpx, 'obj')
    if conv and p < f:
        S.tx(xo, Ay + 38, name_obj, 25, c='obj')
    else:
        S.tx(xo, Ay - hpx - 34, name_obj, 25, c='obj')
    P1, P2 = (Lx, Ay - hpx), (Lx, Ay)
    yend = W - 22
    paths = []
    if conv:
        d1 = norm(sub(Fr, P1))
        if q is not None and q > 0:
            I = (Lx + q * s, Ay + hpx * (q / p))
            ext = lambda d: add(I, mul(norm(d), 56))
            r1 = [T, P1, I, ext(d1)]
            d2 = norm(sub(P2, T))
            r2 = [T, P2, I, ext(d2)]
            y3 = Ay + (T[1] - Ay) * (Lx - Fl[0]) / (xo - Fl[0])
            P3 = (Lx, y3)
            r3 = [T, P3, I, (I[0] + 56, I[1])]
            virt = []
        elif inf:
            I = None
            r1 = [T, P1, _ext(P1, d1, yend)]
            d2 = norm(sub(P2, T))
            r2 = [T, P2, _ext(P2, d2, yend)]
            r3 = None
            virt = []
        else:                                   # object between the lens and F: the image is virtual, on the object side
            I = (Lx + q * s, Ay + hpx * (q / p))
            r1 = [T, P1, _ext(P1, d1, yend)]
            d2 = norm(sub(P2, T))
            r2 = [T, P2, _ext(P2, d2, yend)]
            y3 = Ay + (T[1] - Ay) * (Lx - Fl[0]) / (xo - Fl[0])
            P3 = (Lx, y3)
            r3 = [T, P3, (yend, y3)]
            virt = [(P1, I), (P2, I), (P3, I)]
    else:
        d1 = norm(sub(P1, Fl))
        r1 = [T, P1, _ext(P1, d1, yend)]
        d2 = norm(sub(P2, T))
        r2 = [T, P2, _ext(P2, d2, yend)]
        y3 = T[1] + (Ay - T[1]) * (Lx - xo) / (Fr[0] - xo)
        P3 = (Lx, y3)
        r3 = [T, P3, (yend, y3)]
        qa = f * p / (p + f)
        I = (Lx - qa * s, Ay - hpx * (qa / p))
        virt = [(P1, I), (P2, I), (P3, I)]
    # the rays
    rays = [(r1, 'ray'), (r2, 'ray'), (r3, 'ray')]
    for k, (rr, c) in enumerate(rays, 1):
        if rr is None:
            continue
        S.ray(rr, k, c, 3.6)
        _badge_on(S, rr[0], rr[1], nums[k - 1], c, dist=(70, 150, 235)[k - 1], off=(-24, -24, 26)[k - 1])
        if virt and k - 1 < len(virt):
            a, b = virt[k - 1]
            S.ray([a, b], k, 'ray', 3.2, d=[9, 7], a=.78, b=1, na=True)
    if I is not None:
        ih = Ay - I[1]
        S.ob(I[0], Ay, ih, 'img', d=bool(virt), step=3, a=.8, b=1)
        yl = I[1] - 24 if ih > 0 else I[1] + 36
        S.tx(I[0], yl, name_img, 25, c='img', step=3, a=.8, b=1)
    if note:
        S.tx(W - 24, Ay - 60, note, 24, al='r', c='img', step=3, a=.8, b=1)
    if dims:
        y0 = Ay + 96
        if 'p' in dims:
            dim_h(S, xo, Lx, y0, [('p',), (' = ' + dims['p'],)], step=3, ext=Ay + 8)
            y0 += 52
        if 'q' in dims and I is not None:
            dim_h(S, min(I[0], Lx), max(I[0], Lx), y0, [('q',), (' = ' + dims['q'],)], step=3, ext=Ay + 8)
            y0 += 52
        if 'f' in dims:
            xf = Lx + (fpx if conv else -fpx)
            dim_h(S, min(xf, Lx), max(xf, Lx), y0, [('f',), (' = ' + dims['f'],)], step=3, ext=Ay + 8)
    if cap:
        S.cap(W / 2, Hf + dext + 36, cap[0], cap[1], lab=(cap[2] if len(cap) > 2 else None), z=28, t=22, lh=34)
    return S.to_dict()


# =========================================================================== mirror
def mirror_fig(kind, p, f, cap=None, W=780, H=None, hpx=64, name_obj='تەن', name_img='وێنە', nums=(1, 2, 3), note=None, dims=None):
    """kind: 'conc' concave or 'conv' convex; f: focal length (a size); p: object distance (None = very far away)"""
    f = abs(f)
    conc = kind == 'conc'
    if p is None:
        return mirror_parallel_fig(f, cap=cap, W=W, H=H)
    inf = conc and abs(p - f) < 1e-9
    atC = conc and abs(p - 2 * f) < 1e-9
    q = None if inf else (f * p / (p - f) if conc else -f * p / (p + f))
    capH = 0 if cap is None else 120 + 34 * max(0, len(cap[1]) - 2)
    Hf = (H or 440)
    dext = 70 if dims else 0
    S = Sc(W, Hf + capH + dext)
    S.clip = (6, 6, W - 6, Hf - 6)
    Ay = Hf / 2 + 6
    Lext = max(p, (q if q is not None and q > 0 else 0), 2 * f if conc else 0.4 * f)
    Rext = max((abs(q) if q is not None and q < 0 else 0), 2 * f if not conc else 0.2 * f, 0.5 * f)
    mrg = 44
    avail = W - 2 * mrg - 28
    s = min(avail / (Lext + Rext), 128.0 / f)
    off = (avail - (Lext + Rext) * s) / 2
    Mx = mrg + off + Lext * s
    ppx, fpx = p * s, f * s
    R = 2 * fpx
    mimg = abs(q / p) if q is not None else 1
    if q is not None:
        hpx = min(hpx, 110 / max(mimg, .05))
    hpx = max(hpx, 30)
    if not conc:
        hpx = max(hpx, 96)
    Cc = (Mx - R, Ay) if conc else (Mx + R, Ay)
    F = (Mx - fpx, Ay) if conc else (Mx + fpx, Ay)
    T = (Mx - ppx, Ay - hpx)
    hm = min(Hf / 2 - 12, 205)
    amax = math.degrees(math.asin(min(hm / R, .9)))
    # hit points
    H1 = circle_hit(T, (1, 0), Cc, R, far=conc)
    d1 = norm(sub(F, H1)) if conc else norm(sub(H1, F))
    I = None if inf else line_x(H1, d1, T, sub(Cc, T))
    if conc:
        d2in = sub(F, T) if T[0] < F[0] else sub(T, F)
    else:
        d2in = sub(F, T)
    H2 = None if inf else circle_hit(T, d2in, Cc, R, far=conc)
    if conc:
        u = norm(sub(T, Cc)) if T[0] > Cc[0] else norm(sub(Cc, T))
    else:
        u = norm(sub(T, Cc))
    H3 = (Cc[0] + R * u[0], Cc[1] + R * u[1])
    angof = lambda Hh: abs(math.degrees(math.atan2(Hh[1] - Cc[1], abs(Hh[0] - Cc[0]) * (1 if conc else 1))))
    have3 = not atC and angof(H3) <= amax - 2
    have2 = H2 is not None and angof(H2) <= amax - 2
    angs = [angof(H1)] + ([angof(H2)] if have2 else []) + ([angof(H3)] if have3 else [])
    ang = min(amax, max(max(angs) + 7, 30))
    _fig_axes(S, W, Ay, label=False)
    S.tx(24, Hf - 22, 'تەوەری بنچینەیی', 22, al='l', c='guide', w=600)
    S.mr(Cc[0], Cc[1], R, 0 if conc else 180, ang, back=1 if conc else -1)
    S.dot(F[0], F[1], 'ink', 5.5)
    S.sy(F[0], Ay + 36, [('F',)], 27, hl=1)
    S.dot(Cc[0], Cc[1], 'ink', 5.5)
    S.sy(Cc[0] + (-30 if atC else 0), Ay + 36, [('C',)], 27, hl=1)
    S.ob(T[0], Ay, hpx, 'obj')
    if conc and p < f:
        S.tx(T[0] - 6, Ay + 38, name_obj, 25, c='obj')
    else:
        S.tx(T[0], T[1] - 34, name_obj, 25, c='obj')
    xl = 24
    real = I is not None and I[0] < H1[0] - 1
    # ray 1
    if inf:
        r1 = [T, H1, _ext(H1, d1, xl)]
        virt1 = None
    elif real:
        r1 = [T, H1, I, add(I, mul(d1, 56))]
        virt1 = None
    else:
        r1 = [T, H1, _ext(H1, d1, xl)]
        virt1 = (H1, I)
    # ray 2
    r2 = virt2 = None
    if have2:
        d2 = norm(sub(I, H2)) if I[0] < H2[0] else norm(sub(H2, I))
        if real:
            r2 = [T, H2, I, add(I, mul(d2, 56))]
        else:
            r2 = [T, H2, _ext(H2, d2, xl)]
            virt2 = (H2, I)
    # ray 3: along the radius, back on itself (the way back is drawn a little apart)
    r3 = r3b = virt3 = None
    if have3:
        back = norm(sub(Cc, H3)) if (conc and T[0] > Cc[0]) else (norm(sub(T, H3)) if T[0] < H3[0] else norm(sub(H3, T)))
        if conc and T[0] > Cc[0]:
            back = norm(sub(Cc, H3))
        nrm = (-back[1], back[0])
        off3 = 6
        H3b = (H3[0] + nrm[0] * off3, H3[1] + nrm[1] * off3)
        r3 = [T, H3]
        if inf:
            r3b = [H3b, _ext(H3b, back, xl)]
        elif real:
            end = add(I, mul(back, 44))
            if (end[0] - H3[0]) ** 2 + (end[1] - H3[1]) ** 2 > (T[0] - H3[0]) ** 2 + (T[1] - H3[1]) ** 2:
                end = T
            r3b = [H3b, (end[0] + nrm[0] * off3, end[1] + nrm[1] * off3)]
        else:
            r3b = [H3b, _ext(H3b, back, xl)]
            virt3 = (H3, I)
    S.ray(r1, 1, 'ray', 3.6)
    outs = {1: r1, 2: r2, 3: r3b}
    S.ray(list(virt1), 1, 'ray', 3.2, d=[9, 7], a=.78, b=1, na=True) if virt1 else None
    if r2:
        S.ray(r2, 2, 'ray', 3.6)
        if virt2:
            S.ray(list(virt2), 2, 'ray', 3.2, d=[9, 7], a=.78, b=1, na=True)
    if r3:
        S.ray(r3, 3, 'ray', 3.6, b=.42)
        if r3b:
            S.ray(r3b, 3, 'ray', 3.6, a=.42, b=.9)
        if virt3:
            S.ray(list(virt3), 3, 'ray', 3.2, d=[9, 7], a=.78, b=1, na=True)
    # the numbers of the rays: on the way in (real image) or on the way out (virtual image, where the incoming rays are too close)
    if not virt1 and not inf:
        _badge_on(S, r1[0], r1[1], nums[0], 'ray', dist=90, off=-24)
        if r2:
            _badge_on(S, r2[0], r2[1], nums[1], 'ray', dist=170, off=-24)
        if r3:
            _badge_on(S, r3[0], r3[1], nums[2], 'ray', dist=58, off=30)
    else:
        _badge_on(S, r1[0], r1[1], nums[0], 'ray', dist=120, off=-26, step=1)
        if r2:
            _badge_on(S, r2[1], r2[2], nums[1], 'ray', dist=190, off=-24, step=2)
        if r3b:
            _badge_on(S, r3b[0], r3b[1], nums[2], 'ray', dist=210, off=-24, step=3)
    if I is not None:
        ih = Ay - I[1]
        S.ob(I[0], Ay, ih, 'img', d=not real, step=3, a=.8, b=1)
        yl = I[1] - 24 if ih > 0 else I[1] + 36
        S.tx(I[0], yl, name_img, 25, c='img', step=3, a=.8, b=1)
    if note:
        S.tx(W - 24, 36, note, 24, al='r', c='img', step=3, a=.8, b=1)
    if dims:
        add_dims_mirror(S, T, Mx, F, Cc, I, Ay, dims, step=3)
    if cap:
        S.cap(W / 2, Hf + dext + 36, cap[0], cap[1], lab=(cap[2] if len(cap) > 2 else None), z=28, t=22, lh=34)
    return S.to_dict()


def mirror_parallel_fig(f, cap=None, W=780, H=None):
    """parallel rays (an object at infinity) on a concave mirror: all of them go through F"""
    capH = 0 if cap is None else 120 + 34 * max(0, len(cap[1]) - 2)
    Hf = H or 400
    S = Sc(W, Hf + capH)
    S.clip = (6, 6, W - 6, Hf - 6)
    Ay = Hf / 2 + 6
    mrg = 44
    fpx = 130.0
    R = 2 * fpx
    Mx = W - 70
    Cc, F = (Mx - R, Ay), (Mx - fpx, Ay)
    _fig_axes(S, W, Ay, Hf=Hf)
    ang = math.degrees(math.asin(min(150 / R, .88)))
    S.mr(Cc[0], Cc[1], R, 0, ang, back=1)
    S.dot(F[0], F[1], 'ink', 5.5); S.sy(F[0], Ay + 36, [('F',)], 27, hl=1)
    S.dot(Cc[0], Cc[1], 'ink', 5.5); S.sy(Cc[0], Ay + 36, [('C',)], 27, hl=1)
    for k, h in ((1, -118), (2, -62), (3, 84)):
        y = Ay + h
        H1 = circle_hit((0, y), (1, 0), Cc, R, far=True)
        d1 = norm(sub(F, H1))
        S.ray([(24, y), H1, F, _ext(F, d1, 60)], k, 'ray', 3.6)
        S.bd(150, y + (-24 if h < 0 else 26), k, 'ray', step=k, a=0, b=.14)
    S.dot(F[0], F[1], 'img', 8, step=3, a=.8, b=1)
    S.tx(F[0] - 8, Ay - 22, 'وێنە', 25, c='img', step=3, a=.8, b=1)
    S.tx(24, 34, 'تیشکی هاوتەریب', 24, al='l', c='guide')
    if cap:
        S.cap(W / 2, Hf + 36, cap[0], cap[1], lab=(cap[2] if len(cap) > 2 else None), z=28, t=22, lh=34)
    return S.to_dict()


# =========================================================================== helpers for dimension lines
def dim_h(S, x1, x2, y, parts, step=0, c='ink', ext=None, above=False, z=25):
    """a horizontal dimension arrow from x1 to x2 at height y with its label (formula parts) in the middle"""
    S.dm(x1, y, x2, y, c, 2.4, step=step)
    if ext is not None:
        for x in (x1, x2):
            S.ln(x, ext, x, y + (8 if y > ext else -8), 'guide', 1.8, d=[5, 5], step=step)
    S.sy((x1 + x2) / 2, y + (-12 if above else 30), parts, z, step=step, hl=1)


# =========================================================================== lens / mirror figures with the numbers of a problem
def add_dims_mirror(S, T, Mx, F, Cc, I, Ay, vals, step=3):
    y0 = Ay + 96
    items = []
    if 'p' in vals:
        dim_h(S, T[0], Mx, y0, [('p',), (' = ' + vals['p'],)], step=step, ext=Ay + 8)
        y0 += 52
    if 'q' in vals and I is not None:
        dim_h(S, I[0], Mx, y0, [('q',), (' = ' + vals['q'],)], step=step, ext=Ay + 8)
        y0 += 52
    if 'f' in vals:
        dim_h(S, F[0], Mx, y0, [('f',), (' = ' + vals['f'],)], step=step, ext=Ay + 8)
        y0 += 52
    return y0


# =========================================================================== plane mirror
def plane_fig(W=760, H=440, p=160, hpx=104, dims=True, cap=None):
    capH = 0 if cap is None else 110
    S = Sc(W, H + capH)
    S.clip = (6, 6, W - 6, H - 6)
    Ay = H - 110
    Mx = W / 2 + 14
    S.pm(Mx, 96, Mx, H - 36, back=1)
    S.ln(30, Ay, W - 30, Ay, 'guide', 2.5, d=[8, 7])
    xo = Mx - p
    T = (xo, Ay - hpx)
    I = (Mx + p, Ay - hpx)
    S.ob(xo, Ay, hpx, 'obj')
    S.tx(xo, T[1] - 34, 'تەن', 25, c='obj')
    xe = 70
    S.ey(xe, T[1], 1.0, step=0)
    S.tx(xe, T[1] - 34, 'چاو', 24)
    # ray 1: normal incidence, back to the eye
    O1 = (Mx, T[1])
    S.ray([T, O1], 1, 'ray', 3.6, b=.5)
    S.ray([(O1[0] - 3, O1[1] + 9), (xe + 44, O1[1] + 9)], 1, 'ray', 3.6, a=.5, b=.9)
    S.ray([O1, I], 1, 'ray', 3.2, d=[9, 7], a=.86, b=1, na=True)
    S.bd(T[0] + 110, T[1] - 26, 1, 'ray', step=1, a=0, b=.14)
    # ray 2: oblique, to the foot of the mirror (the axis is the normal there)
    O2 = (Mx, Ay)
    d = (O2[0] - T[0], O2[1] - T[1])
    r2 = (O2[0] - d[0] * .62, O2[1] + d[1] * .62)
    S.ray([T, O2], 2, 'ray', 3.6, b=.5)
    S.ray([O2, r2], 2, 'ray', 3.6, a=.5, b=.9)
    S.ray([O2, I], 2, 'ray', 3.2, d=[9, 7], a=.86, b=1, na=True)
    S.bd(T[0] + 84, T[1] + 62, 2, 'ray', step=2, a=0, b=.14)
    # the angles at O2 (both measured from the normal = the dashed axis)
    ang = math.degrees(math.atan2(-d[1], -d[0])) if False else math.degrees(math.atan2(d[1], d[0]))
    S.arc(O2[0], O2[1], 58, 180, 180 + ang, 'ink', 2.8, step=2, a=.5, b=.7)
    S.arc(O2[0], O2[1], 58, 180 - ang, 180, 'ink', 2.8, step=2, a=.5, b=.7)
    mid1, mid2 = math.radians(180 + ang / 2), math.radians(180 - ang / 2)
    S.sy(O2[0] + 122 * math.cos(mid1), O2[1] + 122 * math.sin(mid1) + 10, [('θ',)], 29, step=2, a=.5, b=.7)
    S.sy(O2[0] + 122 * math.cos(mid2), O2[1] + 122 * math.sin(mid2) + 12, [('θ', '', '′')], 29, step=2, a=.5, b=.7)
    # image
    S.ob(I[0], Ay, hpx, 'img', d=True, step=2, a=.86, b=1)
    S.tx(I[0], Ay + 38, 'وێنە', 25, c='img', step=2, a=.86, b=1)
    S.tx(Mx + 24, 34, 'پشت ئاوێنە', 23, al='l', c='guide', step=0)
    S.tx(Mx - 24, 34, 'ڕووی ئاوێنە', 23, al='r', c='guide', step=0)
    if dims:
        S.dm(T[0], 80, Mx, 80, 'ink', 2.4, step=2, a=.86, b=1)
        S.ln(T[0], 80, T[0], Ay, 'guide', 1.8, d=[5, 5], step=2, a=.86, b=1)
        S.sy((T[0] + Mx) / 2, 68, [('p',)], 27, step=2, a=.86, b=1)
        S.dm(Mx, 80, I[0], 80, 'ink', 2.4, step=2, a=.86, b=1)
        S.ln(I[0], 80, I[0], Ay, 'guide', 1.8, d=[5, 5], step=2, a=.86, b=1)
        S.sy((I[0] + Mx) / 2, 68, [('q',)], 27, step=2, a=.86, b=1)
        S.sy(T[0] - 34, T[1] + hpx / 2 + 8, [('h',)], 27, step=0)
        S.sy(I[0] + 34, I[1] + hpx / 2 + 8, [('h', '', '′')], 27, step=2, a=.86, b=1)
    if cap:
        S.cap(W / 2, H + 34, cap[0], cap[1], lab=(cap[2] if len(cap) > 2 else None), z=28, t=22, lh=34)
    return S.to_dict()


# =========================================================================== reflection from a surface: a smooth and a rough one
def surface_fig(rough, W=520, H=330, cap=None):
    S = Sc(W, H + (0 if cap is None else 90))
    S.clip = (4, 4, W - 4, H - 4)
    y0 = 252
    K = .75                                    # dx / dy of the falling rays
    if rough:
        import random
        rnd = random.Random(7)
        pts = [(4, y0)]
        x = 4
        while x < W - 40:
            x += 34
            pts.append((x, y0 + rnd.choice([-18, -8, 8, 16, 0])))
        pts.append((W - 4, y0))
        S.pl(pts + [(W - 4, H - 4), (4, H - 4)], f='#cfe4f7', c=None, z=True)
        S.pl(pts, f=None, c='#2457d6', w=4.5)
    else:
        S.pl([(4, y0), (W - 4, y0), (W - 4, H - 4), (4, H - 4)], f='#cfe4f7', c=None, z=True)
        S.ln(4, y0, W - 4, y0, '#2457d6', 5)
    S.tx(W - 16, H - 22, 'ڕووی زبر و ناهەموار' if rough else 'ڕووی سافی ئاوێنەیی', 24, al='r', c='guide')
    din = norm((K, 1))
    for k, x0 in enumerate([47, 115, 183, 251], 1):
        if rough:
            def surf(xx):
                for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                    if xa <= xx <= xb:
                        return ya + (yb - ya) * (xx - xa) / (xb - xa), (xb - xa, yb - ya)
                return y0, (1, 0)
            hx = x0 + K * (y0 - 14)
            for _ in range(40):
                hy, tang = surf(hx)
                hx = x0 + K * (hy - 14)
            hy, tang = surf(hx)
            n = norm((tang[1], -tang[0]))
            if n[1] > 0:
                n = (-n[0], -n[1])
            dd = din[0] * n[0] + din[1] * n[1]
            dr = (din[0] - 2 * dd * n[0], din[1] - 2 * dd * n[1])
        else:
            hx = x0 + K * (y0 - 14)
            hy = y0
            dr = (din[0], -din[1])
        start = (x0, 14)
        end = (hx + dr[0] * 150, hy + dr[1] * 150)
        S.ray([start, (hx, hy)], k, 'ray', 3.6, b=.5)
        S.ray([(hx, hy), end], k, 'ray', 3.6, a=.5, b=.95)
    if cap:
        S.cap(W / 2, H + 30, cap[0], cap[1], z=26, t=21, lh=31)
    return S.to_dict()


# =========================================================================== the law of reflection
def reflect_fig(W=520, H=360):
    S = Sc(W, H)
    O = (W / 2, 262)
    S.pm(40, O[1], W - 40, O[1], back=1)
    S.ln(O[0], 36, O[0], O[1] + 40, 'guide', 2.4, d=[8, 7])
    S.tx(O[0], O[1] + 74, 'ستوون', 22, c='guide')
    th = 38
    r = 210
    A = (O[0] - r * math.sin(math.radians(th)), O[1] - r * math.cos(math.radians(th)))
    B = (O[0] + r * math.sin(math.radians(th)), O[1] - r * math.cos(math.radians(th)))
    S.ray([A, O], 1, 'ray', 3.8, b=.9)
    S.ray([O, B], 2, 'ray', 3.8, b=.9)
    S.arc(O[0], O[1], 78, 270 - th, 270, 'ink', 2.8, step=1, a=.85, b=1)
    S.arc(O[0], O[1], 78, 270, 270 + th, 'ink', 2.8, step=2, a=.85, b=1)
    S.sy(O[0] - 56, O[1] - 98, [('θ',)], 31, step=1, a=.85, b=1)
    S.sy(O[0] + 52, O[1] - 98, [('θ', '', '′')], 31, step=2, a=.85, b=1)
    S.tx(A[0] - 6, A[1] - 12, 'تیشکی لێدان', 22, al='r', c='ray', step=0)
    S.tx(B[0] + 6, B[1] - 12, 'تیشکی دانەوە', 22, al='l', c='ray', step=0)
    return S.to_dict()


# =========================================================================== refraction at a boundary
def _bis(u, v, r):
    """the point at distance r from the origin along the bisector of the unit vectors u and v"""
    w = (u[0] + v[0], u[1] + v[1])
    n = math.hypot(*w) or 1
    return (w[0] / n * r, w[1] / n * r)


def interface_fig(n1, n2, th, upper='هەوا', lower='شووشە', fill='glass', reflect=True, from_below=False, W=430, H=470, cap=None,
                  names=('i', 'r'), rays_len=250, show_n=False, normal_label='ستوون', tag=None, tag2=None, show_refl_angle=False, rlab=None, top_fill=False):
    """n1: the index of the medium the light comes from, n2: of the other one; th: angle of incidence (degrees)"""
    S = Sc(W, H + (0 if cap is None else 84))
    S.clip = (4, 4, W - 4, H - 4)
    Hs = H / 2
    O = (W / 2, Hs)
    if top_fill:
        S.sl(0, 0, W, Hs, fill, edge=0)
        S.ln(0, Hs, W, Hs, '#4a6c99', 2.6)
    else:
        S.sl(0, Hs, W, H - Hs, fill)
    S.ln(O[0], 26, O[0], H - 20, 'guide', 2.4, d=[9, 7])
    S.tx(O[0] + 12, H - 22, normal_label, 22, al='l', c='guide')
    S.tx(14, Hs - 14, upper, 25, al='l')
    S.tx(14, Hs + 34, lower, 25, al='l')
    s = n1 * math.sin(math.radians(th)) / n2
    tir = s > 1
    th_t = None if tir else math.degrees(math.asin(s))
    sg = -1                                    # the incident ray comes from the left
    sy_ = 1 if from_below else -1             # y direction of the incident side (down when the light comes from below)
    uv = lambda t, side: (math.sin(math.radians(t)) * side[0], side[1] * math.cos(math.radians(t)))
    din = (sg * math.sin(math.radians(th)), sy_ * math.cos(math.radians(th)))        # from O to the start of the incident ray
    drf = (-sg * math.sin(math.radians(th)), sy_ * math.cos(math.radians(th)))       # reflected ray
    A = (O[0] + din[0] * rays_len, O[1] + din[1] * rays_len)
    R = (O[0] + drf[0] * rays_len, O[1] + drf[1] * rays_len)
    nrm_in = (0, sy_)
    S.ray([A, O], 1, 'ray', 3.9, b=.9)
    ra = 84
    a0 = math.degrees(math.atan2(din[1], din[0]))
    an = math.degrees(math.atan2(nrm_in[1], nrm_in[0]))
    lo, hi = sorted((a0, an))
    if hi - lo > 180:
        lo, hi = hi, lo + 360
    S.arc(O[0], O[1], ra, lo, hi, 'ink', 2.8, step=1, a=.85, b=1)
    pb = _bis(din, nrm_in, ra + 34 + (6 if th < 35 else 0))
    S.sy(O[0] + pb[0], O[1] + pb[1] + 10, [('θ', names[0])], 29, step=1, a=.85, b=1)
    if not tir:
        dt = (-sg * math.sin(math.radians(th_t)), -sy_ * math.cos(math.radians(th_t)))
        Tt = (O[0] + dt[0] * rays_len, O[1] + dt[1] * rays_len)
        S.ray([O, Tt], 2, 'ray', 3.9, b=.9)
        nrm_t = (0, -sy_)
        a1 = math.degrees(math.atan2(dt[1], dt[0]))
        an2 = math.degrees(math.atan2(nrm_t[1], nrm_t[0]))
        lo, hi = sorted((a1, an2))
        if hi - lo > 180:
            lo, hi = hi, lo + 360
        S.arc(O[0], O[1], ra, lo, hi, 'ink', 2.8, step=2, a=.85, b=1)
        pb = _bis(dt, nrm_t, ra + 34 + (6 if th_t < 35 else 0))
        S.sy(O[0] + pb[0], O[1] + pb[1] + 10, [('θ', names[1])], 29, step=2, a=.85, b=1)
    if reflect:
        S.ray([O, R], 2 if tir else 3, 'ray', 2.8 if not tir else 3.9, b=.9)
        if show_refl_angle:
            a2 = math.degrees(math.atan2(drf[1], drf[0]))
            lo, hi = sorted((a2, an))
            if hi - lo > 180:
                lo, hi = hi, lo + 360
            S.arc(O[0], O[1], ra, lo, hi, 'ink', 2.8, step=2, a=.85, b=1)
            pb = _bis(drf, nrm_in, ra + 34)
            S.sy(O[0] + pb[0], O[1] + pb[1] + 10, [('θ', rlab or 'r')], 29, step=2, a=.85, b=1)
    if tag:
        S.tx(W - 16, H - 22, tag, 27, al='r')
    if tag2:
        S.sy(W - 16, 40, tag2, 26, al='r')
    if cap:
        S.cap(W / 2, H + 30, cap[0], cap[1], lab=(cap[2] if len(cap) > 2 else None), z=26, t=21, lh=31)
    return S.to_dict()


def tir_fig(W=520, H=470, n1=1.5, n2=1.0, upper='هەوا', lower='شووشە', fill='glass', angles=None, lab=None):
    """light going from the dense medium (below) to the thin one (above): rays at growing angles; at the critical angle
    the refracted ray skims the boundary, beyond it all the light is reflected"""
    thc = math.degrees(math.asin(n2 / n1))
    angs = angles or [round(thc * .62), round(thc), round(thc + 12)]
    S = Sc(W, H + 4)
    S.clip = (4, 4, W - 4, H - 4)
    Hs = H * .42
    O = (W / 2, Hs)
    S.sl(0, Hs, W, H - Hs, fill)
    S.ln(O[0], 26, O[0], H - 20, 'guide', 2.4, d=[9, 7])
    S.tx(O[0] + 12, H - 22, 'ستوون', 22, al='l', c='guide')
    S.tx(14, Hs - 14, upper, 25, al='l')
    S.tx(14, Hs + 36, lower, 25, al='l')
    L = 290
    for k, th in enumerate(angs, 1):
        din = (-math.sin(math.radians(th)), math.cos(math.radians(th)))
        A = (O[0] + din[0] * L, O[1] + din[1] * L)
        R = (O[0] - din[0] * L, O[1] + din[1] * L)
        S.ray([A, O], k, 'ray', 3.9, b=.9)
        s = n1 * math.sin(math.radians(th)) / n2
        if s < 1:
            tt = math.degrees(math.asin(s))
            T_ = (O[0] + math.sin(math.radians(tt)) * 200, O[1] - math.cos(math.radians(tt)) * 200)
            S.ray([O, T_], k, 'ray', 3.9, b=.9)
            S.ray([O, R], k, 'ray', 2.2, b=.9, a=.1)
        elif abs(s - 1) < 1e-6:
            S.ray([O, (O[0] + 240, O[1])], k, 'ray', 3.9, b=.9)
            S.ray([O, R], k, 'ray', 2.4, b=.9, a=.1)
        else:
            S.ray([O, R], k, 'ray', 3.9, b=.9)
        S.bd(A[0] + 18 + 28 * 0, A[1] - 26, k, 'ray', step=k, a=0, b=.14)
    S.sy(O[0] + 30, O[1] - 8, [('θ', 'c')], 29, step=2, a=.5, b=1, c='ink') if False else None
    return S.to_dict()


# =========================================================================== parallel beams through a lens (focal points)
def lens_beams_fig(kind, W=560, H=330, f=150, both=False, labels=False, title=None):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    if title:
        S.tx(W - 16, 36, title, 28, al='r')
    if labels:
        S.tx(24, 34, 'تیشکی هاوتەریب', 24, al='l', c='guide')
    Ay = H / 2
    Lx = W / 2
    S.ln(20, Ay, W - 20, Ay, 'axis', 3)
    S.ls(Lx, Ay - 130, Ay + 130, kd=kind, t=15 if kind == 'v' else 17)
    Fl, Fr = (Lx - f, Ay), (Lx + f, Ay)
    for pnt in (Fl, Fr):
        S.dot(pnt[0], pnt[1], 'ink', 5.5)
        S.sy(pnt[0], Ay + 36, [('F',)], 27, hl=1)
    hs = [-96, -56, -22, 22, 56, 96]
    for step, side in (((1, 'L'), (2, 'R')) if both else ((1, 'L'),)):
        for h in hs:
            y = Ay + h
            if side == 'L':
                a = (24, y)
                if kind == 'v':
                    d = norm(sub(Fr, (Lx, y)))
                    r = [a, (Lx, y), _ext((Lx, y), d, Lx + f + 60)]
                    S.ray(r, step, 'ray', 3.2, na=False, e=False)
                else:
                    d = norm(sub((Lx, y), Fl))
                    r = [a, (Lx, y), _ext((Lx, y), d, W - 24)]
                    S.ray(r, step, 'ray', 3.2)
                    S.ray([(Lx, y), Fl], step, 'ray', 2.6, d=[8, 6], a=.78, b=1, na=True)
            else:
                a = (W - 24, y)
                if kind == 'v':
                    d = norm(sub(Fl, (Lx, y)))
                    r = [a, (Lx, y), _ext((Lx, y), d, Lx - f - 60)]
                    S.ray(r, step, 'ray', 3.2)
                else:
                    d = norm(sub((Lx, y), Fr))
                    r = [a, (Lx, y), _ext((Lx, y), d, 24)]
                    S.ray(r, step, 'ray', 3.2)
                    S.ray([(Lx, y), Fr], step, 'ray', 2.6, d=[8, 6], a=.78, b=1, na=True)
    return S.to_dict()


# =========================================================================== spherical mirror: parallel rays and where they meet
def aberration_fig(parabolic, W=640, H=470):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    Ay = H / 2
    R = 330.0
    Mx = W - 36
    Cc = (Mx - R, Ay)
    F = (Mx - R / 2, Ay)
    S.ln(16, Ay, W - 16, Ay, 'axis', 3)
    if parabolic:
        fl = R / 2                      # a parabola with its focus at F:  x = Mx - y^2 / (4 f)
        pts = [(Mx - (y * y) / (4 * fl), Ay + y) for y in range(-190, 191, 10)]
        S.pl(pts, c='mir', w=5.5)
        for y in range(-190, 191, 24):
            x = Mx - (y * y) / (4 * fl)
            S.ln(x, Ay + y, x + 14, Ay + y + 10, 'ink', 2.4)
    else:
        ang = math.degrees(math.asin(190 / R))
        S.mr(Cc[0], Cc[1], R, 0, ang, back=1)
    S.dot(F[0], F[1], 'ink', 5.5)
    S.sy(F[0], Ay + 38, [('F',)], 28, hl=1)
    if not parabolic:
        S.dot(Cc[0], Cc[1], 'ink', 5.5)
        S.sy(Cc[0], Ay + 38, [('C',)], 28, hl=1)
    hs = [-176, -140, -104, -70, -42, -18, 18, 42, 70, 104, 140, 176]
    for h in hs:
        y = Ay + h
        step = 1 if abs(h) > 60 else 2
        if parabolic:
            hx = Mx - (h * h) / (4 * (R / 2))
            dr = norm(sub(F, (hx, y)))
            end = _ext((hx, y), dr, F[0] - 100)
            S.ray([(24, y), (hx, y), end], step, 'ray', 3.1)
        else:
            Hh = circle_hit_safe((0, y), (1, 0), Cc, R)
            n = norm(sub(Cc, Hh))
            dot = n[0]
            dr = (1 - 2 * dot * n[0], -2 * dot * n[1])
            tx_ = Hh[0] + dr[0] * ((Ay - Hh[1]) / dr[1]) if abs(dr[1]) > 1e-9 else F[0]      # where it crosses the axis
            end = _ext(Hh, dr, tx_ - 90)
            S.ray([(24, y), Hh, end], step, 'ray', 3.1)
    if not parabolic:
        S.tx(W - 24, 34, 'تیشکە دووری لە تەوەر: دەگەڕێتەوە لە F نزیکتر', 22, al='r', c='guide', step=1, a=.6, b=1) if False else None
    S.tx(24, 34, 'ئاوێنەی بازنەیی (گۆیی)' if not parabolic else 'ئاوێنەی پاڕابۆڵی', 25, al='l')
    return S.to_dict()


def circle_hit_safe(p, d, c, R):
    from scene_lib import circle_hit
    return circle_hit(p, d, c, R, far=True)


# =========================================================================== air / oil / water  (two boundaries)
def layers_fig(th_mid=20, n=(1.0, 1.48, 1.33), names=('هەوا', 'ڕۆنی کەتان', 'ئاو'), fills=('', 'oil', 'water'), W=430, H=500):
    S = Sc(W, H)
    S.clip = (4, 4, W - 4, H - 4)
    y1, y2 = 150, 290
    xo = W / 2
    S.sl(0, y1, W, y2 - y1, fills[1])
    S.sl(0, y2, W, H - y2 - 4, fills[2])
    S.ln(xo, 18, xo, H - 18, 'guide', 2.4, d=[9, 7])
    S.tx(xo + 12, H - 14, 'ستوون', 22, al='l', c='guide')
    S.tx(14, 40, names[0], 26, al='l')
    S.tx(14, y1 + 40, names[1], 26, al='l')
    S.tx(14, y2 + 40, names[2], 26, al='l')
    t2 = math.radians(th_mid)
    t1 = math.asin(n[1] * math.sin(t2) / n[0])
    t3 = math.asin(n[1] * math.sin(t2) / n[2])
    O1 = (xo + 40, y1)
    # the incident ray comes from the upper left
    A = (O1[0] - (y1 - 14) * math.tan(t1), 14)
    O2 = (O1[0] + (y2 - y1) * math.tan(t2), y2)
    E = (O2[0] + (H - 10 - y2) * math.tan(t3), H - 10)
    S.ray([A, O1], 1, 'ray', 3.9, b=.9)
    S.ray([O1, O2], 2, 'ray', 3.9, b=.9)
    S.ray([O2, E], 3, 'ray', 3.9, b=.9)
    # dashed normals through the two points
    S.ln(O1[0], y1 - 70, O1[0], y1 + 70, 'guide', 2.2, d=[8, 6])
    S.ln(O2[0], y2 - 60, O2[0], y2 + 70, 'guide', 2.2, d=[8, 6])
    S.arc(O1[0], O1[1], 70, 270 - math.degrees(t1), 270, 'ink', 2.8, step=1, a=.85, b=1)
    S.sy(O1[0] - 36, O1[1] - 82, [('θ', '1')], 29, step=1, a=.85, b=1)
    S.arc(O1[0], O1[1], 64, 90 - th_mid, 90, 'ink', 2.8, step=2, a=.85, b=1)
    S.sy(O1[0] + 44, O1[1] + 98, [(str(th_mid) + '°',)], 27, step=2, a=.85, b=1)
    S.arc(O2[0], O2[1], 60, 90 - math.degrees(t3), 90, 'ink', 2.8, step=3, a=.85, b=1)
    S.sy(O2[0] + 44, O2[1] + 92, [('θ', '2')], 29, step=3, a=.85, b=1)
    return S.to_dict()
