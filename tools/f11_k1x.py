"""grade 11, part 1: figures that are redrawn only for the PRINTED / Word book (export_data.py -> layout11.py):
the same drawings as in the app, but laid out two to a row so a page holds more."""
from scene_lib import Sc
from fig11lib import parts
from f11_k1 import Plot, smooth, _num, _ruler, RD


def f_k1_03_grid():
    """table 1-1 in two columns: positive displacements on the right, negative ones on the left; every example shows the ruler, the
    pink bar, the distance and the displacement (the end state of the animated panel of the app)"""
    S = Sc(700, 770, 1.7)
    S.w = 650
    S.pl([(0, 0), (700, 0), (700, 770), (0, 770)], f='#d6ecf8', c='#d6ecf8', w=1, z=True)
    S.tx(350, 46, 'خشتەی 1-1   لادانە پۆزەتیڤ و نێگەتیڤەکان', z=28)
    ex = [((0, 100, 10), (80, 10), 80, 10, '+', 70),
          ((0, 20, 2), (12, 3), 12, 3, '+', 9),
          ((-25, 25, 5), (6, -10), 6, -10, '+', 16),
          ((0, 100, 10), (20, 80), 20, 80, '−', 60),
          ((0, 20, 2), (0, 15), 0, 15, '−', 15),
          ((-25, 25, 5), (-20, -10), -20, -10, '−', 10)]
    cols = ((360, 'پۆزەتیڤ', '#2e8b3a', 0), (10, 'نێگەتیڤ', '#c0392b', 3))
    CW = 330
    y = 74
    for cx0, nm, col, base in cols:
        S.pl([(cx0, y), (cx0 + CW, y), (cx0 + CW, y + 40), (cx0, y + 40)], f=col, c=col, w=1, z=True)
        S.tx(cx0 + CW / 2, y + 30, nm, z=26, c='#ffffff')
    for r in range(3):
        y0 = 130 + r * 210
        for cx0, nm, col, base in cols:
            lo, hi, lab = ex[base + r][0]; (xf, xi) = ex[base + r][1]
            vf, vi, sg, mag = ex[base + r][2], ex[base + r][3], ex[base + r][4], ex[base + r][5]
            ox, w = cx0 + 8, CW - 16
            pos = lambda v: ox + 14 + (v - lo) / (hi - lo) * (w - 28)
            S.ar(pos(xi), y0 + 12, pos(xf), y0 + 12, c='ink', w=3.4, h=14)
            S.ln(pos(xi), y0 + 46, pos(xf), y0 + 46, c='#f2a29b', w=16)
            S.ci(pos(xf), y0 + 46, 11, f='#e0403a', c='#8a1a14', w=1.6)
            _ruler(S, ox + 14, y0 + 62, w - 28, lo, hi, lab, z=12.5)
            S.ln(pos(xi), y0 + 96, pos(xi), y0 + 114, c='ink', w=2); S.ln(pos(xf), y0 + 96, pos(xf), y0 + 114, c='ink', w=2)
            S.sy(pos(xi), y0 + 138, parts('x_i'), z=21); S.sy(pos(xf), y0 + 138, parts('x_f'), z=21)
            cc = cx0 + CW / 2
            R = cx0 + CW - 12
            S.tx(R, y0 + 168, 'دووری', z=21, al='r'); S.sy(R - 62, y0 + 168, parts('%d {cm}' % mag), z=21, al='r', c='#b8860b')
            R2 = cx0 + CW / 2 - 8
            S.tx(R2, y0 + 168, 'لادان', z=21, al='r', c='#2e6fb5'); S.sy(R2 - 58, y0 + 168, parts('%s%d {cm}' % (sg, mag)), z=21, al='r', c='#2e6fb5')
            def n(v): return ('−' + str(-v)) if v < 0 else str(v)
            eq = 'Δx = %s {cm} − %s {cm} = %s%d {cm}' % (n(vf), ('(' + n(vi) + ')') if vi < 0 else n(vi), sg, mag)
            S.sy(cc, y0 + 196, parts(eq.replace('(−', '(−')), z=18)
    return S


def _runner(d, nm):
    S = Sc(540, 420, 1.7)
    S.w = 460
    y0 = 6; ox = 100
    S.pl([(8, y0), (532, y0), (532, y0 + 408), (8, y0 + 408)], f='#efe3c8', c='#cdb98e', w=1.5, z=True)
    P = Plot(S, ox, y0 + 330, 400, 230, 0, 62, 0, 3000, xt=[0, 10, 20, 30, 40, 50, 60], yt=[0, 500, 1000, 1500, 2000, 2500, 3000], fmt='{:g}', tz=17)
    P.curve(smooth(d, 6), w=3.8); P.dots(d, r=5)
    S.tx(ox + 205, y0 + 388, 'کات', z=22); S.sy(ox + 250, y0 + 388, parts('({min})'), z=22, al='l')
    S.tx(500, y0 + 34, nm, z=26, al='r'); S.tx(30, y0 + 76, 'لادان', z=22, al='l'); S.sy(98, y0 + 76, parts('({m})'), z=22, al='l')
    return S


DA = [(0, 0), (5, 200), (10, 520), (15, 800), (20, 880), (25, 1200), (30, 1600), (35, 1900), (40, 2080), (45, 1800), (50, 1380), (55, 1480), (60, 1600)]
DB = [(0, 50), (5, 150), (10, 180), (15, 620), (20, 920), (25, 960), (30, 1150), (35, 1380), (40, 1730), (45, 1870), (50, 2230), (55, 2520), (60, 2680)]


def f_k1_09_a(): return _runner(DA, 'ناسک (أ)')
def f_k1_09_b(): return _runner(DB, 'ناسک (ب)')
