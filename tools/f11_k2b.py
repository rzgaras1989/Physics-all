"""grade 11, section 2: pictures with aeroplanes, people and projectiles"""
import math
from fig11lib import VF, C, parts, plane, person, rot
from scene_lib import Sc
from f11_k2 import FIGS as _F


def f_k2_15():
    S = Sc(760, 400)
    # (ب) left panel: axes x, y and the plane flying to the north-east
    S.ar(60, 340, 60, 40, c='ink', w=3, h=14); S.ar(40, 300, 360, 300, c='ink', w=3, h=14)
    S.sy(364, 330, parts('x'), z=26); S.sy(78, 52, parts('y'), z=26)
    plane(S, 190, 215, -45, 0.78, step=1)
    S.ar(190, 215, 300, 110, c='#d11524', w=4, h=16, step=2)
    S.sy(60, 352, [['v'], [' = 300 '], ['m/s', None, None, 1]], z=26, al='l', step=2)
    S.tx(60, 384, 'باکووری خۆرهەڵات', z=24, al='l', step=2)
    S.tx(330, 384, '(ب)', z=28)
    # (أ) right panel: compass and a plane flying along the y axis
    cx, cy = 560, 70
    for dx, dy, t in ((0, -50, 'N'), (0, 50, 'S'), (58, 0, 'E'), (-58, 0, 'W')):
        S.ar(cx, cy, cx + dx * .8, cy + dy * .8, c='#d11524', w=3, h=12)
        S.tx(cx + dx * 1.25, cy + dy * 1.12 + 9, t, z=26, f='e')
    S.ln(430, 360, 720, 70, c='ink', w=2.6); S.sy(690, 106, parts('y'), z=26)
    plane(S, 520, 275, -45, 0.78, step=1)
    S.ar(520, 275, 620, 175, c='#d11524', w=4, h=16, step=2)
    S.sy(430, 352, [['v'], [' = 300 '], ['m/s', None, None, 1]], z=26, al='l', step=2)
    S.tx(430, 384, 'باکووری خۆرهەڵات', z=24, al='l', step=2)
    S.tx(700, 384, '(أ)', z=28)
    return S


def f_k2_26():
    S = VF(620, 380, (-0.3, -0.4, 6.4, 3.4), pad=20)
    S.seg((0, 0), (6.2, 0), 'ink', w=3)
    S.seg((0, 0), (6.0, 2.18), 'ink', w=2.6, d=[10, 8])
    S.angle((0, 0), 0, 20, 150, '20°', step=0, z=28)
    x, y = S.P(5.0, 2.55)
    plane(S, x - 70, y - 20, -20, 0.55, fill='#a21caf', step=1)
    S.vec((4.7, 2.4), (5.9, 2.8), 'red', w=3, step=2); S.vl((4.7, 2.4), (5.9, 2.8), 'v⃗', side=1, off=8, z=26, step=2)
    # truck
    tx, ty = S.P(5.0, 0.05)
    S.pl([(tx - 55, ty - 6), (tx - 55, ty - 42), (tx - 18, ty - 42), (tx - 8, ty - 20), (tx + 30, ty - 20), (tx + 30, ty - 6)], f='#2563eb', c='#1e3a8a', w=2, z=True)
    S.pl([(tx - 8, ty - 38), (tx - 8, ty - 20), (tx - 18, ty - 20), (tx - 18, ty - 38)], f='#bfdbfe', c='#1e3a8a', w=1.5, z=True)
    S.ci(tx - 38, ty - 4, 9, f='#111827', c='#111827'); S.ci(tx + 18, ty - 4, 9, f='#111827', c='#111827')
    S.vec((5.55, 0.12), (6.2, 0.12), 'red', w=3, step=2) if False else None
    return S


def f_k2_61():
    S = Sc(560, 420)
    S.ln(40, 380, 520, 380, c='ink', w=3)
    # runner (stylised)
    c = '#8e96c4'
    S.ln(200, 190, 270, 120, c=c, w=26)           # torso
    S.ci(292, 92, 26, f=c, c=c)
    S.ln(262, 150, 330, 175, c=c, w=14); S.ln(262, 150, 220, 118, c=c, w=14)
    S.ln(200, 190, 140, 260, c=c, w=18); S.ln(140, 260, 70, 240, c=c, w=18)
    S.ln(200, 190, 270, 270, c=c, w=18); S.ln(270, 270, 270, 360, c=c, w=18)
    S.ar(300, 190, 500, 190, c='#d11524', w=3.5, h=18, step=1)
    S.sy(490, 222, parts('v'), z=32, step=1)
    return S


def f_k2_62():
    S = Sc(560, 420)
    S.ln(40, 395, 330, 395, c='ink', w=3)
    c = '#8e96c4'
    S.ln(210, 220, 235, 120, c=c, w=24); S.ci(235, 82, 24, f=c, c=c)
    S.ln(215, 140, 330, 100, c=c, w=14); S.ln(215, 140, 110, 70, c=c, w=14)
    S.ln(210, 220, 100, 270, c=c, w=18); S.ln(100, 270, 60, 345, c=c, w=18)
    S.ln(210, 220, 330, 290, c=c, w=18); S.ln(330, 290, 280, 370, c=c, w=18)
    S.ar(235, 150, 235, 40, c='#d11524', w=3.5, h=16, step=1); S.ar(235, 150, 400, 150, c='#d11524', w=3.5, h=18, step=1)
    S.sy(420, 160, parts('v_x'), z=30, step=1); S.sy(258, 40, parts('v_y'), z=30, step=1)
    return S


def f_k2_63():
    S = Sc(640, 420)
    person(S, 70, 400, 1.0, col='#1e3a8a')
    S.pl([(70, 262), (170, 170), (290, 120), (420, 110), (540, 150), (590, 220)], c='ink', w=2.6, d=[10, 8], step=1)
    S.pl([(70, 262), (180, 215), (310, 205), (440, 220), (555, 270), (600, 340)], c='ink', w=2.6, d=[10, 8], step=2)
    S.ci(592, 345, 14, f='#f8fafc', c='#111827', w=3, step=2); S.ci(592, 225, 14, f='#f8fafc', c='#111827', w=3, step=1)
    S.tx(330, 85, 'ڕێڕەوی یەکەم: ڕێڕەوی بەرزتر لە هەوادا', z=24, step=1); S.tx(330, 400, 'ڕێڕەوی دووەم: ڕێڕەوی نزمتر', z=24, step=2)
    S.tx(600, 190, '(أ)', z=26, step=1); S.tx(600, 320, '(ب)', z=26, step=2)
    return S


def f_k2_65():
    S = VF(580, 460, (-1.0, -1.0, 5.4, 4.0), pad=20)
    S.seg((-0.6, 3.6), (5.0, 3.6), 'ink', w=3); S.seg((0, 0.4), (0, 3.6), 'ink', w=3)
    pts = [(0, 3.6)] + [(4.6 * t / 20, 3.6 - 3.2 * (t / 20) ** 2) for t in range(1, 21)]
    S.pl([S.P(*p) for p in pts], c='ink', w=2.6, d=[10, 8], step=2)
    S.vec((0, 3.6), (0.8, 3.6), 'red', w=4, step=1)
    S.ar(*S.P(0, 3.6), *S.P(0, 3.0), c='#2457d6', w=4, h=14, step=1)
    # water
    wy = S.P(0, 0.4)[1]
    S.pl([(S.P(-0.6, 0)[0] + i * 14, wy + (6 if (i // 1) % 2 else -6)) for i in range(0, 52)], c='#0e9ab5', w=3)
    S.dm(*S.P(2.3, 0.4), *S.P(2.3, 3.6), c='ink', w=2.4)
    S.dm(*S.P(0, 0.2), *S.P(4.6, 0.2), c='ink', w=2.4)
    S.lab((2.3, 2.0), '−321 {m}', dx=18, z=28, al='l'); S.lab((2.3, 0.2), '45.0 {m}', dy=34, z=28)
    S.lab((0, 2.0), 'a_y = −9.81 {m/s²}', dx=-24, z=24, al='r'); S.lab((0.45, 3.6), 'v_x = v_{x,i} = v_i = ?', dx=0, dy=-26, z=24, al='l')
    return S


def f_k2_73():
    S = VF(640, 400, (-0.8, -0.7, 11.8, 4.8), pad=26)
    S.seg((0, 1.0), (10.6, 1.0), 'ink', w=2.4, d=[10, 8]); S.vec((0, 0), (11.4, 0), 'ink', w=2.4, step=0); S.vec((0, 0), (0, 4.6), 'ink', w=2.4, step=0)
    S.tx(*S.P(11.6, 0), 'x', f='m', z=26); S.tx(S.P(0, 4.6)[0] - 20, S.P(0, 4.6)[1] + 8, 'y', f='m', z=26)
    S.seg((0, 4.0), (10.0, 4.0), 'ink', w=2.4); S.seg((10.0, 1.0), (10.0, 4.0), 'ink', w=2.4)
    S.seg((0, 0.15), (10.0, 4.0), 'red', w=2.6, d=[12, 8], step=2)
    S.vec((0, 0.15), (3.4, 0.15 + 3.4 * 3.85 / 10), 'red', w=4.5, step=1)
    S.angle((0, 0.15), 0, 21, 100, 'θ', step=1, z=26)
    S.lab((5.0, 4.0), '10.0 {m}', dy=-14, z=24); S.lab((10.0, 2.5), '4.00 {m}', dx=18, z=24, al='l'); S.lab((10.0, 0.5), '1.00 {m}', dx=18, z=24, al='l')
    S.lab((1.8, 0.7), 'v_i', dy=-14, z=28, step=1)
    return S


def f_k2_82():
    S = Sc(760, 470)
    # (أ) from the aeroplane: the ball falls straight down; (ب) from the ground: a curved path
    S.tx(40, 28, '(أ)', z=26)
    for i in range(6):
        x = 70 + i * 120
        plane(S, x, 62, 0, 0.55, fill='#4338ca', step=i + 1) if False else plane(S, x, 62, 0, 0.5, fill='#4338ca')
        S.ci(x - 6, 62 + 6 + i * 11, 8, f='#a21caf', c='#a21caf', step=1 + i // 2)
    S.ln(20, 148, 740, 148, c='ink', w=5)
    S.tx(40, 175, '(ب)', z=26)
    xs = [70 + i * 120 for i in range(6)]
    for i, x in enumerate(xs):
        plane(S, x, 215, 0, 0.5, fill='#4338ca')
    ptsx = [70 + t for t in range(0, 600, 10)]
    S.pl([(x, 232 + ((x - 70) / 600) ** 2 * 200) for x in ptsx], c='#a21caf', w=3, d=[8, 8], step=2)
    for i in range(1, 6):
        x = 70 + i * 120
        S.ci(x, 232 + ((x - 70) / 600) ** 2 * 200, 8, f='#a21caf', c='#a21caf', step=3)
    return S


FIGS = {n[2:].replace('_', '-'): f for n, f in list(globals().items()) if n.startswith('f_k2_')}
