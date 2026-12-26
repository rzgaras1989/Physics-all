"""helpers for the grade-11 figures: vector diagrams in data coordinates, labels with subscripts, axes and graphs."""
import math, re
from scene_lib import Sc

C = dict(ink='ink', pur='#7c3aed', brn='#a06a06', red='#d11524', blu='#2457d6', grn='#12963b', org='#ea8a1c', cy='#0e9ab5',
         pink='#db2777', gry='#6b7a93', navy='#1e3a8a', blk='#111827')


def parts(s):
    """'Δx = 7.5 {m}', 'd_tot', 'v_{y,i}' -> parts for Sc.sy: [main, sub, sup, upright]"""
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == '{':
            j = s.index('}', i)
            out.append([s[i + 1:j], None, None, 1]); i = j + 1; continue
        if ch == '_':
            if s[i + 1] == '{':
                j = s.index('}', i); sub = s[i + 2:j]; i = j + 1
            else:
                m = re.match(r'[^\s=,\)\(]+', s[i + 1:]); sub = m.group(0); i += 1 + len(sub)
            if out: out[-1][1] = sub
            continue
        if ch == '^':
            if s[i + 1] == '{':
                j = s.index('}', i); sup = s[i + 2:j]; i = j + 1
            else:
                sup = s[i + 1]; i += 2
            if out: out[-1][2] = sup
            continue
        m = re.match(r'[0-9][0-9.,]*', s[i:])
        if m:
            out.append([m.group(0), None, None, 1]); i += len(m.group(0)); continue
        out.append([ch, None, None, 1 if (ch in 'ΔΩ' or not (ch.isalpha() and ch.isascii() or 'Α' <= ch <= 'ω')) else None]); i += 1
    return [[p[0], p[1], p[2]] + ([p[3]] if p[3] else []) if p[3] else [p[0], p[1], p[2]] for p in out]


class VF(Sc):
    """a figure whose items are placed in data coordinates (x right, y UP); the box is fitted to the canvas"""
    def __init__(self, W, H, box, pad=34, D=1.8):
        super().__init__(W, H, D)
        x0, y0, x1, y1 = box
        self.k = min((W - 2 * pad) / (x1 - x0), (H - 2 * pad) / (y1 - y0))
        self.ox = (W - (x1 - x0) * self.k) / 2 - x0 * self.k
        self.oy = (H + (y1 - y0) * self.k) / 2 + y0 * self.k

    def P(self, x, y):
        return (self.ox + x * self.k, self.oy - y * self.k)

    # labels (pixel offsets dx, dy from the data point)
    def lab(self, p, s, dx=0, dy=0, z=30, c='ink', al=None, step=0, **kw):
        x, y = self.P(*p)
        return self.sy(x + dx, y + dy, parts(s), z=z, al=al, c=c, step=step, **kw)

    def vec(self, a, b, c='ink', w=6, d=None, step=1, h=None, **kw):
        (x1, y1), (x2, y2) = self.P(*a), self.P(*b)
        return self.ar(x1, y1, x2, y2, c=C.get(c, c), w=w, d=d, h=h or 20, step=step, **kw)

    def seg(self, a, b, c='ink', w=3, d=None, step=0, **kw):
        (x1, y1), (x2, y2) = self.P(*a), self.P(*b)
        return self.ln(x1, y1, x2, y2, c=C.get(c, c), w=w, d=d, step=step, **kw)

    def dim(self, a, b, c='ink', w=2.4, step=0):
        (x1, y1), (x2, y2) = self.P(*a), self.P(*b)
        return self.dm(x1, y1, x2, y2, c=C.get(c, c), w=w, step=step)

    def angle(self, o, a0, a1, r, s=None, c='ink', step=1, dx=0, dy=0, z=30, w=3):
        """an arc round data point o from angle a0 to a1 (degrees, anticlockwise, y up) with a label"""
        x, y = self.P(*o)
        self.arc(x, y, r, -a1, -a0, c=C.get(c, c), w=w, step=step)
        if s:
            am = math.radians((a0 + a1) / 2)
            cx, sx = math.cos(am), math.sin(am)
            al = 'l' if cx > 0.35 else ('r' if cx < -0.35 else None)
            rr = r + 12
            self.sy(x + rr * cx + dx, y - rr * sx + dy + (z * 0.36 if abs(sx) < 0.8 else (z * 0.9 if sx < 0 else 0)), parts(s), z=z, al=al, c=C.get(c, c), step=step)

    def vl(self, a, b, s, side=1, off=26, z=32, c='ink', step=0, shift=0.5, **kw):
        """a label for the vector a->b placed on one side (+1 = left of the direction of travel on screen, -1 = right)"""
        (x1, y1), (x2, y2) = self.P(*a), self.P(*b)
        mx, my = x1 + (x2 - x1) * shift, y1 + (y2 - y1) * shift
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1
        nx, ny = dy / L * side, -dx / L * side          # screen normal (y down)
        n = sum(0.52 if ch.isalnum() or ch in '=.' else 0.4 for ch in s.replace('_', '').replace('{', '').replace('}', '')) * z
        hw, hh = n / 2, z * 0.55
        dist = off + abs(nx) * hw + abs(ny) * hh
        cx = mx + nx * dist
        cy = my + ny * dist + z * 0.36
        return self.sy(cx, cy, parts(s), z=z, c=C.get(c, c), step=step, **kw)

    def right(self, corner, d1, d2, size=18, step=0):
        x, y = self.P(*corner)
        d1 = (d1[0], -d1[1]); d2 = (d2[0], -d2[1])
        n1 = math.hypot(*d1) or 1; n2 = math.hypot(*d2) or 1
        a = (x + d1[0] / n1 * size, y + d1[1] / n1 * size)
        b = (x + d1[0] / n1 * size + d2[0] / n2 * size, y + d1[1] / n1 * size + d2[1] / n2 * size)
        c = (x + d2[0] / n2 * size, y + d2[1] / n2 * size)
        self.pl([a, b, c], c='ink', w=2.4, step=step)

    def axes(self, o, xe, ye, xl='x', yl='y', step=0, w=3):
        self.vec(o, xe, 'ink', w=w, step=step, h=16)
        self.vec(o, ye, 'ink', w=w, step=step, h=16)
        self.lab(xe, xl, dx=10, dy=24, z=28, step=step); self.lab(ye, yl, dx=22, dy=10, z=28, step=step)


def _txt_w(it):
    z = it.get('z', 24)
    if it.get('f') == 'y':
        n = sum(len(p[0]) + (0.6 * len(p[1]) if len(p) > 1 and p[1] else 0) for p in it['p'])
    else:
        n = len(it.get('s', ''))
    return n * z * 0.52


def bbox(items):
    x0 = y0 = 1e9; x1 = y1 = -1e9
    def up(x, y):
        nonlocal x0, y0, x1, y1
        x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y)
    for it in items:
        k = it['k']
        if k in ('ln', 'ar', 'dm'): up(it['x1'], it['y1']); up(it['x2'], it['y2'])
        elif k == 'pl':
            p = it['p']
            for i in range(0, len(p), 2): up(p[i], p[i + 1])
        elif k in ('ci', 'dot', 'arc'): r = it.get('r', 6); up(it['x'] - r, it['y'] - r); up(it['x'] + r, it['y'] + r)
        elif k == 'tx':
            w = _txt_w(it); z = it.get('z', 24); al = it.get('al')
            xa = it['x'] if al == 'l' else (it['x'] - w if al == 'r' else it['x'] - w / 2)
            up(xa, it['y'] - z); up(xa + w, it['y'] + z * 0.3)
    return x0, y0, x1, y1


def autofit(sc, m=10):
    x0, y0, x1, y1 = bbox(sc.items)
    W, H = sc.W, sc.H
    for _ in range(3):
        x0, y0, x1, y1 = bbox(sc.items)
        bw, bh = x1 - x0, y1 - y0
        if x0 >= m and y0 >= m and x1 <= W - m and y1 <= H - m: break
        s = min(1.0, (W - 2 * m) / bw, (H - 2 * m) / bh)
        tx = (W - bw * s) / 2 - x0 * s; ty = (H - bh * s) / 2 - y0 * s
        for it in sc.items:
            for a in ('x', 'x1', 'x2', 'cx'):
                if a in it: it[a] = round(it[a] * s + tx, 1)
            for a in ('y', 'y1', 'y2', 'cy'):
                if a in it: it[a] = round(it[a] * s + ty, 1)
            if 'r' in it and it['k'] in ('arc', 'ci'): it['r'] = round(it['r'] * s, 1)
            if 'p' in it and it['k'] in ('pl', 'cur'):
                p = it['p']
                it['p'] = [round(p[i] * s + (tx if i % 2 == 0 else ty), 1) for i in range(len(p))]
    return sc


def block(sc, w):
    return sc


def _td(self):
    autofit(self)
    return Sc.to_dict(self)


VF.to_dict = _td


def ang_of(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def rot(pts, ang, cx, cy, k=1.0):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x * ca - y * sa) * k, cy + (x * sa + y * ca) * k) for x, y in pts]


def plane(S, cx, cy, ang=0, k=1.0, fill='#6b7280', step=0):
    """a top-view aeroplane pointing to the right (ang in screen degrees, clockwise positive), nose at +x"""
    body = [(70, 0), (58, -7), (30, -9), (-50, -7), (-72, -4), (-74, 0), (-72, 4), (-50, 7), (30, 9), (58, 7)]
    wing = [(18, -6), (-8, -88), (-24, -88), (-12, -6)]
    wing2 = [(18, 6), (-8, 88), (-24, 88), (-12, 6)]
    tail = [(-52, -5), (-66, -32), (-74, -32), (-70, -5)]
    tail2 = [(-52, 5), (-66, 32), (-74, 32), (-70, 5)]
    for poly in (wing, wing2, tail, tail2, body):
        S.pl(rot(poly, ang, cx, cy, k), f=fill, c=fill, w=1.5, z=True, step=step)


def person(S, x, y, k=1.0, col='#8e96c4', pose='stand', step=0):
    """a thick-stroke figure; (x, y) = feet centre"""
    w = 14 * k
    S.ln(x, y, x - 2 * k, y - 62 * k, c=col, w=w, step=step)            # legs/torso simplified
    S.ln(x - 2 * k, y - 62 * k, x, y - 118 * k, c=col, w=w * 1.5, step=step)
    S.ci(x + 1 * k, y - 142 * k, 17 * k, f=col, c=col, step=step)
    S.ln(x, y - 110 * k, x + 34 * k, y - 82 * k, c=col, w=w * .7, step=step)
    S.ln(x, y - 110 * k, x - 34 * k, y - 82 * k, c=col, w=w * .7, step=step)
