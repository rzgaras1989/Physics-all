"""grade 11, section 5: collisions and momentum"""
import math
from scene_lib import Sc
from fig11lib import parts
from f11_k3 import car, A, NV

DR = '#a01818'          # velocity arrows
TL = '#1f4d46'          # momentum arrows


def grp(S, i0, kf, T=6):
    for it in S.items[i0:]:
        it['mv'] = {'kf': kf, 'T': T}
    S.per = True


def VL(S, x, y, letter, sub, z=26, c='ink', step=0, al='l'):
    """a vector symbol: letter with an arrow over it and a subscript"""
    S.sy(x, y, parts(letter + ('_{%s}' % sub if sub else '')), z=z, al=al, c=c, step=step)
    S.ar(x + z * 0.05, y - z * 1.0, x + z * 0.6, y - z * 1.0, c=c if c != 'ink' else 'ink', w=1.8, h=7, step=step)


def ball(S, x, y, r, step=0):
    """a football (soccer ball)"""
    S.ci(x, y, r, f='#ffffff', c='#111827', w=2.4, step=step)
    pen = [(x + r * .42 * math.cos(math.radians(-90 + 72 * i)), y + r * .42 * math.sin(math.radians(-90 + 72 * i))) for i in range(5)]
    S.pl(pen, f='#111827', c='#111827', w=1, z=True, step=step)
    for i in range(5):
        a = math.radians(-90 + 72 * i)
        S.ln(x + r * .42 * math.cos(a), y + r * .42 * math.sin(a), x + r * .72 * math.cos(a), y + r * .72 * math.sin(a), c='#111827', w=1.2, step=step)
        b = math.radians(-90 + 72 * i + 36)
        S.pl([(x + r * .78 * math.cos(b) - r * .09, y + r * .78 * math.sin(b)), (x + r * .78 * math.cos(b), y + r * .78 * math.sin(b) - r * .09), (x + r * .78 * math.cos(b) + r * .09, y + r * .78 * math.sin(b)), (x + r * .78 * math.cos(b), y + r * .78 * math.sin(b) + r * .09)], f='#111827', c='#111827', w=1, z=True, step=step)


def sphere(S, x, y, r, f, c, step=0):
    S.ci(x, y, r, f=f, c=c, w=3, step=step)
    S.ci(x - r * .32, y - r * .34, r * .3, f='rgba(255,255,255,.28)', c=None, step=step)


def f_k5_26():          # two spheres colliding : before / after, and an animation
    S = Sc(760, 540, 1.8)
    G, O = '#4fa23a', '#ee7b2b'
    # before (left)
    S.tx(150, 296, 'پێش بەریەککەوتن', z=28, step=1)
    sphere(S, 70, 190, 62, G, '#2f7a22', 1); sphere(S, 250, 190, 62, O, '#b9561a', 1)
    S.ar(30, 62, 125, 62, c='#12a150', w=7, h=24, step=1); S.ar(300, 62, 205, 62, c='#8a4b12', w=7, h=24, step=1)
    S.sy(70, 180, parts('m_1'), z=30, c='#ffffff', step=1); S.sy(70, 216, parts('v_{1i}'), z=30, c='#ffffff', step=1)
    S.sy(250, 180, parts('m_2'), z=30, c='#ffffff', step=1); S.sy(250, 216, parts('v_{2i}'), z=30, c='#ffffff', step=1)
    # after (right)
    S.tx(600, 296, 'دوای بەریەککەوتن', z=28, step=2)
    sphere(S, 520, 190, 62, G, '#2f7a22', 2); sphere(S, 700, 190, 62, O, '#b9561a', 2)
    S.ar(560, 62, 465, 62, c='#12a150', w=7, h=24, step=2); S.ar(660, 62, 755, 62, c='#8a4b12', w=7, h=24, step=2)
    S.sy(520, 180, parts('m_1'), z=30, c='#ffffff', step=2); S.sy(520, 216, parts('v_{1f}'), z=30, c='#ffffff', step=2)
    S.sy(700, 180, parts('m_2'), z=30, c='#ffffff', step=2); S.sy(700, 216, parts('v_{2f}'), z=30, c='#ffffff', step=2)
    # the animation
    S.ln(30, 478, 730, 478, c='#6b7a93', w=3)
    S.tx(380, 400, 'نواندنی بەریەککەوتن', z=26)
    ty = 440
    i0 = len(S.items); sphere(S, 90, ty, 34, G, '#2f7a22'); S.sy(90, ty + 10, parts('m_1'), z=26, c='#ffffff'); grp(S, i0, [[0, 0], [0.4, 250], [0.72, 70], [1, 70]])
    i0 = len(S.items); sphere(S, 690, ty, 34, O, '#b9561a'); S.sy(690, ty + 10, parts('m_2'), z=26, c='#ffffff'); grp(S, i0, [[0, 0], [0.4, -270], [0.72, -90], [1, -90]])
    return S


def f_k5_41():          # perfectly inelastic collision of two cars
    S = Sc(700, 600, 1.8)
    k = 0.9; gy = 215
    S.tx(660, 44, '(أ)', z=40)
    i0 = len(S.items)
    car(S, 150, gy, k, col='#9aa7b4'); A(S, 80, gy - 108, 200, gy - 108, c=DR, w=6, h=22)
    VL(S, 66, 78, 'v', '1,i', z=36); S.sy(110, gy + 64, parts('m_1'), z=40)
    grp(S, i0, [[0, 0], [0.5, 73], [1, 73]], 7)
    i0 = len(S.items)
    car(S, 520, gy, k, col='#1f7a4d', fl=-1); A(S, 590, gy - 108, 470, gy - 108, c=DR, w=6, h=22)
    VL(S, 450, 78, 'v', '2,i', z=36); S.sy(520, gy + 64, parts('m_2'), z=40)
    grp(S, i0, [[0, 0], [0.5, -73], [1, -73]], 7)
    S.ln(20, gy + 6, 680, gy + 6, c='#222', w=3.2)
    gy2 = 475
    S.tx(660, 330, '(ب)', z=40)
    i0 = len(S.items)
    car(S, 215, gy2, k, col='#9aa7b4'); car(S, 215 + 220, gy2, k, col='#1f7a4d', fl=-1)
    A(S, 160, gy2 - 108, 320, gy2 - 108, c=DR, w=6, h=22); VL(S, 170, 352, 'v', 'f', z=36)
    S.sy(330, gy2 + 64, parts('m_1 + m_2'), z=40)
    grp(S, i0, [[0, 0], [1, 50]], 7)
    S.ln(20, gy2 + 6, 680, gy2 + 6, c='#222', w=3.2)
    return S


def f_k5_52():          # two footballs : before, during and after the collision, with their momenta
    S = Sc(760, 330, 1.8)
    r = 30; by = 190
    S.tx(718, 40, '(أ)', z=34, step=1); S.tx(580, 40, 'باری سەرەتایی', z=28, step=1)
    ball(S, 560, by, r, 1); ball(S, 700, by, r, 1)
    S.ar(528, 138, 592, 138, c=DR, w=6, h=18, step=1); S.ar(732, 138, 668, 138, c=DR, w=6, h=18, step=1)
    VL(S, 546, 118, 'p', 'A', z=28, step=1); VL(S, 684, 118, 'p', 'B', z=28, step=1)
    S.tx(560, 256, 'A', z=26, f='e', step=1); S.tx(700, 256, 'B', z=26, f='e', step=1)
    S.tx(380, 40, '(ب)', z=34, step=2)
    ball(S, 352, by, r, 2); ball(S, 408, by, r, 2)
    S.ar(330, 138, 270, 138, c=DR, w=6, h=18, step=2); S.ar(430, 138, 490, 138, c=DR, w=6, h=18, step=2)
    for a in range(0, 360, 45):
        S.ln(380 + 8 * math.cos(math.radians(a)), by + 8 * math.sin(math.radians(a)), 380 + 20 * math.cos(math.radians(a)), by + 20 * math.sin(math.radians(a)), c='#e0a020', w=2, step=2)
    S.tx(350, 256, 'A', z=26, f='e', step=2); S.tx(410, 256, 'B', z=26, f='e', step=2)
    S.tx(40, 40, '(ج)', z=34, step=3); S.tx(180, 40, 'باری کۆتایی', z=28, step=3)
    ball(S, 60, by, r, 3); ball(S, 200, by, r, 3)
    S.ar(92, 138, 28, 138, c=DR, w=6, h=18, step=3); S.ar(168, 138, 232, 138, c=DR, w=6, h=18, step=3)
    VL(S, 28, 118, 'p', 'A', z=28, step=3); VL(S, 176, 118, 'p', 'B', z=28, step=3)
    S.tx(60, 256, 'A', z=26, f='e', step=3); S.tx(200, 256, 'B', z=26, f='e', step=3)
    return S


FIGS = {n[2:].replace('_', '-'): f for n, f in list(globals().items()) if n.startswith('f_k') and callable(f)}
