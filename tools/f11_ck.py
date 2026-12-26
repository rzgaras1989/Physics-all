"""grade 11, sections 7-8: circuit diagrams (electric circuits drawn with charges that drift round the loop)"""
from circ11 import Ckt
from fig11lib import parts


def _lab(S, x, y, s, z=30, al=None, c='ink'): S.lab(x, y, s, z=z, al=al, c=c)


# ---------------------------------------------------------------- figure 5-8 .. 8-8 (the first circuits)
def f_k8_08():          # returns two figures (captions «5-8», «6-8»)
    nd = {'a': (60, 70), 'b': (180, 70), 'c': (300, 70), 'd': (420, 70), 'e': (420, 190), 'f': (280, 190), 'g': (60, 190)}
    A = Ckt(480, 260, nd)
    A.edge('a', 'b', 'R', 'R_1', lside=-1); A.edge('b', 'c', 'R', 'R_2', lside=-1); A.edge('c', 'd', 'W'); A.edge('d', 'e', 'W'); A.edge('e', 'f', 'B', pol=1); A.edge('f', 'g', 'W'); A.edge('g', 'a', 'W')
    A.loop(['a', 'b', 'c', 'd', 'e', 'f', 'g', 'a'], T=8)
    nd = {'a': (60, 70), 'b': (140, 70), 'c': (230, 70), 'd': (420, 70), 'e': (420, 190), 'f': (310, 190), 'g': (230, 190), 'h': (60, 190)}
    nd = {'a': (60, 60), 'b': (240, 60), 'c': (420, 60), 'd': (420, 190), 'e': (320, 190), 'f': (60, 190)}
    B = Ckt(480, 260, nd)
    B.edge('a', 'b', 'L'); B.edge('b', 'c', 'W'); B.edge('c', 'd', 'W'); B.edge('d', 'e', 'B', pol=1); B.edge('e', 'f', 'S', open_=True)
    B.edge('f', 'a', 'W')
    return [(A, '5-8', None), (B, '6-8', None)]


def f_k8_10():          # «7-8» a closed circuit, «8-8» the loop is broken
    nd = {'a': (60, 60), 'b': (240, 60), 'c': (420, 60), 'd': (420, 190), 'e': (250, 190), 'f': (60, 190)}
    A = Ckt(480, 260, nd)
    A.edge('a', 'b', 'L'); A.edge('b', 'c', 'W'); A.edge('c', 'd', 'W'); A.edge('d', 'e', 'B', pol=1); A.edge('e', 'f', 'S', open_=False); A.edge('f', 'a', 'W')
    A.loop(['a', 'b', 'c', 'd', 'e', 'f', 'a'], T=7, n=12)
    nd = {'a': (110, 60), 'b': (300, 60), 'c': (300, 130), 'd': (300, 220)}
    B = Ckt(480, 260, nd)
    B.edge('a', 'b', 'L'); B.edge('b', 'c', 'W'); B.edge('c', 'd', 'B', pol=1)
    B.dot(*nd['d'], c='ink', r=6); B.dot(*nd['a'], c='ink', r=6)
    return [(A, '7-8', None), (B, '8-8', None)]


def f_k8_14():          # «10-8» : two resistors in series and their equivalent
    nd = {'a': (60, 70), 'b': (180, 70), 'c': (330, 70), 'd': (450, 70), 'e': (450, 190), 'f': (320, 190), 'g': (60, 190)}
    A = Ckt(520, 260, nd)
    A.edge('a', 'b', 'R', 'R_2', lside=-1); A.edge('b', 'c', 'R', 'R_1', lside=-1); A.edge('c', 'd', 'W'); A.edge('d', 'e', 'W'); A.edge('e', 'f', 'B', pol=1); A.edge('f', 'g', 'W'); A.edge('g', 'a', 'W')
    A.lab(36, 40, '(أ)', z=28)
    A.loop(['a', 'b', 'c', 'd', 'e', 'f', 'g', 'a'], T=8)
    B = Ckt(520, 190, {'a': (60, 90), 'b': (460, 90)})
    B.edge('a', 'b', 'R', 'R_{هاوتا}', lside=-1, size=110)
    B.ar(400, 150, 140, 150, c='gold', w=10, h=26, step=0)
    B.lab(100, 150, 'I', z=34)
    B.lab(36, 30, '(ب)', z=28)
    B.cur(['a', 'b'])
    return [(A, None, None), (B, '10-8', 'هەردوو بەرگرییە ڕاستەقینەکەی سوورەکە (أ) هەمان کاریگەری بەرگرییە هاوتاکەیان (ب) هەیە لەسەر تەزوو.')]


def f_k8_16():
    nd = {'a': (60, 70), 'b': (210, 70), 'c': (370, 70), 'd': (540, 70), 'e': (610, 70), 'f': (610, 280), 'g': (500, 280), 'h': (410, 280), 'i': (210, 280), 'j': (60, 280)}
    S = Ckt(680, 340, nd)
    S.edge('a', 'b', 'R', '4.0 Ω', lside=-1); S.edge('b', 'c', 'R', '5.0 Ω', lside=-1); S.edge('c', 'd', 'R', '7.0 Ω', lside=-1); S.edge('d', 'e', 'W')
    S.edge('e', 'f', 'W'); S.edge('f', 'g', 'W'); S.edge('g', 'h', 'B', pol=1); S.edge('h', 'i', 'W'); S.edge('i', 'j', 'R', '2.0 Ω', lside=1); S.edge('j', 'a', 'W')
    S.lab(455, 335, '9.0 V', z=30)
    S.loop(['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'a'], T=8)
    return S


def f_k8_35():          # «14-8» : five identical bulbs, three batteries
    S = Ckt(760, 400, {})
    def lamp(x0, nb, letters, name=None):
        pass
    # (أ): one bulb
    S.nd = {'a1': (60, 120), 'a2': (190, 120), 'a3': (190, 330), 'a4': (125, 330), 'a5': (60, 330)}
    S.edge('a1', 'a2', 'L'); S.edge('a2', 'a3', 'W'); S.edge('a3', 'a4', 'B', pol=1); S.edge('a4', 'a5', 'W'); S.edge('a5', 'a1', 'W')
    S.lab(125, 52, '(أ)', z=26)
    # (ب)(ج): two bulbs in series
    S.nd.update({'b1': (270, 120), 'b2': (350, 120), 'b3': (460, 120), 'b4': (540, 120), 'b5': (540, 330), 'b6': (405, 330), 'b7': (270, 330)})
    S.edge('b1', 'b2', 'W') if False else None
    S.edge('b1', 'b3', 'W') if False else None
    S.nd.update({'bl': (270, 120), 'bm': (405, 120), 'br': (540, 120)})
    S.edge('bl', 'bm', 'L'); S.edge('bm', 'br', 'L'); S.edge('br', 'b5', 'W'); S.edge('b5', 'b6', 'B', pol=1); S.edge('b6', 'b7', 'W'); S.edge('b7', 'bl', 'W')
    S.lab(338, 52, '(ج)', z=26); S.lab(472, 52, '(ب)', z=26)
    # (د)(هـ): two bulbs in parallel
    S.nd.update({'d1': (620, 120), 'd2': (740, 120), 'd3': (740, 330), 'd4': (680, 330), 'd5': (620, 330), 'e1': (620, 225), 'e2': (740, 225)})
    S.edge('d1', 'd2', 'L'); S.edge('e1', 'e2', 'L'); S.edge('d2', 'e2', 'W'); S.edge('e2', 'd3', 'W'); S.edge('d3', 'd4', 'B', pol=1); S.edge('d4', 'd5', 'W'); S.edge('d5', 'e1', 'W'); S.edge('e1', 'd1', 'W')
    S.junction('e1'); S.junction('e2')
    S.lab(680, 52, '(د)', z=26); S.lab(680, 185, '(هـ)', z=26)
    return S


def _ladder(vbat, hl='2.0 Ω', hi=False, W=640, H=380):
    nd = {'a': (70, 90), 'b': (190, 90), 'c': (320, 90), 'd': (450, 90), 'e': (560, 90), 'f': (190, 170), 'g': (450, 170),
          'h': (70, 300), 'i': (560, 300), 'j': (440, 300), 'k': (330, 300), 'l': (250, 300)}
    S = Ckt(W, H, nd)
    S.edge('a', 'b', 'W', step=0); S.edge('b', 'c', 'R', '6.0 Ω', lside=-1); S.edge('c', 'd', 'R', hl, lside=-1, c='#d11524' if hi else 'ink')
    S.edge('d', 'e', 'W'); S.edge('b', 'f', 'W'); S.edge('f', 'g', 'R', '4.0 Ω', lside=1, size=84); S.edge('g', 'd', 'W')
    S.edge('e', 'i', 'R', '1.0 Ω', lside=1); S.edge('i', 'j', 'W'); S.edge('j', 'k', 'B', pol=1); S.edge('k', 'l', 'W'); S.edge('l', 'h', 'R', '3.0 Ω', lside=1)
    S.edge('h', 'a', 'R', '6.0 Ω', lside=-1)
    S.junction('b'); S.junction('d')
    S.lab(385, 345, vbat, z=30)
    S.loop(['a', 'b', 'c', 'd', 'e', 'i', 'j', 'k', 'l', 'h', 'a'], T=9)
    return S


def f_k8_37(): return _ladder('9.0 V')
def f_k8_46(): return _ladder('99.0 V', hi=True)


def f_k8_40():
    nd = {'a': (40, 80), 'b': (190, 80), 'c': (330, 80), 'd': (400, 80), 'e': (400, 160), 'f': (690, 160), 'g': (690, 80), 'm': (550, 80), 'p': (760, 80), 'q': (900, 80)}
    S = Ckt(960, 260, nd)
    S.edge('a', 'b', 'R'); S.edge('b', 'c', 'R'); S.edge('c', 'd', 'W'); S.edge('d', 'm', 'R', '6.0 Ω', lside=-1); S.edge('m', 'g', 'R', '2.0 Ω', lside=-1)
    S.edge('d', 'e', 'W'); S.edge('e', 'f', 'R', '4.0 Ω', lside=1); S.edge('f', 'g', 'W'); S.edge('g', 'p', 'W'); S.edge('p', 'q', 'R')
    S.junction('d'); S.junction('g'); S.dot(*nd['a'], c='ink', r=7); S.dot(*nd['q'], c='ink', r=7)
    return S


def f_k8_39():          # the circuit is reduced step by step (a) -> (d)
    S = Ckt(780, 980, {})
    z = 24
    P, Q = '#7c3aed', '#2457d6'
    # ---- row 1
    y = 120
    S.nd = {'s': (30, y), 'a': (120, y), 'j1': (170, y), 'b': (270, y), 'c': (380, y), 'j2': (440, y), 'd': (540, y), 'e': (660, y), 'f': (760, y), 'u1': (170, y + 80), 'u2': (440, y + 80)}
    S.edge('s', 'a', 'R', '1.0 Ω', lside=-1, size=56, lz=z); S.edge('a', 'j1', 'W'); S.edge('j1', 'b', 'W'); S.edge('b', 'c', 'R', '2.0 Ω', lside=-1, size=64, lz=z); S.edge('c', 'j2', 'R', '6.0 Ω', lside=-1, size=64, lz=z)
    S.edge('j1', 'u1', 'W'); S.edge('u1', 'u2', 'R', '4.0 Ω', lside=1, size=64, lz=z); S.edge('u2', 'j2', 'W')
    S.edge('j2', 'd', 'W'); S.edge('d', 'e', 'R', '6.0 Ω', lside=-1, size=64, lz=z); S.edge('e', 'f', 'R', '3.0 Ω', lside=-1, size=64, lz=z)
    S.junction('j1'); S.junction('j2')
    S.ln(222, y + 52, 430, y + 52, c=P, w=3, step=1) if False else None
    S.ar(405, y + 70, 405, y + 170, c='violet', w=4, h=14, step=1); S.lab(447, y + 128, '(ب)', z=26, c=P, step=1)
    S.ar(650, y + 40, 650, y + 170, c='blue', w=4, h=14, step=1); S.lab(692, y + 138, '(أ)', z=26, c=Q, step=1)
    # ---- row 2
    y = 360
    S.nd.update({'s2': (30, y), 'a2': (120, y), 'j3': (170, y), 'b2': (320, y), 'j4': (440, y), 'd2': (540, y), 'f2': (760, y), 'u3': (170, y + 80), 'u4': (440, y + 80)})
    S.edge('s2', 'a2', 'R', '1.0 Ω', lside=-1, size=56, lz=z, step=1); S.edge('a2', 'j3', 'W', step=1); S.edge('j3', 'b2', 'W', step=1); S.edge('b2', 'j4', 'R', '8.0 Ω', lside=-1, size=64, lz=z, step=1)
    S.edge('j3', 'u3', 'W', step=1); S.edge('u3', 'u4', 'R', '4.0 Ω', lside=1, size=64, lz=z, step=1); S.edge('u4', 'j4', 'W', step=1)
    S.edge('j4', 'd2', 'W', step=1); S.edge('d2', 'f2', 'R', '9.0 Ω', lside=-1, size=64, lz=z, step=1)
    S.junction('j3', step=1); S.junction('j4', step=1)
    S.ar(405, y + 70, 405, y + 170, c='green', w=4, h=14, step=2); S.lab(447, y + 128, '(ج)', z=26, c='#12963b', step=2)
    # ---- row 3
    y = 650
    S.nd.update({'s3': (110, y), 'a3': (270, y), 'b3': (430, y), 'd3': (690, y)})
    S.edge('s3', 'a3', 'R', '1.0 Ω', lside=-1, size=64, lz=z, step=2); S.edge('a3', 'b3', 'R', '2.7 Ω', lside=-1, size=64, lz=z, step=2); S.edge('b3', 'd3', 'R', '9.0 Ω', lside=-1, size=64, lz=z, step=2)
    S.ar(400, y + 40, 400, y + 110, c='blue', w=4, h=14, step=3); S.lab(442, y + 78, '(د)', z=26, c=Q, step=3)
    # ---- row 4
    S.nd.update({'t1': (250, 810), 't2': (530, 810), 't3': (530, 920), 't4': (390, 920), 't5': (250, 920)})
    S.edge('t1', 't2', 'R', '12.7 Ω', lside=-1, size=70, lz=z, step=3); S.edge('t2', 't3', 'W', step=3); S.edge('t3', 't4', 'B', pol=1, step=3); S.edge('t4', 't5', 'W', step=3); S.edge('t5', 't1', 'W', step=3)
    S.lab(390, 963, '9.0 V', z=26, step=3)
    return S


f_k8_48 = f_k8_39


def f_k8_41():          # fig. 16-8
    nd = {'tl': (110, 70), 'tr': (260, 70), 'm': (260, 190), 'mr': (400, 190), 'br2': (400, 310), 'bm': (260, 310), 'bl': (110, 310), 'ml': (110, 190)}
    S = Ckt(560, 380, nd)
    S.edge('tl', 'tr', 'W'); S.edge('tr', 'm', 'R', 'R_a', lside=1); S.edge('m', 'bm', 'R', 'R_b', lside=1); S.edge('m', 'mr', 'W'); S.edge('mr', 'br2', 'R', 'R_c', lside=1)
    S.edge('br2', 'bm', 'W'); S.edge('bm', 'bl', 'W'); S.edge('bl', 'ml', 'B', pol=1); S.edge('ml', 'tl', 'W')
    S.junction('m'); S.junction('bm')
    S.lab(40, 190, '40.0 V', z=30, al='r')
    S.loop(['tl', 'tr', 'm', 'mr', 'br2', 'bm', 'bl', 'ml', 'tl'], T=9)
    return S


def f_k8_43():          # fig. 17-8
    nd = {'tl': (130, 70), 'p1': (210, 70), 'p2': (370, 70), 'tr': (470, 70), 'a1': (210, 140), 'a2': (370, 140), 'j': (470, 225), 'e1': (600, 225), 'e2': (600, 375), 'bm': (470, 375), 'bl': (130, 375), 'ml': (130, 225)}
    S = Ckt(720, 450, nd)
    S.edge('tl', 'p1', 'W'); S.edge('p1', 'p2', 'R', 'R_a', lside=-1); S.edge('p1', 'a1', 'W'); S.edge('a1', 'a2', 'R', 'R_b', lside=1); S.edge('a2', 'p2', 'W'); S.edge('p2', 'tr', 'W')
    S.edge('tr', 'j', 'R', 'R_c', lside=1)
    S.edge('j', 'bm', 'R', 'R_d', lside=-1); S.edge('j', 'e1', 'W'); S.edge('e1', 'e2', 'R', 'R_e', lside=1); S.edge('e2', 'bm', 'W'); S.edge('bm', 'bl', 'W')
    S.edge('bl', 'ml', 'B', pol=1); S.edge('ml', 'tl', 'W')
    S.junction('p1'); S.junction('p2'); S.junction('j'); S.junction('bm')
    S.lab(70, 300, '25.0 V', z=30, al='r')
    S.loop(['tl', 'p1', 'p2', 'tr', 'j', 'bm', 'bl', 'ml', 'tl'], T=9)
    return S


def f_k8_50():
    nd = {'tl': (70, 110), 'p1': (150, 110), 'pm': (290, 110), 'p2': (430, 110), 'q1': (150, 215), 'q2': (430, 215), 'tr': (510, 110), 'j': (510, 160), 'k': (510, 350), 'jl': (650, 160), 'kl': (650, 350), 'bm': (320, 430), 'bl': (70, 430), 'bk': (510, 430), 'ml': (70, 275)}
    S = Ckt(760, 520, nd)
    z = 26
    S.edge('tl', 'p1', 'W'); S.edge('p1', 'pm', 'R', 'R_a = \n5.0 Ω', lside=-1, size=90, lz=z); S.edge('pm', 'p2', 'R', 'R_b = \n7.0 Ω', lside=-1, size=90, lz=z); S.edge('p2', 'tr', 'W')
    S.edge('p1', 'q1', 'W'); S.edge('q1', 'q2', 'R', 'R_c = \n4.0 Ω', lside=1, size=90, lz=z); S.edge('q2', 'p2', 'W')
    S.edge('tr', 'j', 'W'); S.edge('j', 'k', 'R', 'R_d = \n4.0 Ω', lside=-1, lz=z); S.edge('j', 'jl', 'W'); S.edge('jl', 'kl', 'R', 'R_e = \n4.0 Ω', lside=1, lz=z); S.edge('kl', 'k', 'W')
    S.edge('k', 'bk', 'W'); S.edge('bk', 'bm', 'W'); S.edge('bm', 'bl', 'R', 'R_f = 2.0 Ω', lside=1, size=90, lz=z)
    S.edge('bl', 'ml', 'B', pol=1); S.edge('ml', 'tl', 'W')
    S.junction('p1'); S.junction('p2'); S.junction('j'); S.junction('k')
    S.lab(30, 275, '14.0 V', z=28, al='r')
    S.loop(['tl', 'p1', 'pm', 'p2', 'tr', 'j', 'k', 'bk', 'bm', 'bl', 'ml', 'tl'], T=11)
    return S


def f_k8_51():
    nd = {'tl': (90, 80), 'tm': (320, 80), 'tr': (600, 80), 'ml': (90, 200), 'bl': (90, 330), 'bm': (320, 330), 'br': (600, 330)}
    S = Ckt(720, 420, nd)
    S.edge('tl', 'tm', 'R', '5.0 Ω', lside=-1); S.edge('tm', 'tr', 'R', '5.0 Ω', lside=-1); S.edge('tr', 'br', 'W')
    S.edge('tm', 'bm', 'R', '5.0 Ω', lside=1); S.edge('bm', 'bl', 'R', '1.5 Ω', lside=1); S.edge('bm', 'br', 'R', '5.0 Ω', lside=1)
    S.edge('bl', 'ml', 'B', pol=1); S.edge('ml', 'tl', 'W')
    S.junction('tm'); S.junction('bm')
    S.lab(190, 215, '18.0 V', z=32, al='l')
    S.loop(['tl', 'tm', 'tr', 'br', 'bm', 'bl', 'ml', 'tl'], T=9)
    return S


f_k8_53 = f_k8_51
f_k8_55 = f_k8_51


def f_k8_61():          # three appliances on one 220 V line
    nd = {'t1': (150, 70), 't2': (590, 70), 'm1': (150, 195), 'm2': (590, 195), 'n1': (150, 320), 'n2': (590, 320), 'tl': (60, 70), 'tr': (680, 70), 'bl': (60, 430), 'br': (680, 430), 'ac': (200, 430), 'ac2': (340, 430), 'sw': (480, 430), 'sw2': (600, 430)}
    S = Ckt(760, 500, nd)
    z = 24
    S.edge('t1', 't2', 'R', '16.9 Ω', lside=-1, size=84, lz=z); S.edge('m1', 'm2', 'R', '8.0 Ω', lside=-1, lz=z); S.edge('n1', 'n2', 'R', '10.0 Ω', lside=-1, lz=z)
    S.tx(370, 108, 'فرنی نان برژاندن', z=20, c='#6b7a93'); S.tx(370, 233, 'مایکرۆڤێف', z=20, c='#6b7a93'); S.tx(370, 358, 'فرنی گەنمەشامی برژاندن', z=20, c='#6b7a93')
    S.edge('t1', 'm1', 'W'); S.edge('m1', 'n1', 'W'); S.edge('t2', 'm2', 'W'); S.edge('m2', 'n2', 'W')
    S.edge('t1', 'tl', 'W'); S.edge('t2', 'tr', 'W'); S.edge('tl', 'bl', 'W'); S.edge('tr', 'br', 'W'); S.edge('n1', 'bl', 'W') if False else None
    S.edge('n1', 'n1', 'W') if False else None
    S.edge('bl', 'ac', 'W'); S.edge('ac', 'ac2', 'AC'); S.edge('ac2', 'sw', 'W'); S.edge('sw', 'sw2', 'S', open_=False); S.edge('sw2', 'br', 'W')
    S.lab(270, 480, '220 V', z=26)
    S.lab(540, 480, '0.10 Ω', z=24); S.tx(540, 392, 'سویچی بڕەر', z=20, c='#6b7a93')
    S.edge('n1', 'n1', 'W') if False else None
    S.junction('m1'); S.junction('m2')
    S.loop(['t1', 't2', 'tr', 'br', 'sw2', 'sw', 'ac2', 'ac', 'bl', 'tl', 't1'], T=10, n=20)
    return S


FIGS = {n[2:].replace('_', '-'): f for n, f in list(globals().items()) if n.startswith('f_k') and callable(f)}
