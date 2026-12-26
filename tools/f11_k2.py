"""grade 11, section 2: vector diagrams (displacement / velocity triangles, components)"""
import math
from fig11lib import VF, C, parts
from scene_lib import Sc


def T(X, Y, xl=None, yl=None, hl=None, th=None, cx='ink', cy='pur', ch='brn', W=560, H=380, z=32, dash=None, rt=True, thr=70, hside=None, order=(1, 2, 3), pad=None, thd=(0, 0)):
    """right triangle O -> (X,0) -> (X,Y) (Y<0 = below); labels placed outside the triangle automatically"""
    if abs(Y) < 0.4 * X: Y = (0.4 * X) * (1 if Y > 0 else -1)
    down = Y < 0
    box = (-0.15 * X, min(0, Y) - 0.08 * abs(Y), X * 1.15, max(0, Y) + 0.08 * abs(Y))
    S = VF(W, H, box, pad=pad or 54)
    o, a, b = (0, 0), (X, 0), (X, Y)
    S.vec(o, a, cx, step=order[0]); S.vec(a, b, cy, step=order[1]); S.vec(o, b, ch, step=order[2], d=dash)
    if rt: S.right(a, (-1, 0), (0, 1 if not down else -1), step=order[1])
    if xl: S.vl(o, a, xl, side=-1 if not down else 1, off=24, z=z, step=order[0])
    if yl: S.vl(a, b, yl, side=-1 if not down else 1, off=22, z=z, step=order[1])
    if hl: S.vl(o, b, hl, side=(hside or (1 if not down else -1)), off=22, z=z, step=order[2])
    if th:
        ang = math.degrees(math.atan2(Y, X))
        S.angle(o, min(0, ang), max(0, ang), thr, th, step=order[2], z=z - 2, dx=thd[0], dy=thd[1])
    return S


def f_k2_01():
    S = VF(520, 380, (-5, -4, 5, 4))
    for b, t, dy in (((0, 3.5), 'باکوور', -20), ((0, -3.5), 'باشوور', 46), ((4.3, 0), 'خۆرهەڵات', 46), ((-4.3, 0), 'خۆرئاوا', 46)):
        S.vec((0, 0), b, 'red', w=4.5, step=1)
        x, y = S.P(*b)
        S.tx(x, y + dy, t, z=34, c='#1e3a8a', step=1)
    return S


def f_k2_03():
    S = VF(640, 420, (-1.6, -0.15, 1.8, 1.0))
    S.vec((0, 0), (0, 0.85), 'red', step=1, w=5)
    S.vec((0, 0.85), (1.6, 0.85), 'red', step=1, w=5)
    S.vec((0, 0), (1.6, 0.85), 'red', step=2, w=5, d=[14, 9])
    S.lab((0.8, 0.85), 'v_{پرۆژەکتێل} = 1.5 {m/s}', dy=-20, z=30, step=1)
    S.lab((0, 0.42), 'v_{ئۆتۆمبێل} = 0.80 {m/s}', dx=-20, z=28, step=1, al='r')
    S.tx(*S.P(1.1, 0.18), 'بەرهەمی خێرایی', z=32, step=2, c='#a06a06')
    S.dot(*S.P(0, 0), c='#d11524', r=8)
    return S


def f_k2_06():
    S = VF(580, 340, (-0.2, -0.6, 4.8, 2.2))
    d1 = (3.0, 0); a30 = math.radians(30)
    d2 = (d1[0] + 1.6 * math.cos(a30), 1.6 * math.sin(a30))
    S.vec((0, 0), d1, 'ink', step=1); S.vec(d1, d2, 'pur', step=2); S.vec((0, 0), d2, 'brn', step=3)
    S.vl((0, 0), d1, 'd_1', side=-1, z=34, step=1); S.vl(d1, d2, 'd_2', side=-1, off=52, z=34, step=2); S.vl((0, 0), d2, 'd_{بەر}', side=1, z=34, step=3)
    S.angle(d1, 0, 30, 58, '30°', step=2, dx=4, dy=2)
    return S


def f_k2_07(): return T(4, 2, 'Δx', 'Δy', 'd_{tot}', 'θ', rt=False, thd=(8, 0))
def f_k2_10(): return T(4, 2.6, 'v_x', 'v_y', 'v_{tot}', 'θ', cx='brn', cy='ink', ch='pur', rt=False, thd=(8, 0))
def f_k2_17(): return T(4.4, 2.0, 'Δx', 'Δy', 'd_{tot}', 'θ', rt=False, thd=(8, 0))


def f_k2_09():
    S = VF(560, 380, (-1.0, -2.6, 5.0, 0.8))
    S.vec((0, -2.3), (0, 0.4), 'ink', step=1)
    S.vec((0, 0.4), (3.4, -1.7), 'pur', step=2); S.vec((0, -2.3), (3.4, -1.7), 'brn', step=3)
    S.seg((0, 0.4), (4.6, 0.4), 'blu', w=2.2)
    S.vl((0, -2.3), (0, 0.4), 'v_1', side=1, z=36, step=1); S.vl((0, 0.4), (3.4, -1.7), 'v_2', side=-1, z=36, step=2); S.vl((0, -2.3), (3.4, -1.7), 'v_{tot}', side=-1, z=36, step=3)
    S.angle((0, 0.4), -31.7, 0, 100, '−45°', step=2, z=32, dy=0)
    return S


def f_k2_21():
    S = VF(540, 440, (-1.2, -0.4, 4.4, 6.6))
    S.vec((0, 0), (0, 6.0), 'ink', step=1); S.vec((0, 6.0), (3.4, 6.0), 'pur', step=2); S.vec((0, 0), (3.4, 6.0), 'brn', step=3)
    S.vl((0, 0), (0, 6.0), 'Δy = 45 {m}', side=1, z=32, step=1); S.vl((0, 6.0), (3.4, 6.0), 'Δx = 7.5 {m}', side=1, z=32, step=2); S.vl((0, 0), (3.4, 6.0), 'd', side=-1, z=36, step=3)
    S.angle((0, 0), 60, 90, 72, 'θ', step=3, dx=-6)
    return S


def f_k2_23():
    S = VF(540, 440, (-1.8, -0.8, 4.8, 6.6))
    S.vec((0, 0), (3.6, 0), 'blu', step=1); S.vec((3.6, 0), (3.6, 6.2), 'pur', step=2); S.vec((0, 0), (3.6, 6.2), 'grn', step=3)
    S.vl((0, 0), (3.6, 0), 'Δx = 6 {m}', side=-1, z=32, step=1); S.vl((3.6, 0), (3.6, 6.2), 'Δy = 14.5 {m}', side=-1, z=30, step=2); S.vl((0, 0), (3.6, 6.2), 'd = ?', side=1, z=34, step=3)
    S.angle((3.6, 6.2), 240, 270, 70, 'θ', step=3, dx=-4, dy=4)
    return S


def f_k2_24():
    S = VF(580, 360, (-0.5, -2.8, 5.0, 0.7))
    S.vec((0, 0), (4.0, 0), 'red', step=1); S.vec((4.0, 0), (4.0, -2.4), 'navy', step=2); S.vec((0, 0), (4.0, -2.4), 'navy', step=3, d=[14, 9])
    S.vl((0, 0), (4.0, 0), 'Δx = 1.2 {m}', side=1, z=32, step=1); S.vl((4.0, 0), (4.0, -2.4), 'Δy = 1.4 {m}', side=1, z=32, step=2); S.vl((0, 0), (4.0, -2.4), 'd', side=-1, z=36, step=3)
    S.angle((0, 0), -31, 0, 76, 'θ', step=3, dx=-8, dy=-4)
    return S


def f_k2_28():
    S = VF(580, 420, (-0.8, -0.8, 5.6, 3.5))
    S.vec((0, -0.5), (0, 3.4), 'ink', step=1, w=3); S.vec((-0.4, 0), (5.2, 0), 'ink', step=1, w=3)
    S.tx(S.P(5.3, 0)[0], S.P(5.3, 0)[1] + 28, 'x', f='m', z=30, step=1); S.tx(S.P(0, 3.4)[0] + 20, S.P(0, 3.4)[1] + 8, 'y', f='m', z=30, step=1)
    X, Y = 4.2, 2.94
    S.vec((0, 0), (X, 0), 'red', step=1); S.vec((X, 0), (X, Y), 'red', step=2); S.vec((0, 0), (X, Y), 'red', step=3, w=6)
    S.right((X, 0), (-1, 0), (0, 1), step=2)
    S.vl((0, 0), (X, 0), 'v_x', side=-1, z=34, step=1); S.vl((X, 0), (X, Y), 'v_y', side=-1, z=34, step=2); S.vl((0, 0), (X, Y), 'v = 95 {km/h}', side=1, z=30, step=3)
    S.angle((0, 0), 0, 35, 86, '35°', step=3, dx=-4)
    S.dot(*S.P(0, 0), c='#111827', r=7)
    return S


def _comp(ang, hyp, xl='v_x = ?', yl='v_y = ?'):
    X = 5.0; Y = X * math.tan(math.radians(ang))
    S = VF(620, 380, (-0.3, -0.7, 6.2, Y + 0.5))
    S.vec((0, 0), (X, 0), 'pur', step=1); S.vec((X, 0), (X, Y), 'ink', step=2); S.vec((0, 0), (X, Y), 'brn', step=3)
    S.right((X, 0), (-1, 0), (0, 1), step=2)
    S.vl((0, 0), (X, 0), xl, side=-1, z=32, step=1); S.vl((X, 0), (X, Y), yl, side=-1, z=32, step=2); S.vl((0, 0), (X, Y), hyp, side=1, z=32, step=3)
    S.angle((0, 0), 0, ang, 88, f'{ang}°', step=3, dx=-2)
    return S


def f_k2_30(): return _comp(25, 'v = 105 {km/h}')
def f_k2_33(): return _comp(15, 'v = 22 {m/s}')


def f_k2_35():
    S = VF(460, 420, (-1.6, -0.8, 3.6, 3.6))
    S.vec((0, 0), (0, 3.2), 'brn', step=1, w=7); S.vec((0, 0), (2.8, 0), 'brn', step=2, w=7, d=[14, 9])
    S.vl((0, 0), (0, 3.2), 'Δy = 5 {m}', side=1, z=34, step=1); S.vl((0, 0), (2.8, 0), 'Δx = ?', side=-1, z=34, step=2)
    return S


def f_k2_36():
    S = VF(600, 400, (-0.3, -0.9, 6.6, 2.6))
    p1 = (1.3, 0.6); p2 = (5.6, 1.9)
    S.vec((0, 0), p1, 'ink', step=1, w=5); S.vec(p1, p2, 'ink', step=2, w=5); S.vec((0, 0), p2, 'ink', step=3, d=[12, 8], w=4)
    S.vec((0, 0), (p1[0], 0), 'gry', w=4, step=1); S.vec((p1[0], 0), (p2[0], 0), 'gry', w=4, step=2)
    S.vec((p2[0], 0), (p2[0], p1[1]), 'gry', w=4, step=1); S.vec((p2[0], p1[1]), p2, 'gry', w=4, step=2)
    S.seg(p1, (p2[0], p1[1]), 'gry', w=1.6, d=[8, 6])
    S.vl((0, 0), p1, 'd_1', side=1, z=32, step=1); S.vl(p1, p2, 'd_2', side=1, z=32, step=2); S.vl((0, 0), p2, 'd', side=-1, z=34, shift=0.58, step=3)
    S.vl((0, 0), (p1[0], 0), 'Δx_1', side=-1, z=28, step=1); S.vl((p1[0], 0), (p2[0], 0), 'Δx_2', side=-1, z=28, step=2)
    S.vl((p2[0], 0), (p2[0], p1[1]), 'Δy_1', side=-1, z=28, step=1); S.vl((p2[0], p1[1]), p2, 'Δy_2', side=-1, z=28, step=2)
    return S


def f_k2_38():
    S = VF(600, 440, (-3.4, -2.5, 4.6, 3.2))
    S.vec((-3.0, 0), (3.6, 0), 'ink', step=1, w=2.6); S.vec((0, -2.3), (0, 3.0), 'ink', step=1, w=2.6)
    S.tx(S.P(3.7, 0)[0], S.P(3.7, 0)[1] + 28, 'x', f='m', z=28, step=1); S.tx(S.P(0, 3.0)[0] - 22, S.P(0, 3.0)[1] + 10, 'y', f='m', z=28, step=1)
    d1 = (0.8, -2.0); d2 = (2.6, 1.9)
    S.vec((0, 0), d1, 'ink', step=2); S.vec(d1, d2, 'ink', step=3); S.vec((0, 0), d2, 'navy', step=4, d=[12, 8])
    S.vl((0, 0), d1, 'd_1', side=-1, z=32, step=2); S.vl(d1, d2, 'd_2', side=-1, z=32, step=3); S.vl((0, 0), d2, 'd', side=1, z=34, step=4)
    S.angle((0, 0), -68, 0, 56, 'θ_1', step=2, dx=6); S.angle(d1, 0, 66, 50, 'θ_2', step=3, dx=2)
    S.tx(S.P(-2.9, 0)[0], S.P(-2.9, 0)[1] - 22, 'چادرگەکە', z=28, step=1, al='l'); S.tx(*S.P(3.3, 2.5), 'تاوەرەکە', z=28, step=4)
    return S


def f_k2_39():
    S = VF(600, 420, (-0.7, -3.4, 5.6, 0.9))
    S.vec((0, 0.5), (0, -3.0), 'ink', step=0, w=2.6); S.vec((-0.3, 0), (5.2, 0), 'ink', step=0, w=2.6)
    S.tx(S.P(5.3, 0)[0], S.P(5.3, 0)[1] + 26, 'x', f='m', z=28); S.tx(S.P(0, 0.5)[0] - 20, S.P(0, 0.5)[1] + 8, 'y', f='m', z=28)
    X, Y = 3.8, -2.66
    S.vec((0, 0), (X, 0), 'ink', step=1); S.vec((X, 0), (X, Y), 'gry', step=2, w=5); S.vec((0, 0), (X, Y), 'ink', step=3)
    S.vl((0, 0), (X, 0), 'Δx_1', side=1, z=32, step=1); S.vl((X, 0), (X, Y), 'Δy_1', side=1, z=32, step=2); S.vl((0, 0), (X, Y), 'd_1 = 25.5 {km}', side=-1, z=30, step=3)
    S.angle((0, 0), -35, 0, 100, 'θ_1 = −35°', step=3, z=28, dy=-6)
    return S


def f_k2_40():
    S = VF(500, 440, (-1.0, -0.8, 3.8, 4.4))
    S.vec((0, -0.4), (0, 4.0), 'ink', step=0, w=2.6); S.vec((-0.3, 0), (3.4, 0), 'ink', step=0, w=2.6)
    S.tx(S.P(3.5, 0)[0], S.P(3.5, 0)[1] + 26, 'x', f='m', z=28); S.tx(S.P(0, 4.0)[0] - 20, S.P(0, 4.0)[1] + 8, 'y', f='m', z=28)
    X = 1.7; Y = X * math.tan(math.radians(65))
    S.vec((0, 0), (X, 0), 'ink', step=1, w=5); S.vec((X, 0), (X, Y), 'gry', step=2, w=5); S.vec((0, 0), (X, Y), 'ink', step=3, w=5)
    S.vl((0, 0), (X, 0), 'Δx_2', side=-1, z=30, step=1); S.vl((X, 0), (X, Y), 'Δy_2', side=-1, z=30, step=2); S.vl((0, 0), (X, Y), 'd_2 = 41.0 {km}', side=1, z=28, step=3)
    S.angle((0, 0), 0, 65, 74, 'θ_2 = 65°', step=3, z=26, dx=-2, dy=-6)
    return S


def f_k2_41(): return T(5.4, 1.9, 'Δx_{tot} = 38 {km}', 'Δy_{tot} = 22 {km}', 'd_{tot} = ?', 'θ = ?', W=640, H=380, z=30, thr=84)
def f_k2_44(): return T(5.4, -1.5, 'Δx_{tot} = 49 {m}', 'Δy_{tot} = −6.3 {m}', 'd_{tot} = ?', 'θ = ?', W=640, H=360, z=30, ch='brn', cx='pur', cy='ink', thr=90)
def f_k2_47(): return T(5.4, 1.2, 'Δx_{tot} = 6.8 {km}', 'Δy_{tot} = 3.3 {km}', 'd_{tot} = ?', 'θ = ?', W=640, H=340, z=30, thr=90)
def f_k2_50(): return T(3.4, 4.9, 'Δx_{tot} = 7 {m}', 'Δy_{tot} = 10.9 {m}', 'd_{tot} = ?', 'θ = ?', W=560, H=440, z=30, thr=80)
def f_k2_59(): return T(4.6, 2.2, 'a_x', 'a_y', 'a = 2.0 {m/s²}', '35°', cx='red', cy='pur', ch='navy', dash=[14, 9], z=34, W=580, H=340, thr=86, rt=False)


def f_k2_43():
    S = VF(580, 360, (-0.4, -2.1, 5.6, 0.7))
    S.vec((0, 0), (3.4, 0), 'red', step=1); S.vec((3.4, 0), (4.9, -1.3), 'blu', step=2); S.vec((0, 0), (4.9, -1.3), 'ink', step=3, d=[14, 9], w=5)
    S.vl((0, 0), (3.4, 0), 'd_1', side=1, z=34, step=1); S.vl((3.4, 0), (4.9, -1.3), 'd_2', side=1, z=34, step=2); S.vl((0, 0), (4.9, -1.3), 'd_{tot}', side=-1, z=34, step=3)
    S.angle((3.4, 0), -41, 0, 44, 'θ_2', step=2, dx=-2, dy=-2, z=26)
    return S


def f_k2_46():
    S = VF(620, 400, (-0.3, -0.6, 6.8, 3.0))
    p1 = (3.0, 1.75); p2 = (3.0 + 3.2 * math.cos(math.radians(22)), 1.75 + 3.2 * math.sin(math.radians(22)))
    S.vec((0, 0), p1, 'brn', step=1); S.vec(p1, p2, 'blu', step=2)
    S.seg((0, 0), (p1[0] + 0.1, 0), 'gry', w=1.6, step=1, d=[8, 6]); S.seg(p1, (p2[0], p1[1]), 'blu', w=1.6, step=2, d=[8, 6]); S.seg((p1[0], 0), p1, 'gry', w=1.6, d=[8, 6])
    S.vl((0, 0), p1, 'd_1 = 2.5 {km}', side=1, z=30, step=1); S.vl(p1, p2, 'd_2 = 5.2 {km}', side=1, z=30, step=2)
    S.angle((0, 0), 0, 30, 92, 'θ = 35°', step=1, z=26, dy=6); S.angle(p1, 0, 22, 70, 'θ = 22°', step=2, z=26, dy=6)
    return S


def f_k2_49():
    S = VF(600, 380, (-0.6, -0.5, 6.0, 3.4))
    S.vec((0, 0), (0, 1.8), 'red', step=1); S.vec((0, 1.8), (1.8, 3.0), 'pur', step=2, w=6); S.vec((1.8, 3.0), (3.8, 3.0), 'grn', step=3)
    S.vec((0, 0), (3.8, 3.0), 'ink', step=4, d=[14, 9])
    S.vl((0, 0), (0, 1.8), 'd_1', side=1, z=34, step=1); S.vl((0, 1.8), (1.8, 3.0), 'd_2', side=1, z=34, step=2); S.vl((1.8, 3.0), (3.8, 3.0), 'd_3', side=1, z=34, step=3)
    return S


def f_k2_52():
    S = VF(580, 440, (-2.2, -3.0, 3.8, 3.0))
    a30, a60 = math.radians(30), math.radians(60)
    S.seg((-1.6, 0), (2.4, 0), 'gry', w=1.8, d=[8, 6]); S.seg((0, -2.7), (0, 2.4), 'gry', w=1.8, d=[8, 6])
    d1 = (1.5 * math.sin(a30), -1.5 * math.cos(a30))
    S.vec((0, 0), (0.5 * 1.8, -1.8 * math.cos(a30) * 1.15), 'brn', step=1) if False else None
    e1 = (-1.3 * math.sin(a30) * -1, -1.3 * math.cos(a30)) if False else (1.1, -1.9)
    S.vec((0, 0), e1, 'brn', step=1)
    e2 = (2.2 * math.cos(a60), 2.2 * math.sin(a60))
    S.vec((0, 0), e2, 'pur', step=2)
    S.vl((0, 0), e1, 'd_1 = 75 {km}', side=-1, z=28, step=1); S.vl((0, 0), e2, 'd_2 = 155 {km}', side=1, z=28, step=2)
    S.angle((0, 0), 0, 60, 66, '60°', step=2, z=26); S.angle((0, 0), -90, math.degrees(math.atan2(e1[1], e1[0])), 80, '30°', step=1, z=26, dx=6, dy=-2)
    return S


def f_k2_53():
    S = VF(560, 440, (-2.0, -0.5, 4.8, 5.3))
    X, Y = 3.8, 4.6
    S.vec((0, 0), (0, Y), 'blu', step=1); S.vec((0, Y), (X, Y), 'grn', step=2); S.vec((0, 0), (X, Y), 'pur', step=3, d=[14, 9])
    S.vl((0, 0), (0, Y), 'Δy_{tot} = 142 {km}', side=1, z=28, step=1); S.vl((0, Y), (X, Y), 'Δx_{tot} = 96 {km}', side=1, z=28, step=2); S.vl((0, 0), (X, Y), 'd_{tot}', side=-1, z=34, step=3)
    S.angle((0, 0), 50, 90, 70, 'θ', step=3, dx=-2, dy=-4)
    return S


def f_k2_58():
    S = VF(580, 360, (-0.9, -0.8, 5.6, 2.8))
    S.vec((-0.4, 0), (5.2, 0), 'ink', step=0, w=2.6); S.vec((0, -0.4), (0, 2.6), 'ink', step=0, w=2.6)
    S.tx(S.P(5.3, 0)[0], S.P(5.3, 0)[1] + 26, 'x', f='m', z=28); S.tx(S.P(0, 2.6)[0] - 20, S.P(0, 2.6)[1] + 8, 'y', f='m', z=28)
    S.vec((0, 0), (4.4, 0), 'red', step=1, w=5); S.vec((4.4, 0), (4.4, 1.9), 'pur', step=2, w=5); S.vec((0, 0), (4.4, 1.9), 'navy', step=3, w=3.5, d=[12, 8])
    S.vl((0, 0), (4.4, 0), 'Δx', side=-1, z=30, step=1); S.vl((4.4, 0), (4.4, 1.9), 'Δy', side=-1, z=30, step=2); S.vl((0, 0), (4.4, 1.9), 'd = 10.0 {km}', side=1, z=28, step=3)
    S.angle((0, 0), 0, 23.4, 90, '45°', step=3, z=26)
    return S


def f_k2_71():
    S = VF(580, 400, (-1.6, -0.8, 5.4, 3.6))
    X, Y = 4.4, 2.9
    S.vec((0, 0), (0, Y), 'red', step=1); S.vec((0, 0), (X, 0), 'red', step=2); S.vec((0, 0), (X, Y), 'red', step=3)
    S.vl((0, 0), (0, Y), 'v_{y,i}', side=1, z=32, step=1); S.vl((0, 0), (X, 0), 'v_{x,i}', side=-1, z=32, step=2); S.vl((0, 0), (X, Y), 'v_i', side=1, z=34, step=3)
    S.angle((0, 0), 0, 33, 90, 'θ', step=3, dx=-2)
    S.dot(*S.P(0, 0), c='#111827', r=7)
    return S


def f_k2_88():
    S = VF(580, 380, (-0.5, -0.9, 5.8, 3.0))
    X, Y = 4.4, 2.5
    S.vec((0, 0), (X, 0), 'red', step=1); S.vec((X, 0), (X, Y), 'red', step=2); S.vec((0, 0), (X, Y), 'red', step=3, d=[14, 9])
    S.vl((0, 0), (X, 0), 'v_{re}', side=-1, z=36, step=1); S.vl((X, 0), (X, Y), 'v_{br}', side=-1, z=36, step=2); S.vl((0, 0), (X, Y), 'v_{be}', side=1, z=36, step=3)
    S.angle((0, 0), 0, 29.6, 88, 'θ', step=3, dx=-2)
    return S


def f_k2_84():
    S = VF(580, 460, (-1.6, -0.9, 5.4, 5.3))
    S.vec((-0.4, 0), (5.0, 0), 'ink', step=0, w=2.6); S.vec((0, -0.4), (0, 5.0), 'ink', step=0, w=2.6)
    S.tx(S.P(5.1, 0)[0], S.P(5.1, 0)[1] + 26, 'x', f='m', z=28); S.tx(S.P(0, 5.0)[0] - 20, S.P(0, 5.0)[1] + 8, 'y', f='m', z=28)
    S.vec((0, 0), (0, 4.4), 'red', step=1, w=4); S.vec((0, 4.4), (3.8, 4.4), 'red', step=2, w=4); S.vec((0, 0), (3.8, 4.4), 'red', step=3, w=4, d=[12, 8])
    S.right((0, 4.4), (1, 0), (0, -1), step=2)
    S.vl((0, 0), (0, 4.4), 'v_{br}', side=1, z=32, step=1); S.vl((0, 4.4), (3.8, 4.4), 'v_{re}', side=-1, z=32, step=2); S.vl((0, 0), (3.8, 4.4), 'v_{be}', side=-1, z=32, step=3)
    S.angle((0, 0), 49, 90, 80, 'θ', step=3, dx=-6, dy=-10)
    return S


def f_k2_12(): return f_k2_09()
def f_k2_13(): return f_k2_10()


def f_k2_16():
    S = Sc(600, 340)
    def tri(ox, oy, w, h, dash_hyp):
        S.ar(ox, oy, ox + w, oy, c='ink', w=5, step=1, h=16); S.ar(ox + w, oy, ox + w, oy - h, c='ink', w=5, step=2, h=16)
        S.ln(ox, oy, ox + w, oy - h, c='#111827', w=3.4, d=[12, 8] if dash_hyp else None, step=3)
        S.pl([(ox + w - 22, oy), (ox + w - 22, oy - 22), (ox + w, oy - 22)], c='ink', w=2.4, step=2)
    tri(50, 230, 150, 170, True); tri(360, 230, 190, 120, False)
    S.sy(125, 268, parts('Δx'), z=32, step=1); S.sy(236, 150, parts('Δy'), z=32, step=2); S.sy(100, 130, parts('d'), z=34, step=3)
    S.sy(455, 268, parts('b'), z=34, step=1); S.sy(572, 175, parts('a'), z=34, step=2); S.sy(400, 160, parts('c'), z=34, step=3)
    S.sy(125, 322, parts('d^2 = Δx^2 + Δy^2'), z=30, step=3); S.sy(455, 322, parts('c^2 = a^2 + b^2'), z=30, step=3)
    S.tx(70, 40, '(ب)', z=30); S.tx(380, 40, '(أ)', z=30)
    return S


FIGS = {n[2:].replace('_', '-'): f for n, f in list(globals().items()) if n.startswith('f_k2_')}
