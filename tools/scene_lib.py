"""Figures made from data: the list of items of a scene (see assets/js/scene.js for how they are drawn and animated).
Coordinates are in the units of the figure (screen coordinates: x to the right, y downwards)."""
import math


def r1(v):
    if isinstance(v, float):
        return round(v, 1)
    if isinstance(v, (list, tuple)):
        return [r1(x) for x in v]
    return v


class Sc:
    def __init__(self, W, H, D=2.2):
        self.W, self.H, self.D = W, H, D
        self.items = []
        self.n = 0
        self.zs = 1.12                 # all lettering is made a little larger than asked
        self.clip = None

    def add(self, k, step=0, **kw):
        d = {'k': k}
        if step:
            d['st'] = step
            self.n = max(self.n, step)
        for a, v in kw.items():
            if v is None:
                continue
            d[a] = r1(v)
        self.items.append(d)
        return d

    # --- basic items
    def ln(self, x1, y1, x2, y2, c='ink', w=3, d=None, step=0, **kw):
        return self.add('ln', step, x1=x1, y1=y1, x2=x2, y2=y2, c=c, w=w, d=d, **kw)

    def ar(self, x1, y1, x2, y2, c='ink', w=3, h=None, step=0, **kw):
        return self.add('ar', step, x1=x1, y1=y1, x2=x2, y2=y2, c=c, w=w, h=h, **kw)

    def dm(self, x1, y1, x2, y2, c='ink', w=2.4, step=0, **kw):
        return self.add('dm', step, x1=x1, y1=y1, x2=x2, y2=y2, c=c, w=w, **kw)

    def pl(self, pts, f=None, c='ink', w=3, z=False, d=None, step=0, **kw):
        flat = [v for p in pts for v in p]
        return self.add('pl', step, p=flat, f=f, c=(0 if c is None else c), w=w, z=(1 if z else None), d=d, **kw)

    def ci(self, x, y, r, f=None, c='ink', w=2.5, step=0, **kw):
        return self.add('ci', step, x=x, y=y, r=r, f=f, c=(0 if c is None else c), w=w, **kw)

    def arc(self, x, y, r, a0, a1, c='ink', w=2.6, d=None, step=0, **kw):
        return self.add('arc', step, x=x, y=y, r=r, a0=a0, a1=a1, c=c, w=w, d=d, **kw)

    def dot(self, x, y, c='ink', r=6, step=0, **kw):
        return self.add('dot', step, x=x, y=y, c=c, r=r, **kw)

    def tx(self, x, y, s, z=24, f='k', al=None, c='ink', step=0, w=None, **kw):
        return self.add('tx', step, x=x, y=y, s=s, z=round(z * self.zs, 1), f=(None if f == 'k' else f), al=al, c=(None if c == 'ink' else c), w=w, **kw)

    def sy(self, x, y, parts, z=26, al=None, c='ink', step=0, **kw):
        return self.add('tx', step, x=x, y=y, f='y', p=[list(p) for p in parts], z=round(z * self.zs, 1), al=al, c=(None if c == 'ink' else c), **kw)

    def ray(self, pts, step, c='ray', w=3.6, d=None, a=None, b=None, e=None, na=None, **kw):
        if getattr(self, 'clip', None):
            pts = clip_poly(pts, self.clip)
            if len(pts) < 2:
                return None
        flat = [v for p in pts for v in p]
        return self.add('ray', step, p=flat, c=c, w=w, d=d, a=a, b=b, e=(1 if e else None), na=(1 if na else None), **kw)

    def bd(self, x, y, s, c='ray', step=0, **kw):
        return self.add('bd', step, x=x, y=y, s=str(s), c=c, **kw)

    def ob(self, x, y, h, c='obj', d=False, step=0, w=None, **kw):
        return self.add('ob', step, x=x, y=y, h=h, c=c, d=(1 if d else None), w=w, **kw)

    def mr(self, cx, cy, R, a0, h, back=1, step=0, **kw):
        return self.add('mr', step, cx=cx, cy=cy, R=R, a0=a0, h=h, back=back, **kw)

    def pm(self, x1, y1, x2, y2, back=1, step=0, **kw):
        return self.add('pm', step, x1=x1, y1=y1, x2=x2, y2=y2, back=back, **kw)

    def ls(self, x, y0, y1, kd='v', t=15, step=0, **kw):
        return self.add('ls', step, x=x, y0=y0, y1=y1, kd=kd, t=t, **kw)

    def sl(self, x, y, w, h, fl='water', edge=None, step=0, **kw):
        return self.add('sl', step, x=x, y=y, w=w, h=h, fl=fl, edge=edge, **kw)

    def ey(self, x, y, z=1, fl=False, step=0, **kw):
        return self.add('ey', step, x=x, y=y, z=z, fl=(1 if fl else None), **kw)

    def cap(self, x, y, no, lines, z=28, t=None, lh=None, step=0, lab=None, **kw):
        return self.add('cap', step, x=x, y=y, no=no, ls=lines, z=z, t=t, lh=lh, lab=lab, **kw)

    def to_dict(self):
        d = {'W': self.W, 'H': self.H, 'n': self.n, 'items': self.items}
        if self.D != 2.2:
            d['D'] = self.D
        for k in ('per', 'rest', 'bg'):
            if getattr(self, k, None) is not None:
                d[k] = getattr(self, k)
        return d


# --- small geometry helpers
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def norm(a):
    l = math.hypot(*a) or 1
    return (a[0] / l, a[1] / l)


def line_x(p1, d1, p2, d2):
    """intersection of the lines p1 + t d1 and p2 + s d2"""
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-9:
        return None
    t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
    return (p1[0] + d1[0] * t, p1[1] + d1[1] * t)


def circle_hit(p, d, c, R, far=True):
    """where the ray p + t d (t > 0) meets the circle (centre c, radius R): the far point (far=True) or the near one"""
    d = norm(d)
    fx, fy = p[0] - c[0], p[1] - c[1]
    b = fx * d[0] + fy * d[1]
    cc = fx * fx + fy * fy - R * R
    disc = b * b - cc
    if disc < 0:
        return None
    s = math.sqrt(disc)
    t = (-b + s) if far else (-b - s)
    return (p[0] + d[0] * t, p[1] + d[1] * t)


def clip_poly(pts, box):
    """cut a poly-line to the rectangle box = (x0, y0, x1, y1): only the first stretch of the line inside the box is kept
    (a light ray never leaves the picture and comes back)"""
    x0, y0, x1, y1 = box
    out = []
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        dx, dy = bx - ax, by - ay
        t0, t1 = 0.0, 1.0
        ok = True
        for pp, qq in ((-dx, ax - x0), (dx, x1 - ax), (-dy, ay - y0), (dy, y1 - ay)):
            if pp == 0:
                if qq < 0:
                    ok = False
                    break
            else:
                t = qq / pp
                if pp < 0:
                    t0 = max(t0, t)
                else:
                    t1 = min(t1, t)
        if not ok or t0 > t1:
            if out:
                break
            continue
        a = (ax + dx * t0, ay + dy * t0)
        b = (ax + dx * t1, ay + dy * t1)
        if not out:
            out.append(a)
        out.append(b)
        if t1 < 1.0:
            break
    return out
