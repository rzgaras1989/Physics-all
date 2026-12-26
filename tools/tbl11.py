"""grade-11 tables rebuilt as real tables (instead of the pictures of Word tables)"""
import patches, m11
from circ11 import Ckt
from scene_lib import Sc
from fig11lib import parts

MI = lambda x: f'<mi class="mb">{x}</mi>'
MN = lambda x: f'<mn class="mb">{x}</mn>'
MO = lambda x: f'<mo>{x}</mo>'
SUB = lambda b, s: f'<msub>{b}{s}</msub>'
FR = lambda a, b: f'<mfrac><mrow>{a}</mrow><mrow>{b}</mrow></mfrac>'
EQ = '<mtext class="ku">هاوتا</mtext>'
DOTS = MO('…')


def math(*xs): return '<math>' + ''.join(xs) + '</math>'


def _sym(par):
    """small drawings of two resistors in series / in parallel"""
    if par:
        nd = {'a': (50, 90), 'b': (110, 90), 'c': (230, 90), 'd': (290, 90), 'e': (110, 160), 'f': (230, 160)}
        S = Ckt(340, 220, nd)
        S.edge('b', 'c', 'R', size=70); S.edge('a', 'b', 'W'); S.edge('c', 'd', 'W'); S.edge('b', 'e', 'W'); S.edge('e', 'f', 'R', size=70); S.edge('f', 'c', 'W')
        S.junction('b'); S.junction('c'); S.dot(50, 90, c='ink', r=7); S.dot(290, 90, c='ink', r=7)
    else:
        nd = {'a': (40, 80), 'b': (130, 80), 'c': (240, 80), 'd': (330, 80)}
        S = Ckt(370, 160, nd)
        S.edge('a', 'b', 'R', size=70); S.edge('b', 'c', 'R', size=70); S.edge('c', 'd', 'W'); S.dot(40, 80, c='ink', r=7); S.dot(330, 80, c='ink', r=7)
    S.per = False
    return S


def _anim(idg, S, w=300):
    return {'id': idg(), 't': 'anim', 'k': 'scene', 'sc': S.to_dict(), 'w': w, 'fx': 1}


def k8_24(idg):
    P = patches.P
    def cell(*kids): return {'kids': list(kids)}
    def p(h, a='c'): return P(idg, h, a)
    rows = [
        [{'h': '<span class="tcap"><b class="tnum">خشتەی <bdi dir="ltr">2-8</bdi></b><b>بەرگرە دوایەکەکان و بەرگرە هاوڕێکەکان</b></span>', 'cs': 3}],
        ['', 'دوایەک', 'هاوڕێك'],
    ]
    t = patches.table(idg, rows, head_rows=2)
    t['rows'][0][0]['kids'][0]['a'] = 'c'
    body = [
        ('وێنەی نواندن', [_anim(idg, _sym(False))], [_anim(idg, _sym(True))]),
        ('تەزوو', [p(math(MI('I'), MO('='), SUB(MI('I'), MN(1)), MO('='), SUB(MI('I'), MN(2)), MO('='), SUB(MI('I'), MN(3)), DOTS)), p('لەهەموو بەرگرییەکاندا یەکسانە')],
         [p(math(MI('I'), MO('='), SUB(MI('I'), MN(1)), MO('+'), SUB(MI('I'), MN(2)), MO('+'), SUB(MI('I'), MN(3)), DOTS)), p('کۆی تەزووی لقەکانە')]),
        ('جیاوازی ئەرک', [p(math(MO('Δ'), MI('V'), MO('='), MO('Δ'), SUB(MI('V'), MN(1)), MO('+'), MO('Δ'), SUB(MI('V'), MN(2)), MO('+'), MO('Δ'), SUB(MI('V'), MN(3)), DOTS)), p('کۆی جیاوازی ئەرکەکانە')],
         [p(math(MO('Δ'), MI('V'), MO('='), MO('Δ'), SUB(MI('V'), MN(1)), MO('='), MO('Δ'), SUB(MI('V'), MN(2)), MO('='), MO('Δ'), SUB(MI('V'), MN(3)), DOTS)), p('هەمان جیاوازی ئەرک لەسەر هەموو بەرگرییەکانە')]),
        ('بەرگرە هاوتا', [p(math(SUB(MI('R'), EQ), MO('='), SUB(MI('R'), MN(1)), MO('+'), SUB(MI('R'), MN(2)), MO('+'), SUB(MI('R'), MN(3)), DOTS)), p('کۆی هەموو تاکە بەرگرییەکانە')],
         [p(math(FR(MN(1), SUB(MI('R'), EQ)), MO('='), FR(MN(1), SUB(MI('R'), MN(1))), MO('+'), FR(MN(1), SUB(MI('R'), MN(2))), MO('+'), FR(MN(1), SUB(MI('R'), MN(3))), DOTS)), p('هەڵگەڕاوی کۆی هەڵگەڕاوەی بەرگرەکانە')]),
    ]
    for lab, a, b in body:
        t['rows'].append([{'bg': patches.HEAD, 'kids': [P(idg, f'<b>{lab}</b>', 'c')]}, cell(*a), cell(*b)])
    return [t]


def k8_45(idg):
    P = patches.P
    rows = [
        [{'h': '<span class="tcap"><b class="tnum">خشتەی <bdi dir="ltr">3-8</bdi></b><b>بەرگرییە دوایەکەکان و هاوڕێکەکان</b></span>', 'cs': 3}],
        ['', 'دوایەک', 'هاوڕێك'],
        ['تەزوو', 'تەزووی گشتی یەکسانە', 'تەزووەکان کۆبکەوە بۆ دۆزینەوەی تەزووی گشتی'],
        ['جیاوازی ئەرک', 'کۆیان بکەرەوە بۆ دۆزینەوەی جیاوازی ئەرکی گشتی', 'هەر هەمان نرخی جیاوازی ئەرکی گشتییە (سەرچاوەکەیە)'],
    ]
    t = patches.table(idg, rows, head_rows=2)
    for r in t['rows'][2:]:
        r[0]['bg'] = patches.HEAD
        r[0]['kids'][0]['h'] = f'<b>{r[0]["kids"][0]["h"]}</b>'
    return [t]


def _rodscene(items, W=300, H=120):
    from scene_lib import Sc
    from fig11lib import parts
    S = Sc(W, H, 1.8)
    S.per = False
    for it in items:
        k = it[0]
        if k == 'rod':
            _, x1, x2, y, th, col = it
            S.ln(x1, y, x2, y, c=col, w=th)
            S.ln(x1, y - th * .22, x2, y - th * .22, c='rgba(255,255,255,.45)', w=max(2, th * .22))
        elif k == 'dim':
            _, x1, x2, y, lab = it
            S.dm(x1, y, x2, y, c='ink', w=2.2, h=10); S.sy((x1 + x2) / 2, y + 22, parts(lab), z=24, al=None)
        elif k == 'tx':
            _, x, y, s = it
            S.tx(x, y, s, z=24)
        elif k == 'sy':
            _, x, y, s = it
            S.sy(x, y, parts(s), z=26)
        elif k == 'therm':
            _, x, y, lvl = it
            S.ln(x, y - 30, x, y + 30, c='#9ca3af', w=9); S.ln(x, y + 30 - lvl, x, y + 30, c='#d11524', w=5)
    return S


CU, FE = '#d9822b', '#a3aab5'


def k7_41(idg):
    P = patches.P
    rows = [
        [{'h': '<span class="tcap"><b class="tnum">خشتەی <bdi dir="ltr">2-7</bdi></b><b>ئەو هۆکارانەی کاردەکەنە سەر بەرگری</b></span>', 'cs': 3}],
        ['هۆکار', 'بەرگری کەمتر', 'بەرگری زیاتر'],
    ]
    t = patches.table(idg, rows, head_rows=2)
    body = [
        ('درێژی', [('rod', 40, 130, 40, 16, CU), ('dim', 40, 130, 80, 'L_1')], [('rod', 40, 260, 40, 16, CU), ('dim', 40, 260, 80, 'L_2')]),
        ('ڕووبەری پانە بڕگە', [('rod', 40, 250, 52, 34, CU), ('sy', 145, 108, 'A_1')], [('rod', 40, 250, 52, 12, CU), ('sy', 145, 108, 'A_2')]),
        ('جۆری ماددە', [('rod', 40, 250, 46, 18, CU), ('tx', 145, 96, 'مس')], [('rod', 40, 250, 46, 18, FE), ('tx', 145, 96, 'ئاسن')]),
        ('پلەی گەرمی', [('rod', 30, 230, 56, 18, CU), ('therm', 260, 56, 14), ('sy', 130, 104, 'T_1')], [('rod', 30, 230, 56, 18, CU), ('therm', 260, 56, 40), ('sy', 130, 104, 'T_2')]),
    ]
    for lab, a, b in body:
        t['rows'].append([{'bg': patches.HEAD, 'kids': [P(idg, f'<b>{lab}</b>', 'c')]},
                          {'kids': [_anim(idg, _rodscene(a), 290)]}, {'kids': [_anim(idg, _rodscene(b), 290)]}])
    return [t]


def k1_15(idg):
    P = patches.P
    V = math(SUB(MI('v'), MI('i')))
    A = math(MI('a'))
    rows = [['جووڵە', V, A],
            ['خێرابوون', '+', '+'], ['خێرابوون', '−', '−'],
            ['هێواش بوون', '+', '−'], ['هێواش بوون', '−', '+'],
            ['خێرایی نەگۆڕ (تاودان = سفر)', '+ یان −', 'سفر'],
            ['خێرابوون لە وەستانەوە', 'سفر', '+ یان −'],
            ['مانەوە لە باری وەستاندا', 'سفر', 'سفر']]
    t = patches.table(idg, rows, head_rows=1)
    for r in t['rows'][1:]:
        r[0]['bg'] = patches.HEAD
    return [t]


def k1_08(idg):
    import f11_k1, figs11
    sc = f11_k1.f_k1_08()
    out = [figs11._anim(idg, sc, 600)]
    out += figs11._cap(idg, '7-1', 'دەتوانرێت خێرایی ساتی لە هەر ساتێکی دیاریکراودا دیاری بکرێت بە پێوانی لاری لێکەوتی چەماوەکە لەو خاڵەدا.')
    rows = [[{'h': '<span class="tcap"><b class="tnum">خشتەی <bdi dir="ltr">2-1</bdi></b><b>داتاکانی (خێرایی – کات)</b></span>', 'cs': 2}],
            [math(MI('t'), '<mtext> (s)</mtext>'), math(MI('v'), '<mtext> (m/s)</mtext>')]]
    for t_, v_ in ((0, 0), (1, 4), (2, 8), (3, 12), (4, 16)):
        rows.append(['%.1f' % t_, '%.1f' % v_])
    t = patches.table(idg, rows, head_rows=2)
    t['rows'][0][0]['kids'][0]['a'] = 'c'
    return out + [t]



def _col_scene(kind):
    """k5-58 : one collision, before (left) and after (right), with the velocities and momenta"""
    from f11_k5 import VL, DR, TL
    from f11_k3 import A as AR
    S = Sc(600, 250, 1.8)
    C1 = ('#dff4f6', '#1b6f86'); C2 = ('#e1e5f6', '#1e2f6e')
    def disc(x, y, r, c, st=0): S.ci(x, y, r, f=c[0], c=c[1], w=2.6, step=st)
    # before
    disc(60, 90, 24, C1); disc(210, 90, 34, C2)
    S.sy(60, 38, parts('m_1'), z=26); S.sy(210, 38, parts('m_2'), z=26)
    AR(S, 60, 90, 112, 90, c=DR, w=4.5, h=15); AR(S, 210, 90, 120, 90, c=DR, w=4.5, h=15)
    VL(S, 92, 150, 'v', '1,i', z=22); VL(S, 168, 150, 'v', '2,i', z=22)
    AR(S, 40, 188, 90, 188, c=TL, w=7, h=16); AR(S, 215, 188, 130, 188, c=TL, w=7, h=16)
    VL(S, 52, 238, 'p', '1,i', z=22); VL(S, 160, 238, 'p', '2,i', z=22)
    # after
    if kind == 0:
        disc(430, 90, 24, C1); disc(458, 90, 34, C2); S.sy(444, 38, parts('m_1 + m_2'), z=26)
        AR(S, 450, 90, 410, 90, c=DR, w=4.5, h=15); VL(S, 372, 140, 'v', 'f', z=22)
        AR(S, 460, 188, 410, 188, c=TL, w=7, h=16); VL(S, 410, 238, 'p', 'f', z=22)
    elif kind == 1:
        disc(400, 90, 24, C1); disc(540, 90, 34, C2)
        S.sy(400, 38, parts('m_1'), z=26); S.sy(540, 38, parts('m_2'), z=26)
        AR(S, 400, 90, 300, 90, c=DR, w=4.5, h=15); AR(S, 540, 90, 570, 90, c=DR, w=4.5, h=15)
        VL(S, 340, 150, 'v', '1,f', z=22); VL(S, 548, 150, 'v', '2,f', z=22)
        AR(S, 430, 188, 345, 188, c=TL, w=7, h=16); AR(S, 520, 188, 548, 188, c=TL, w=7, h=16)
        VL(S, 380, 238, 'p', '1,f', z=22); VL(S, 520, 238, 'p', '2,f', z=22)
    else:
        disc(400, 90, 24, C1); disc(500, 90, 34, C2)
        S.sy(400, 38, parts('m_1'), z=26); S.sy(500, 38, parts('m_2'), z=26)
        AR(S, 400, 90, 350, 90, c=DR, w=4.5, h=15); AR(S, 500, 90, 450, 90, c=DR, w=4.5, h=15)
        VL(S, 345, 150, 'v', '1,f', z=22); VL(S, 462, 150, 'v', '2,f', z=22)
        AR(S, 425, 188, 385, 188, c=TL, w=6, h=14); AR(S, 520, 188, 485, 188, c=TL, w=6, h=14)
        VL(S, 378, 238, 'p', '1,f', z=22); VL(S, 470, 238, 'p', '2,f', z=22)
    S.ln(300, 20, 300, 240, c='#c4cad6', w=1.6, d=[6, 6])
    return S


def k5_58(idg):
    P = patches.P
    rows = [['جۆری بەریەککەوتن', 'وەسف']]
    t = patches.table(idg, rows, head_rows=1)
    data = [('تەواو ناجیڕ', 'دوو تەنە بەریەککەوتووەکە بەیەکەوە دەنووسێن و خێرایییان دەبێتە یەك.', 'تەوژمی بەهێڵ', 0),
            ('جیڕ', 'هەردوو تەنە بەریەککەوتووەکە دەگەڕێنەوە و بەجیا دەجووڵێن.', 'تەوژمی بەهێڵ و جووڵەوزە', 1),
            ('ناجیڕ', 'شێوەی دوو تەنەکە دەگۆڕێن دوای بەریەککەوتنیان بەجۆرێك جووڵەوزە کەم دەکات لە کاتێکدا هەردوو تەنەکە بەجیا لەسەر جووڵە بەردەوام دەبن.', 'تەوژمی بەهێڵ', 2)]
    for nm, ds, cons, kd in data:
        t['rows'].append([{'bg': patches.HEAD, 'kids': [P(idg, f'<b>{nm}</b>', 'c')]},
                          {'kids': [P(idg, ds, 'j'), P(idg, f'<b>پارێزراو:</b> {cons}', 'j')]}])
        t['rows'].append([{'kids': [_anim(idg, _col_scene(kd), 620)], 'cs': 2}])
    return [t]


TABLES = {'k5-58': k5_58, 'k1-15': k1_15, 'k1-08': k1_08, 'k7-41': k7_41, 'k8-24': k8_24, 'k8-45': k8_45}
