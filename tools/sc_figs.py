"""ray-diagram figures of sections 5 and 6 drawn as data (see scene_lib / sc_optics / assets/js/scene.js).
build(name, idg, orig) returns the list of blocks that replace the picture `name` or None."""
from sc_optics import *

LAB = 'دۆخی'
CASES = [
    (None, 'تەن لە دووری بێ کۆتادایە.', 'وێنە: ڕاستەقینەیە لە F دایە.'),
    (2.7, 'تەنەکە لە C دوورترە.', 'وێنە: ڕاستەقینەیە و لە نێوان C و F یە و هەڵگەڕاوەیە، گەورەکردنەکەی لەیەك بچووکترە.'),
    (2.0, 'تەن لە C دایە.', 'وێنە: ڕاستەقینەیە لە C دا و هەڵگەڕاوەیە و گەورەکردنەکەی یەکسانە بە یەك.'),
    (1.5, 'تەن لە نێوان C و F دایە.', 'وێنە: ڕاستەقینەیە و دوورترە لە C وە هەڵگەڕاوەیە و گەورەکردنی لەیەك زیاترە.'),
    (1.0, 'تەن لە F دایە.', 'وێنە: لە بێ کۆتایە (وێنە دروست نابێت)'),
    (.55, 'تەنەکە لە نێوان F و ئاوێنە دایە.', 'وێنە: خەیاڵییە، هەڵنەگەڕاوەیە لە پشت ئاوێنەکەوە. گەورەکردنەکەی لەیەك زیاترە.'),
]


def _a(idg, sc, w):
    return {'id': idg(), 't': 'anim', 'k': 'scene', 'sc': sc, 'w': w}


def _grp(idg, kids):
    return {'id': idg(), 't': 'grp', 'kids': kids, 'cls': 'cases'}


def mirror_case(no):
    p, l1, l2 = CASES[no - 1]
    return mirror_fig('conc', p, 1, cap=(str(no), [l1, l2], LAB), H=420)


def _two(idg, i, j):
    return [_grp(idg, [_a(idg, mirror_case(i), 560), _a(idg, mirror_case(j), 560)])]


def lens_case_scene(no):
    pf = [None, 2.6, 2.0, 1.6, 1.0, .55][no - 1]
    if pf is None:
        return lens_beams_fig('v', labels=True)
    return lens_fig('v', pf, 1, H=360)


def build(name, idg, orig):
    w0 = orig.get('w') or 520
    if name == 's5-07': return [_a(idg, surface_fig(False), 520)]
    if name == 's5-08': return [_a(idg, surface_fig(True), 520)]
    if name == 's5-10': return [_a(idg, plane_fig(), 640)]
    if name == 's5-17': return [_a(idg, mirror_fig('conc', 2.6, 1), 640)]
    if name == 's5-19': return _two(idg, 1, 2)
    if name == 's5-20': return _two(idg, 3, 4)
    if name == 's5-21': return _two(idg, 5, 6)
    if name == 's5-22': return [_a(idg, mirror_fig('conc', 3, 1, dims={'p': '30.0 cm', 'q': '?', 'f': '10.0 cm'}), 640)]
    if name == 's5-23': return [_a(idg, mirror_fig('conv', 1.8, 1, hpx=100), 640)]
    if name == 's5-25': return [_a(idg, aberration_fig(False), 560)]
    if name == 's5-26': return [_a(idg, aberration_fig(True), 560)]
    if name == 's6-02':
        return [_grp(idg, [_a(idg, interface_fig(1.0, 1.5, 40, tag='(أ)'), 400),
                           _a(idg, interface_fig(1.5, 1.0, 25, upper='شووشە', lower='هەوا', fill='glass', top_fill=True, tag='(ب)'), 400)])]
    if name == 's6-05':
        return [_a(idg, interface_fig(1.33, 1.0, 28, upper='هەوا', lower='ئاو', fill='water', from_below=True, reflect=False, tag='(أ)',
                                      tag2=[('n', 'i'), (' > ',), ('n', 'r')]), 420)]
    if name == 's6-06':
        return [_a(idg, interface_fig(1.0, 1.33, 45, upper='هەوا', lower='ئاو', fill='water', reflect=False, tag='(ب)',
                                      tag2=[('n', 'i'), (' < ',), ('n', 'r')]), 420)]
    if name == 's6-07': return [_a(idg, interface_fig(1.0, 1.5, 40, tag='(أ)'), 440)]
    if name == 's6-08': return [_a(idg, interface_fig(1.5, 1.0, 25, upper='شووشە', lower='هەوا', fill='glass', top_fill=True, tag='(ب)'), 440)]
    if name == 's6-10':
        return [_a(idg, lens_fig('c', 2.4, 1, cap=('7-6', ['وێنەی پەیدا بوو لە هاوێنەکەدا هەمیشە خەیاڵی و بچووکتر لە تەنەکە دەبێت.'])), 700)]
    if name == 's6-11':
        return [_grp(idg, [_a(idg, lens_beams_fig('v', title='(أ)'), 440), _a(idg, lens_beams_fig('c', title='(ب)'), 440)])]
    if name == 's6-14': return [_a(idg, lens_fig('v', 3, 1, dims={'p': '30.0 cm', 'q': '?', 'f': '10.0 cm'}), 640)]
    if name == 's6-15': return [_a(idg, lens_fig('c', 1.25, 1, dims={'p': '12.5 cm', 'f': '−10.0 cm'}), 640)]
    if name == 's6-28': return [_a(idg, layers_fig(), 400)]
    return None
