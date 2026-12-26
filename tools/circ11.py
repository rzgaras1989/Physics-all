"""electric circuits as data: nodes on a grid + edges with a component; drawn with the scene engine (with charges drifting round the loop)."""
import math
from scene_lib import Sc
from fig11lib import parts, C, autofit

INK = 'ink'


class Ckt(Sc):
    def __init__(self, W, H, nodes, D=1.6):
        super().__init__(W, H, D)
        self.nd = nodes
        self.per = True

    def N(self, k): return self.nd[k] if isinstance(k, str) else k

    def lab(self, x, y, s, z=30, al=None, c='ink', step=0):
        return self.sy(x, y, parts(s), z=z, al=al, c=c, step=step)

    # --- symbols, drawn between (x1,y1)-(x2,y2) which are horizontal or vertical
    def edge(self, a, b, kind='W', label=None, lside=None, step=0, c=INK, pol=1, lz=30, size=None, lbl2=None, open_=True):
        (x1, y1), (x2, y2) = self.N(a), self.N(b)
        horiz = abs(y1 - y2) < 1e-6
        L = abs(x2 - x1) if horiz else abs(y2 - y1)
        sgn = (1 if x2 >= x1 else -1) if horiz else (1 if y2 >= y1 else -1)
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        w = 4.2
        def pt(s, d):      # s along the edge from centre, d across
            return (cx + (s * sgn if horiz else d), cy + (d if horiz else s * sgn))
        def wire(s0, s1): self.ln(*pt(s0, 0), *pt(s1, 0), c=c, w=w, step=step)
        if kind == 'W':
            self.ln(x1, y1, x2, y2, c=c, w=w, step=step); half = 0
        elif kind == 'R':
            sz = size or 84; half = sz / 2; n = 6; amp = 13
            wire(-L / 2, -half); wire(half, L / 2)
            pts = [pt(-half, 0)]
            for i in range(n):
                s = -half + (i + .5) * sz / n
                pts.append(pt(s, amp * (1 if i % 2 == 0 else -1)))
            pts.append(pt(half, 0))
            self.pl(pts, c=c, w=w, step=step)
        elif kind == 'B':                      # battery; pol=1: the long plate (+) is on the far side (towards b)
            half = 12; wire(-L / 2, -half); wire(half, L / 2)
            self.ln(*pt(-half, -26), *pt(-half, 26), c=c, w=w, step=step) if pol < 0 else self.ln(*pt(-half, -15), *pt(-half, 15), c=c, w=w + 3, step=step)
            self.ln(*pt(half, -15), *pt(half, 15), c=c, w=w + 3, step=step) if pol < 0 else self.ln(*pt(half, -26), *pt(half, 26), c=c, w=w, step=step)
        elif kind == 'L':                      # bulb: a ring with a filament in it
            r = size or 26; half = r; wire(-L / 2, -half); wire(half, L / 2)
            self.ci(*pt(0, 0), r, f='rgba(255,226,120,.5)', c=c, w=3.6, step=step)
            zz = [pt(-r * .78, 0)]
            for i in range(5):
                zz.append(pt(-r * .78 + (i + .5) * r * 1.56 / 5, 9 * (1 if i % 2 == 0 else -1)))
            zz.append(pt(r * .78, 0))
            self.pl(zz, c=c, w=3.4, step=step)
        elif kind == 'C':                      # a capacitor: two plates
            half = 12; wire(-L / 2, -half); wire(half, L / 2)
            for q in (-half, half): self.ln(*pt(q, -30), *pt(q, 30), c=c, w=w + 2, step=step)
        elif kind == 'AC':                     # a source drawn as a ring with two bars
            r = size or 30; half = r; wire(-L / 2, -half); wire(half, L / 2)
            self.ci(*pt(0, 0), r, f=None, c=c, w=3.6, step=step)
            self.ln(*pt(-6, -17), *pt(-6, 17), c=c, w=4, step=step); self.ln(*pt(6, -17), *pt(6, 17), c=c, w=4, step=step)
        elif kind == 'S':                      # switch (open_ = True: the blade is up)
            half = 26; wire(-L / 2, -half); wire(half, L / 2)
            self.dot(*pt(-half, 0), c=c, r=6, step=step); self.dot(*pt(half, 0), c=c, r=6, step=step)
            if open_: self.ln(*pt(-half, 0), *pt(half - 6, -30), c=c, w=w, step=step)
            else: self.ln(*pt(-half, 0), *pt(half, 0), c=c, w=w, step=step)
        elif kind == 'A':                      # ammeter / voltmeter circle
            r = size or 24; half = r; wire(-L / 2, -half); wire(half, L / 2)
            self.ci(*pt(0, 0), r, f=None, c=c, w=3.4, step=step); self.tx(*pt(0, 8), label or 'A', z=26, f='e', step=step)
            return
        if label:
            side = lside or (-1 if horiz else 1)         # horizontal: label above (-1 = up in screen) ; vertical: to the right (+1)
            off = 36
            lines = label.split('\n')
            lh = lz * 1.12 * 1.22
            if horiz:
                for i, ln_ in enumerate(lines):          # the lines are stacked away from the wire
                    yy = cy + side * (off - 2) + (12 if side > 0 else 0) + side * (len(lines) - 1 - i) * lh * (1 if side < 0 else -1) * (1 if side < 0 else 1)
                    if side > 0: yy = cy + (off - 2) + 12 + i * lh
                    else: yy = cy - (off - 2) - (len(lines) - 1 - i) * lh
                    self.lab(cx, yy, ln_, z=lz, step=step)
            else:
                for i, ln_ in enumerate(lines):
                    self.lab(cx + side * (off + 6), cy + 10 + (i - (len(lines) - 1) / 2) * lh, ln_, z=lz, al='l' if side > 0 else 'r', step=step)

    def loop(self, keys, T=7, n=16, c='#2457d6', step=0):
        pts = [self.N(k) for k in keys]
        flat = [v for p in pts for v in p]
        return self.add('cur', step, p=flat, n=n, T=T, r=5.5, c=c)

    def cur(self, keys, T=6, n=8): return self.loop(keys, T=T, n=n)

    def junction(self, k, step=0): self.dot(*self.N(k), c=INK, r=7, step=step)


def _td(self):
    autofit(self, m=14)
    return Sc.to_dict(self)


Ckt.to_dict = _td
