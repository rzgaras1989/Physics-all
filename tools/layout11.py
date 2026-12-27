"""grade 11, part 1: the page layout of the PRINTED / Word book (export_data.py calls apply() on the final blocks of k1).
His page-by-page instructions (section 1-1), done with the export-only block flags:
  pb:1            this block begins a new page
  seq + keep:1    the kids are kept on one page
  seq + side:1    kids[0] = a figure that stands to the LEFT of the text blocks kids[1:]
The app (c/*.bin) never sees any of this."""
import copy, re
import figs11
import f11_k1x

CL = lambda a, b, t: f'<span class="c" style="--cl:{a};--cd:{b}">{t}</span>'
_n = [0]


def _find(bl, i):
    for k, b in enumerate(bl):
        if b.get('id') == i: return k
    raise KeyError(i)


def _pop(bl, i):
    return bl.pop(_find(bl, i))


def _put_before(bl, i, b):
    bl.insert(_find(bl, i), b)


def _idg(pre):
    def g():
        _n[0] += 1
        return f'{pre}{_n[0]}'
    return g


def _kt(i, kids):
    return {'id': i, 't': 'seq', 'keep': 1, 'kids': kids}


def apply(blocks, sid):
    if sid != 'k1':
        return blocks
    bl = list(blocks)

    # ---- page 1: the horizontal lizard stands beside the bullet and the formula about it
    k = _find(bl, 'k1-0009')
    kids = bl[k:k + 3]
    assert [x['id'] for x in kids] == ['k1-0009', 'k1-0010', 'k1-0011']
    bl[k:k + 3] = [{'id': 'k1-0009s', 't': 'seq', 'side': 0.5, 'kids': kids}]

    # ---- page 1: the vertical lizard stands beside the text that talks about it
    k = _find(bl, 'k1-0014')
    ids = ['k1-0014', 'k1-0015', 'k1-0016', 'k1-0017', 'k1-0018']
    kids = [bl[k + n] for n in range(len(ids))]
    assert [x['id'] for x in kids] == ids
    bl[k:k + len(ids)] = [{'id': 'k1-0014s', 't': 'seq', 'side': 1, 'kids': kids}]

    # ---- page 1: distance / displacement table: one more difference (the sign), the note stays right under the table
    t = bl[_find(bl, 'k1-0030')]
    def cell(i, txt):
        return {'kids': [{'id': i, 't': 'p', 'h': txt}]}
    ink = ('#0f243e', '#8bb3e5'); red = ('#c00000', '#ff7070')
    t['rows'].append([
        cell('k1-0030a', CL(*ink, 'لادان دەکرێت') + CL(*red, ' موجەب (پۆزەتیڤ) ') + CL(*ink, 'یان') + CL(*red, ' سالب (نێگەتیڤ) ') + CL(*ink, 'بێت')),
        cell('k1-0030b', CL(*ink, 'دووری هەمیشە') + CL(*red, ' موجەبە (پۆزەتیڤ) ')),
    ])
    t['sz'] = 11                                              # Word only: a little smaller so the table stays on page 1
    k = _find(bl, 'k1-0030')
    tb, note = bl[k], bl[k + 1]
    assert note['id'] == 'k1-0031'
    bl[k:k + 2] = [_kt('k1-0030k', [tb, note])]

    # ---- page 2 starts with the figures: two to a row (positive column / negative column); the sentence that announces them stands right before
    panel = bl[_find(bl, 'k1-0032')]
    sent = _pop(bl, 'k1-0033')
    new = figs11._anim(lambda: 'k1-0032', f11_k1x.f_k1_03_grid(), 900)
    new['fx'] = 0
    new['id'] = 'k1-0032'
    k = _find(bl, 'k1-0032')
    bl[k] = _kt('k1-0032k', [sent, new])

    # ---- the average velocity begins page 3: the definition is cut away from note 2 of the signs
    k = _find(bl, 'k1-0036')
    h = bl[k]['h']
    j = h.find('ناوەندە خێرایی')
    cut = h.rfind('<span', 0, j)
    a, b2 = h[:cut], h[cut:]
    bl[k]['h'] = a.rstrip()
    bl.insert(k + 1, {'id': 'k1-0036b', 't': 'p', 'h': b2, 'pb': 1})

    # ---- unit conversions: the label stands above the speed figure
    lab = _pop(bl, 'k1-0042')
    k = _find(bl, 'k1-0041')
    bl[k] = _kt('k1-0041k', [lab, bl[k]])

    # ---- question 6: the unknown of every part stands in its own answer box; the whole question stays on one page
    def centred(p):
        p = dict(p); p['a'] = 'c'; return p
    q, parts_ = bl[_find(bl, 'k1-0073')], bl[_find(bl, 'k1-0074')]
    s1, s2, p_b, s3, res = (bl[_find(bl, i)] for i in ('k1-0078', 'k1-0084', 'k1-0085', 'k1-0087', 'k1-0088'))
    unk_a = s1['kids'].pop()                                   # «ا- Δt_tot = ?»
    assert unk_a['id'] == 'k1-0079'
    s2['kids'].insert(0, unk_a)
    s3['kids'] = [centred(p_b)] + s3['kids'] + [centred(res)]
    k0 = _find(bl, 'k1-0073')
    for i in ('k1-0074', 'k1-0078', 'k1-0084', 'k1-0085', 'k1-0087', 'k1-0088'): _pop(bl, i)
    bl[k0] = _kt('k1-0073k', [q, parts_, s1, s2, s3])

    # ---- the two slope graphs stand in ONE row, below the text that explains them
    g1 = _pop(bl, 'k1-0089')
    k = _find(bl, 'k1-0095')
    g2 = bl[k]
    bl[k] = {'id': 'k1-0089g', 't': 'grp', 'kids': [g1, g2]}

    # ---- the two graphs of the runners (page 11): side by side; the average acceleration begins a new page
    k = _find(bl, 'k1-0143')
    ga = figs11._anim(lambda: 'k1-0143a', f11_k1x.f_k1_09_a(), 460)
    gb = figs11._anim(lambda: 'k1-0143b', f11_k1x.f_k1_09_b(), 460)
    ga['id'], gb['id'] = 'k1-0143a', 'k1-0143b'
    grp = {'id': 'k1-0143', 't': 'grp', 'kids': [ga, gb]}
    kq = _find(bl, 'k1-0142')
    assert kq == k - 1
    bl[kq:k + 1] = [_kt('k1-0142k', [bl[kq], grp])]                # the question text stays with its two graphs
    bl[_find(bl, 'k1-0148')]['pb'] = 1
    return bl

