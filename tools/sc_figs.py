"""ray-diagram figures of sections 5 and 6 drawn as data (see scene_lib / sc_optics / assets/js/scene.js).
build(name, idg, orig) returns the list of blocks that replace the picture `name` or None."""
from sc_optics import *
import sc_more as M
import sc_more2 as M2
import sc_more3 as M3
import sc_more4 as M4
import sc_more5 as M5
import sc_more6 as M6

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


def _p(idg, h):
    return {'id': idg(), 't': 'p', 'h': h}


def figcap(idg, no, text):
    return {'id': idg(), 't': 'p', 'h': f'<b class="tnum">وێنەی <bdi dir="ltr">{no}</bdi></b>' + (f'<br>{text}' if text else ''), 'a': 'c'}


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
    TXT = {
        's6-21': lambda: [figcap(idg, '10-6', '(أ) ئەم وێنەیە ڕێڕەوی جیاوازی ڕووناکی دەرچوو لە خوارەوەی حەوزی ئاو ڕوون دەکاتەوە. (ب) لە گۆشەی مۆڵەقە <i>θ</i><sub>c</sub> تیشکەکە دەشکێتەوە بە تەریبی بۆ ڕووی ئاوەکە. هەر تیشکێك کە گۆشەی لێدانی زیاتر بێت لە <i>θ</i><sub>c</sub> بە تەواوەتی بۆ ناو ئاوەکە دەدرێتەوە.')],
        's6-26': lambda: [_p(idg, 'پەلکە زێڕینە لە وێنەی (أ) دا لە ئەنجامی پەڕەوازەبوونی ڕووناکی سپی یە لە ناو دڵۆپەکانی باراندا، ڕووناکی خۆر شیتەڵ دەبێت وەشەبەنگ دروست دەبێت کاتی چوونە ناو دڵۆپە گۆییەکانەوە و تیشکدانەوەی تەواوەتی و ناوخۆی لە سەر ڕووی ناوەوەی دڵۆپەکە. وەك لە وێنەی (ب) دایە ڕەنگی بینراوی هەر دڵۆپێك بەندە لەسەر ئەو گۆشەیەی کە دڵۆپەکەی لێوە دەبینرێت.')],
        's6-19': lambda: [_p(idg, 'لە مایکرۆسکۆپی ئاڵۆز، وێنەی ڕاستەقینەی هەڵگەڕاوەی پەیدابوو لە هاوێنتەن دەبێتە تەنێك بۆ هاوێنچاوەکە.')],
        's6-04': lambda: [_p(idg, 'شەپۆڵێکی تەخت بە هەوادا تێپەڕ دەبێت (أ) و درێژی شەپۆلەکەی <i>λ</i><sub>هەوا</sub> ، وە خێرایی تێپەڕبوونی <i>v</i><sub>هەوا</sub> هەموو بەرە شەپۆلە گەیشتووەکان بە ڕووی شووشەکە لادەدەن وە خێرایی بەرە شەپۆلەکان لە شووشەدا <i>v</i><sub>شووشە</sub> (ب) کەمترە بۆیە درێژی شەپۆل لە شووشەدا کورترە لەبەر ئەوە ئاڕاستەی بەرە شەپۆلەکان دەگۆڕێن.')],
        's7-07': lambda: [_p(idg, '(أ) تێپەڕبوونی ڕووناکی بەدوو لەوحدا کە ئاستی جەمسەرگریان تەریب بێت (ب) دوو لەوحی جەمسەرگری کە ئاستەکانیان ئەستوونن لەسەر یەکتری ڕووناکی تێپەڕنابێت.')],
    }
    if name in TXT: return TXT[name]()
    if name in ('s6-16', 's6-17'):
        k = 'hyper' if name == 's6-16' else 'myo'
        return [_grp(idg, [_a(idg, M3.eye_fig(k, True), 440), _a(idg, M3.eye_fig(k, False), 440)])]
    if name == 's6-25':
        pa = {'id': idg(), 't': 'p', 'h': '<b>(أ)</b>', 'a': 'c'}
        pb = {'id': idg(), 't': 'p', 'h': '<b>(ب)</b>', 'a': 'c'}
        return [_grp(idg, [{'id': idg(), 't': 'seq', 'kids': [_a(idg, M3.drop_fig(), 360), pb]}, {'id': idg(), 't': 'seq', 'kids': [_a(idg, M3.rainbow_fig(), 520), pa]}])]
    if name == 's4-19':
        import patches as PT
        mm = lambda x: f'<math>{x}</math>'
        fr = '<mfrac><mn>1</mn><mn>2</mn></mfrac>'
        opts = {'أ': PT.M('m g'), 'ب': mm(fr + '<mi>m</mi><msup><mi>v</mi><mn>2</mn></msup>'), 'ج': PT.M('m g h'),
                'د': PT.M('F d'), 'هـ': PT.M('P Δ V'), 'و': PT.M('V Δ T')}
        cell = lambda k: f'<b>{k}.</b>&nbsp;&nbsp;{opts[k]}'
        return [PT.table(idg, [[cell('أ'), cell('د')], [cell('ب'), cell('هـ')], [cell('ج'), cell('و')]], head_rows=0)]
    if name == 's4-01':
        return [_grp(idg, [_a(idg, M5.particles_fig(True), 440), _a(idg, M5.particles_fig(False), 440)]),
                figcap(idg, '2-4', 'وزە بە شێوەی گەرمی لە گەردەوزە بەرزەکانەوە بۆ گەردەوزە نزمەکان دەگوێزرێتەوە.')]
    if name == 's4-02':
        return [_a(idg, M5.can_water_fig(), 440),
                figcap(idg, '3-4', 'لە باری هاوسەنگی گەرمی دا بەرئەنجامی ئالۆگۆڕی وزە لە نێوان دوو تەندا یەکسانە بە سفر.')]
    if name == 's4-04': return [_a(idg, M5.joule_fig(), 340)]
    if name == 's4-06':
        return [_a(idg, M5.calorimeter_fig(), 440),
                figcap(idg, '6-4', 'کالۆری میتەر گەرموکە پێوێکی سادەیە بۆ پێوانی فراوانی گەرمی تایبەتی ماددەیەک.')]
    if name == 's4-07':
        return [_p(idg, 'ئەگەر پارچەیەکی بچووک لە سەهۆڵ کە لە پلەی گەرمی <bdi dir="ltr">−25 °C</bdi> دابێت بخرێتە ناو تاوەیەکەوە و لەسەر ئاگر دابنرێت، ئەوا پلەی گەرمی سەهۆڵەکە بەرز دەبێتەوە، لە <bdi dir="ltr">0 °C</bdi> دا دەست دەکات بە شل بوونەوە. بە زانینی بارستایی سەهۆڵەکە و فراوانی گەرمی تایبەتییەکەی دەتوانین بڕی ئەو وزەیە بپێوین کە سەهۆڵەکە لە ئاگرەکەی وەرگرتووە،')]
    if name == 's4-08': return [_a(idg, M5.heat_fig('water'), 620)]
    if name == 's4-09':
        return [_a(idg, M5.levels_fig('melt'), 680),
                figcap(idg, '9-4', 'ماتە گەرمی شلبوونەوە دەکاتە جیاوازی نێوان وزەی پێویست بۆ شکاندنی بەندەکانی دۆخی ڕەقی و وزەی بەرهەمهاتوو لە کاتی بەستنەوەی بەندەکانی شلەکەدا.')]
    if name == 's4-10':
        return [_a(idg, M5.levels_fig('vap'), 680),
                figcap(idg, '10-4', 'ماتە گەرمی بە هەڵمبوون بەشی زۆری ئەو وزە پێویستەیە بۆ جیاکردنەوەی گەردەکان لە دۆخی شلیدا.')]
    if name == 's4-11': return [_a(idg, M5.stairs_fig(), 640)]
    if name == 's4-12': return [_a(idg, M5.heat_fig('g12'), 600), figcap(idg, '11-4', '')]
    if name == 's4-15':
        return [_a(idg, M5.balloon_iso_fig(), 400),
                figcap(idg, '16-4', 'دەتوانین بەنزیکەیی کرداری ئایزۆثیرمی جێبەجێ بکەین (لە پلەیەکی گەرمی نەگۆڕدا) ئەگەر وزە لە سیستمێك وەربگرێت بە شێوەی ئیش و جێگەکەشی بەهەمان بڕ لە گەرمی پڕ بکرێتەوە.')]
    if name == 's4-16':
        return [_a(idg, M5.bottle_balloon_fig(), 330),
                figcap(idg, '18-4', 'لەگەڵ کشانی خێرایی گازی ناو بوتڵەکەدا وزەی ناوەکی نزمدەبێتەوە ئەم وزەیەش بە شێوەی ئیشی بەڕێکراو دەچێت بۆ هەوای دەرەوەی بوتڵەکە.')]
    if name == 's4-17': return [_a(idg, M5.block_wall_fig(), 600), figcap(idg, '24-4', '')]
    if name == 's4-18': return [_a(idg, M5.heat_fig('g18'), 600), figcap(idg, '25-4', '')]
    if name == 's5-27': return [_a(idg, M6.huygens_circ_fig(), 440)]
    if name == 's5-28': return [_a(idg, M6.two_mirror_angle_fig(), 440)]
    if name == 's6-09': return [_a(idg, M6.lens_pair_fig(), 700)]
    if name == 's5-06':
        return [{'id': idg(), 't': 'img', 'm': 's5-06cu', 'w': orig.get('w') or 191, 'hh': int((orig.get('w') or 191) * 560 / 379), 'f': 1},
                figcap(idg, '5-5', 'ئاوێنە بەنزیکی هەموو ئەو تیشکانە دەداتەوە کە دەکەونە سەری بۆیە کرداری دروست بوونی چەند وێنەیەک بۆ یەک تەن لە نێوان دوو ئاوێنەدا ئاسان دەکات.')]
    if name == 's7-01': return [_a(idg, M6.leaf_fig(), 560)]
    if name == 's7-04': return [_a(idg, M6.tube_fig(), 640)]
    if name == 's7-02': return [_a(idg, M4.rgb_fig(), 400)]
    if name == 's7-03': return [_a(idg, M4.cmy_fig(), 400)]
    if name == 's7-05': return [_a(idg, M4.two_polaroids_fig(), 620)]
    if name == 's7-08': return [_a(idg, M4.reflect_pol_fig(), 560)]
    if name in ('s7-09', 's7-11'): return [_a(idg, M4.calcite_fig(), 620)]
    if name == 's7-10': return [_a(idg, M4.scatter_fig(), 440)]
    if name == 's5-13':
        return [_a(idg, M2.two_mirrors_fig(cap=('10-5', ['سێ وێنە بۆ ئەو تەنە دروست دەبێت کە لە پێش دوو ئاوێنە ستوون لەسەر یەکەکەوە دانراوە.'])), 560)]
    if name == 's5-14': return [_a(idg, M2.parallel_mirrors_fig(), 760)]
    if name == 's5-15': return [_a(idg, M2.concave_geom_fig(), 520)]
    if name == 's6-03': return [_a(idg, M2.wave_refraction_fig(), 700)]
    if name == 's6-18': return [_a(idg, M2.microscope_fig(), 820)]
    if name == 's6-20':
        return [_a(idg, M2.telescope_fig(cap=('9-6', ['ئەو وێنەیەی هاوێنتەنی تەلسکۆپی هاوێنتەندار دروستی دەکات ڕاستەقینە و هەڵگەڕاوەیە و دەکەوێتە تیشکۆوە. ئەو وێنەیە دەبێتە تەن بۆ هاوێنچاو، کە وێنەیەکی خەیاڵی گەورەکراوی بۆ دروست دەکات.'])), 680)]
    if name == 's5-01': return [_a(idg, M.em_fig(), 700)]
    if name == 's5-02':
        return [_a(idg, M.wave_fig(cap=('1-5', ['ئەو دووریەیە کە شەپۆلێك لە یەك کاتە لەرەدا دەیبڕێت پێی دەگوترێت درێژی شەپۆل λ ، وە بە مەتر m دەپێورێت.'])), 520)]
    if name == 's5-04':
        return [_a(idg, M.huygens_fig(cap=('3-5', ['بە پێی دەستووری هایگنز دەتوانرێ بەرەی شەپۆل دابەش بکرێ بەچەند سەرچاوەیەکی شێوە خاڵەوە. لێکەوتی شەپۆلە دەرچووەکان لەو سەرچاوانەوە شوێنی تازەی بەرەی شەپۆلی نوێ دەنوێنێت.'])), 520)]
    if name == 's5-05': return [_a(idg, M.invsq_fig(), 700)]
    if name == 's5-09':
        ph = {'id': idg(), 't': 'img', 'm': 's5-09pu', 'w': 340}
        pa = {'id': idg(), 't': 'p', 'h': '<b>(أ)</b>', 'a': 'c'}
        return [_grp(idg, [{'id': idg(), 't': 'seq', 'kids': [ph, pa]}, _a(idg, M.reflect_law_fig(), 480)]),
                figcap(idg, '7-5', '(أ) چۆنیەتی ڕووناکی دراوە دەردەخات لە میانەی یاسای دانەوەوە کە دەقەکەی دەڵێت هەردوو گۆشەی لێدان و دانەوە یەکسانن (ب)')]
    if name == 's6-22':
        ph = {'id': idg(), 't': 'img', 'm': 's6-22pu', 'w': 380}
        pa = {'id': idg(), 't': 'p', 'h': '<b>(أ)</b>', 'a': 'c'}
        pb = {'id': idg(), 't': 'p', 'h': '<b>(ب)</b>', 'a': 'c'}
        return [_grp(idg, [{'id': idg(), 't': 'seq', 'kids': [ph, pa]}, {'id': idg(), 't': 'seq', 'kids': [_a(idg, M.tir_water_fig(), 400), pb]}])]
    if name == 's6-23': return [_a(idg, M.mirage_fig(), 640)]
    if name == 's6-24':
        return [_a(idg, M.prism_fig(cap=('12-6', ['کاتێك ڕووناکی سپی دەچێتە ناو ئاوێزەیەکەوە، ئەوا لادانی ڕووناکی شین زیاترە لە لادانی ڕووناکی سور وە ئاوێزە ڕەنگی سپی پەڕەوازە دەکات بۆ پێکهێنەرە جیاوازەکانی.'])), 560)]
    if name == 's6-27':
        return [_a(idg, M.lens_disp_fig(cap=('14-6', ['بە هۆی پەڕەوازەبوونەوە ، ڕووناکی سپی کەوتوو لەسەر هاوێنە، لە تیشکی جیاجیادا کۆ دەبنەوە کە هەریەکەیان تایبەتە بە درێژیە شەپۆلێکی دیاریکراو. (گۆشەکانی وێنەکە تەنها بۆ ڕوونکردنەوەن چونکە ڕاستەقینە نین).'])), 560)]
    if name == 's6-29': return [_a(idg, M.prism_problem_fig(), 420)]
    if name == 's6-30': return [_a(idg, M.slab_fig(), 660)]
    return None
