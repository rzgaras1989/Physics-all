"""real motion for figures made from data (scene.js): applied to every scene block after the figures are built.
 - tail-to-head construction: when a vector starts where an earlier vector ends, it slides there from the start of that earlier vector (item option fr)
 - per-figure recipes (RECIPES): objects that fly in / move (a car, a plane, a ball, a block ...) with the key-frame motion of scene.js (mv.kf)"""
import math

def _arrows(sc):
    return [i for i in sc['items'] if i['k'] == 'ar' and i.get('st')]

def auto_vectors(sc):
    ar = _arrows(sc)
    for j in ar:
        best = None
        for i in ar:
            if i is j or i.get('st', 0) > j.get('st', 0): continue
            if math.hypot(j['x1'] - i['x2'], j['y1'] - i['y2']) < 5 and math.hypot(i['x2'] - i['x1'], i['y2'] - i['y1']) > 25:
                if best is None or i['st'] < best['st']: best = i
        if best is not None and 'fr' not in j:
            dx, dy = best['x1'] - j['x1'], best['y1'] - j['y1']
            if math.hypot(dx, dy) > 25: j['fr'] = [round(dx, 1), round(dy, 1)]

def glide(sc, idxs, fr, a=.05, b=.78, st=None):
    """the pieces of an object glide to their place over most of the step (they start displaced by fr)"""
    for i in idxs:
        it = sc['items'][i]
        it['fr'] = [fr[0], fr[1]]; it['a'] = a; it['b'] = b
        if st is not None: it['st'] = st

def enter_first(sc, idxs, fr):
    """a new first step: the object (item indexes) drives / walks in; everything that was revealed later moves one step on"""
    for it in sc['items']:
        if it.get('st'): it['st'] += 1
    glide(sc, idxs, fr, st=1)
    sc['n'] = sc.get('n', 0) + 1

def r_plane_truck(sc):            # k2-0138: a plane flies up along the slope while a truck drives along the ground
    glide(sc, [11, 12, 13, 14], [-190, 0], st=1)
    glide(sc, [4, 5, 6, 7, 8], [-282, 102])

def r_figure_in(sc):              # k2-0276 / 0277: the jumper / runner comes in from the left, then the velocity arrows grow
    enter_first(sc, range(1, 9), [-170, 0])

RECIPES = {'k2-0138': r_plane_truck, 'k2-0276': r_figure_in, 'k2-0277': r_figure_in}

def walk(blocks):
    for b in blocks:
        yield b
        for k in b.get('kids', []) or []:
            yield from walk([k])
        for row in b.get('rows', []) or []:
            for c in row:
                yield from walk(c.get('kids', []) or [])

def apply(blocks):
    n = 0
    for b in walk(blocks):
        if b.get('t') == 'anim' and b.get('sc'):
            sc = b['sc']
            if sc.get('_m'): continue
            auto_vectors(sc)
            fn = RECIPES.get(b['id'])
            if fn: fn(sc)
            sc['_m'] = 1; n += 1
    return blocks
