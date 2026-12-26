"""grade 11, section 7: electric field, capacitors, current, graphs"""
import math
from scene_lib import Sc
from circ11 import Ckt
from fig11lib import parts

YEL = '#e6d600'
RED, BLUE, GRN = '#d11524', '#2457d6', '#12963b'


def ball(S, x, y, r=18, c='#e0403a', sign='+', step=0, tc='#ffffff', z=30):
    S.ci(x, y, r, f=c, c='#8a1a14', w=2.2, step=step)
    S.ci(x - r * .3, y - r * .3, r * .38, f='rgba(255,255,255,.35)', c=0, step=step)
    S.tx(x, y + r * .36, sign, z=z * r / 20, f='e', c=tc, step=step)


def vlabel(S, x, y, s, z=30, al=None, c='ink', step=0):
    return S.sy(x, y, parts(s), z=z, al=al, c=c, step=step)


def f_k7_01():
    S = Sc(560, 470, 1.8)
    for i, y in enumerate((60, 120, 180, 250, 320, 380)):
        S.ar(40, y, 500, y, c=YEL, w=17, h=40)
    S.tx(250, 34, 'E', z=34, f='e'); S.ar(236, 8, 262, 8, c='ink', w=2.4, h=9)
    ball(S, 70, 250, 20)
    S.tx(32, 258, 'A', z=32, f='e')
    S.ar(94, 250, 190, 250, c='red', w=4, h=17)
    S.dot(380, 250, c='ink', r=6); S.tx(414, 262, 'B', z=32, f='e')
    S.dm(70, 436, 380, 436, c='ink', w=2.4); S.tx(225, 428, 'd', z=32, f='e')
    # the charge goes from A to B (step 1): its picture appears at B and the path is drawn
    S.ln(94, 250, 360, 250, c='red', w=4, d=[8, 7], step=1)
    ball(S, 380, 250, 20, step=1)
    return S


def f_k7_02():
    S = Sc(520, 560, 1.6)
    ball(S, 410, 90, 34); ball(S, 110, 440, 34)
    vlabel(S, 440, 150, 'q_1', z=34, al='l')
    vlabel(S, 140, 500, 'q_2', z=34, al='l')
    S.ln(122, 410, 383, 130, c='guide', w=3)
    S.ln(114, 406, 126, 418, c='guide', w=3) if False else None
    S.tx(366, 52, 'B', z=32, f='e'); S.tx(62, 400, 'A', z=32, f='e')
    S.tx(240, 265, 'r', z=32, f='e', step=1)
    S.dot(122, 410, c='ink', r=6, step=1); S.dot(383, 130, c='ink', r=6, step=1)
    return S


def f_k7_19():
    """charging a capacitor: before / during / after"""
    S = Sc(830, 380, 2.0)
    texts = {0: ['بارگەی بەرئەنجام', 'نییە لەسەر لەوحەکان'], 1: ['بارگەی بەرئەنجام', 'کەمە لەسەر هەر لەوحێک'], 2: ['بڕێکی زیاتر بارگەی بەرئەنجام', 'لەسەر هەر لەوحێک هەیە']}
    names = {0: 'پێش بارگاویکردن', 1: 'لەکاتی بارگاویکردندا', 2: 'پاش بارگاویکردن'}
    lab = {0: '(أ)', 1: '(ب)', 2: '(ج)'}
    for st, ox in ((0, 570), (1, 295), (2, 20)):         # right-to-left like the book
        nd = {'p1': (ox + 105, 190), 'a': (ox + 35, 190), 'b': (ox + 35, 300), 'm': (ox + 125, 300), 'c': (ox + 215, 300), 'd': (ox + 215, 190), 'p2': (ox + 145, 190)}
        K = Ckt(1, 1, nd)
        K.items = S.items                                # draw into the same scene
        K.edge('a', 'p1', 'W'); K.edge('b', 'a', 'W'); K.edge('b', 'm', 'B', pol=1); K.edge('m', 'c', 'S', open_=(st != 1)); K.edge('c', 'd', 'W'); K.edge('d', 'p2', 'W')
        for x in (ox + 105, ox + 145): S.ln(x, 80, x, 230, c='#4b2a8f', w=11)
        # charges: left plate gets the + ones, right the −  (the net charge grows)
        ys = [100, 128, 156, 184, 212]
        nplus = {0: 0, 1: 2, 2: 4}[st]
        for i, y in enumerate(ys):
            lp = (i < nplus) or (st == 0 and i % 2 == 0)
            S.ci(ox + 88, y, 8, f='#ef5b5b' if lp else '#4ab8e8', c='#222', w=1.2)
            S.tx(ox + 88, y + 4.5, '+' if lp else '−', z=15, f='e', c='#ffffff')
            rp = (st == 0 and i % 2 == 1)
            S.ci(ox + 162, y, 8, f='#ef5b5b' if rp else '#4ab8e8', c='#222', w=1.2)
            S.tx(ox + 162, y + 4.5, '+' if rp else '−', z=15, f='e', c='#ffffff')
        for k, ln_ in enumerate(texts[st]):
            S.tx(ox + 125, 28 + k * 24, ln_, z=16, c='#334155')
        S.tx(ox + 125, 356, names[st], z=19, c='#1e293b')
        S.tx(ox + 240, 100, lab[st], z=20)
        if st == 1:
            K.loop(['a', 'b', 'm', 'c', 'd'], T=5, n=9)
    S.per = True
    return S


def f_k7_20():
    S = Sc(560, 420, 2.0)
    xs = [60 + i * 70 for i in range(7)]
    S.ln(30, 50, 530, 50, c='#34479a', w=6); S.ln(30, 350, 530, 350, c='#34479a', w=6)
    S.pl([(30, 160), (530, 160), (530, 260), (30, 260)], f='rgba(150,200,240,.45)', c=0, z=True)
    for x in xs:
        S.ci(x, 50, 13, f='#4ab8e8', c='#222', w=1.5); S.tx(x, 56, '−', z=22, f='e', c='#fff')
        S.ci(x, 350, 13, f='#ef5b5b', c='#222', w=1.5); S.tx(x, 357, '+', z=22, f='e', c='#fff')
    for x in xs[::2]:
        S.ar(x, 332, x, 266, c='#e8c860', w=8, h=24); S.ar(x, 154, x, 72, c='#e8c860', w=8, h=24)
    for x in (95, 235, 375, 515):
        S.ci(x, 185, 13, f='#ef5b5b', c='#222', w=1.5, step=1); S.tx(x, 191, '+', z=22, f='e', c='#fff', step=1)
        S.ci(x, 236, 13, f='#4ab8e8', c='#222', w=1.5, step=1); S.tx(x, 242, '−', z=22, f='e', c='#fff', step=1)
        S.ar(x, 200, x, 224, c='#e8c860', w=7, h=16, step=2)
    S.tx(305, 218, 'نەگەیەنەر', z=24, c='#1e3a5f', step=1)
    return S


def f_k7_32():
    S = Sc(600, 300, 2.0)
    S.pl([(70, 40), (520, 40), (520, 220), (70, 220)], f='#e9ecf1', c=0, z=True)
    S.pl([(70, 40), (520, 40)], c='#6b7280', w=4); S.pl([(70, 220), (520, 220)], c='#6b7280', w=4)
    S.add('ci', 0, x=70, y=130, r=0, c=0) if False else None
    S.pl([(70, 40), (50, 60), (40, 130), (50, 200), (70, 220), (90, 200), (100, 130), (90, 60), (70, 40)], f='#9ca3af', c='#6b7280', w=3, z=True)
    S.pl([(250, 50), (295, 90), (305, 130), (295, 170), (250, 210), (230, 170), (225, 130), (230, 90), (250, 50)], f='rgba(240,230,170,.65)', c=0, z=True)
    S.ar(160, 270, 340, 270, c='gold', w=13, h=30); S.tx(250, 296, 'I', z=34, f='e')
    # the electrons drift to the left (the current flows to the right)
    for (y, T) in ((78, 7), (112, 5.5), (148, 6.5), (184, 7.5)):
        S.add('cur', 0, p=[500, y, 110, y], n=3, T=T, r=12, c='#2f9de0')
    S.per = True
    S.ci(560, 70, 12, f='#2f9de0', c='#1d5f94', w=2); S.tx(560, 76, '−', z=22, f='e', c='#fff'); S.tx(560, 104, 'e', z=22, f='e')
    return S


def _axes(S, ox, oy, w, h, xl, yl, step=0):
    S.ar(ox, oy, ox + w, oy, c='ink', w=3.4, h=17, step=step)
    S.ar(ox, oy, ox, oy - h, c='ink', w=3.4, h=17, step=step)
    (xk, xs), (yk, ys) = xl, yl
    vlabel(S, ox + w, oy + 42, xs, z=30, al='r', step=step); S.tx(ox + w - 34, oy + 42, xk, z=28, al='r', step=step)
    vlabel(S, ox - 8, oy - h - 6, ys, z=30, al='r', step=step); S.tx(ox + 12, oy - h - 6, yk, z=28, al='l', step=step)


def f_k7_40():          # (a) the straight line: R = ΔV / ΔI is its slope
    S = Sc(600, 440, 1.8)
    ox, oy = 90, 370
    _axes(S, ox, oy, 450, 330, ('تەزوو', 'I'), ('جیاوازی ئەرک', 'V'))
    S.ln(ox, oy, ox + 380, oy - 300, c='#7a1f2b', w=5.5)
    x0, y0, x1, y1 = ox + 170, oy - 134, ox + 250, oy - 197
    S.ln(x0, y0, x1, y0, c='ink', w=2.6, d=[8, 6], step=1); S.ln(x1, y0, x1, y1, c='ink', w=2.6, d=[8, 6], step=1)
    vlabel(S, (x0 + x1) / 2, y0 + 30, 'ΔI', z=26, step=1); vlabel(S, x1 + 14, (y0 + y1) / 2 + 10, 'ΔV', z=26, al='l', step=1)
    vlabel(S, 505, 300, 'R = ΔV / ΔI =', z=30, al='r', step=2); S.tx(512, 300, 'لاری', z=26, al='l', step=2)
    S.tx(550, 90, '(أ)', z=26)
    return S


def f_k7_39():          # (b) a curve: the resistance changes with the current
    S = Sc(600, 440, 1.8)
    ox, oy = 90, 370
    _axes(S, ox, oy, 450, 330, ('تەزوو', 'I'), ('جیاوازی ئەرک', 'V'))
    pts = [(ox + t * 400, oy - 300 * (1 - (1 - t) ** 1.9) / 1.0) for t in [i / 40 for i in range(41)]]
    S.pl(pts, c='#7a1f2b', w=5.5)
    S.tx(550, 90, '(ب)', z=26)
    return S


def f_k7_58():          # (a) direct current, (b) alternating current
    S = Sc(600, 620, 1.8)
    # (a)
    ox, oy = 90, 220
    S.ar(ox, oy, ox + 440, oy, c='ink', w=3, h=15); S.ar(ox, oy, ox, oy - 150, c='ink', w=3, h=15)
    S.ln(ox, oy - 95, ox + 400, oy - 95, c='#c1121f', w=4.5)
    S.tx(ox + 240, oy - 120, 'تەزووی نەگۆڕ', z=24); S.tx(ox + 20, oy - 156, 'تەزوو (A)', z=22, al='l'); S.tx(ox + 400, oy + 36, 'کات (s)', z=22)
    S.tx(560, 80, '(أ)', z=24)
    # (b)
    ox, oy = 90, 470
    S.ar(ox, oy, ox + 440, oy, c='ink', w=3, h=15, step=1); S.ar(ox, oy + 70, ox, oy - 150, c='ink', w=3, h=15, step=1)
    pts = [(ox + t * 400, oy - 60 * math.sin(t * 2 * math.pi * 5)) for t in [i / 200 for i in range(201)]]
    S.pl(pts, c='#c1121f', w=4.5, step=1)
    S.tx(ox + 240, oy - 100, 'تەزووی گۆڕاو', z=24, step=1); S.tx(ox + 20, oy - 156, 'تەزوو (A)', z=22, al='l', step=1); S.tx(ox + 400, oy + 100, 'کات (s)', z=22, step=1)
    S.tx(560, 345, '(ب)', z=24, step=1)
    return S


def f_k7_59():          # the potential energy of a charge going round a simple circuit
    S = Sc(620, 640, 1.8)
    nd = {'D': (110, 190), 'A': (110, 90), 'B': (300, 90), 'Bb': (300, 190), 'M': (300, 70), 'N': (300, 140), 'C': (300, 190), 'bl': (110, 190)}
    nd = {'A': (110, 80), 'B': (330, 80), 'C': (330, 220), 'D': (110, 220), 'm': (110, 150)}
    K = Ckt(1, 1, nd); K.items = S.items
    K.edge('A', 'B', 'W'); K.edge('B', 'C', 'L', size=28); K.edge('C', 'D', 'W'); K.edge('D', 'A', 'B', pol=1)
    for k, (dx, dy) in {'A': (-26, -14), 'B': (24, -14), 'C': (24, 34), 'D': (-26, 34)}.items():
        S.tx(nd[k][0] + dx, nd[k][1] + dy, k, z=30, f='e')
    K.loop(['A', 'B', 'C', 'D', 'A'], T=7, n=9); S.per = True
    S.tx(470, 60, '(أ)', z=24)
    # graph (b)
    ox, oy = 80, 580
    S.ar(ox, oy, ox + 480, oy, c='ink', w=3, h=15, step=1); S.ar(ox, oy, ox, oy - 230, c='ink', w=3, h=15, step=1)
    S.tx(ox + 400, oy + 38, 'شوێنی بارگە', z=22, step=1); S.tx(ox + 14, oy - 240, 'ماتە وزەی کارەبایی', z=22, al='l', step=1)
    gx = [ox + 30, ox + 120, ox + 210, ox + 300, ox + 390, ox + 450]
    ptsx = [(gx[0], oy - 150), (gx[1], oy - 150), (gx[2], oy - 8), (gx[3], oy - 8), (gx[4], oy - 150), (gx[5], oy - 150)]
    S.pl(ptsx, c='#c1121f', w=4, step=1)
    for (x, y), nm in zip(ptsx[:5], ('A', 'B', 'C', 'D', 'A')):
        S.dot(x, y, c='ink', r=6, step=1); S.tx(x, y - 16 if y < oy - 50 else y + 28, nm, z=24, f='e', step=1)
    S.dot(ptsx[5][0], ptsx[5][1], c='ink', r=6, step=1); S.tx(ptsx[5][0], ptsx[5][1] - 16, 'B', z=24, f='e', step=1)
    S.tx(560, 330, '(ب)', z=24, step=1)
    return S


FIGS = {n[2:].replace('_', '-'): f for n, f in list(globals().items()) if n.startswith('f_k') and callable(f)}
