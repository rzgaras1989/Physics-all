"""grade-11 figures: build(name, idg, orig) -> list of blocks or None.  Sources: hand-made scene figures (f11_*.py) and traced cartoons (vt11)."""
import importlib
import vt11

TRACED = ('k1-10 k1-11 k1-12 k1-17 k2-61 k2-62 k3-36 k3-37 k3-39 k3-40 k3-41 k3-42 k3-29 k5-01 k5-08 k5-09 k5-10 k5-35').split()
_scenes = {}
for m in ('f11_k2', 'f11_k2b', 'f11_ck', 'f11_k7', 'f11_k4', 'f11_k1', 'f11_k3', 'f11_k5', 'f11_k6'):
    try:
        _scenes.update(importlib.import_module(m).FIGS)
    except ModuleNotFoundError:
        pass


def _anim(idg, sc, w):
    d = sc.to_dict() if hasattr(sc, 'to_dict') else sc
    b = {'id': idg(), 't': 'anim', 'k': 'scene', 'sc': d, 'w': w}
    if not d.get('n') and not d.get('per'): b['fx'] = 1          # nothing moves: no «touch to move» hint
    return b


CAPS = {}          # name -> (figure number, text)  : the caption that was part of the picture, typed as real text
CAPS['k2-15'] = ('6-2', 'دەتوانرێت ئەو فڕۆکەیەی کە بە خێرایی {300 \'m/s} بەرەو باکووری خۆرهەڵات بنوێنرێت، یان (أ) بە ئاڕاستەی تەوەرەی {y} کە خۆمان هەڵی دەبژێرین بە ئاڕاستەی باکووری خۆرهەڵات وەیان (ب) بە جووڵان بە گۆشەی {45°} لەگەڵ هەریەکە لە دوو تەوەرەی {x} و {y} کە ئاڕاستەکەیان لە خۆرئاواوە بەرەو خۆرهەڵات و لە باشوورەوە بەرەو باکوور یەکەلەدوایەکە.')
CAPS['k2-82'] = ('22-2', '(أ) بە گوێرەی چاودێرێکی ناو فڕۆکەکە بۆکەڵەکە وەك پەڵەیەکی سوور نوێنراوە و دەردەکەوێت شاقولیانە بکەوێتە خوارەوە. (ب) بە گوێرەی چاودێرێکی سەر زەوی بۆکەڵەکە لەسەر ڕێڕەوێکی شێوە بڕگەهاوتا دەجوڵێت.')

CAPS['k7-01'] = ('2-7', 'بارگە پۆزەتیڤەکە لە خاڵی {→A} بۆ خاڵی {→B} دەجووڵێت لەناو بوارە کارەبا ڕێکەکەدا، ئەویش دەبێتە هۆی گۆڕانی ماتەوزەکەی.')
CAPS['k7-02'] = ('4-7', 'ئەرکی کارەبایی لە خاڵی {A} دا بەندە لەسەر بارگەی دانراو لە خاڵی {B} و دووری {r} لە خاڵی {A} دا.')
CAPS['k7-20'] = ('6-7', 'نەگەیەنەر کاریگەری هەیە لەسەر کەمبوونەوەی تووندی بواری کارەبایی لە بارگەگرەکەدا.')


def _cap(idg, no, text):
    import m11
    return [{'id': idg(), 't': 'p', 'a': 'c', 'h': f'<b class="tnum">وێنەی <bdi dir="ltr">{no}</bdi></b>'},
            {'id': idg(), 't': 'p', 'a': 'j', 'h': m11.mk(text)}]


DROP = {'k6-44', 'k6-32', 'k6-33', 'k6-34'}        # pictures that are part of a redrawn figure (shown with another name) or small signs that were pasted over a wrong figure


def build(name, idg, orig):
    out = None
    if name in DROP:
        return []
    import tbl11
    if name in tbl11.TABLES:
        return tbl11.TABLES[name](idg)
    if name in _scenes:
        S = _scenes[name]()
        out = []
        for it in (S if isinstance(S, list) else [(S, None, None)]):       # a generator may return [(scene, figure no, caption text), ...]
            sc, no, tx = it if isinstance(it, tuple) else (it, None, None)
            out.append(_anim(idg, sc, getattr(sc, 'w', None) or min(max(orig.get('w') or 0, 460), 640)))
            if no:
                out += _cap(idg, no, tx) if tx else [{'id': idg(), 't': 'p', 'a': 'c', 'h': f'<b class="tnum">وێنەی <bdi dir="ltr">{no}</bdi></b>'}]
    elif name in TRACED:
        out = vt11.block(idg, name, orig)
    if out is not None and name in CAPS:
        out += _cap(idg, *CAPS[name])
    return out
