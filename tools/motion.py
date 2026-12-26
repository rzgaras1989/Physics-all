import json
import os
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

def shift(it, dx, dy):
    for kx, ky in (('x', 'y'), ('x1', 'y1'), ('x2', 'y2')):
        if kx in it: it[kx] = round(it[kx] + dx, 2)
        if ky in it: it[ky] = round(it[ky] + dy, 2)
    if it['k'] == 'pl':
        it['p'] = [round(v + (dx if i % 2 == 0 else dy), 2) for i, v in enumerate(it['p'])]

def r_throw_cliff(sc):            # k1-0398: the ball is thrown up from the cliff edge, slows down, turns, falls (a real-time path: 1 s of the book = one step)
    its = sc['items']
    for i in range(0, 41):
        shift(its[i], 200 if i >= 36 else 0, 62)            # the cliff goes down so the ball can fall past it; the thrower stands at the edge, his hand at the start of the path
    sc['H'] = sc['H'] + 62
    tr = its[41]
    tr['p'] = tr['p'][:2 * 71]                              # 0 .. 7 s, 10 points per second
    tr.update({'ti': 1, 'bl': 11, 'bc': '#ff7a1a', 'sp': 7, 'a': 0, 'b': 1, 'w': 3.4})
    for i in range(42, 63):
        its[i]['a'] = 0; its[i]['b'] = .22
    its.append(its.pop(41))                                 # the ball is drawn over the dots

def r_ruler_ball(sc):
    """k1-0032: on every ruler the red ball itself runs from x_i to x_f (the arrow stays), the pink bar grows behind it and two live numbers show
    the distance it has covered and its displacement; x_f and the equation appear when the ball arrives"""
    its = sc['items']; D = 2.8; ROW = 36
    pairs = {1: (10, 80), 2: (3, 12), 3: (-10, 6), 4: (80, 20), 5: (15, 0), 6: (-10, -20)}
    sc['D'] = D
    new_items = []
    for k in range(1, 7):
        off = (k - 1) * ROW
        grp = [i for i in its if i.get('st') == k]
        eq = [i for i in grp if i['k'] == 'tx' and i.get('f') == 'y' and len(i['p']) > 5][0]
        ey = eq['y']
        for it in grp: shift(it, 0, off)
        for it in grp:
            it['a'] = 0; it['b'] = .12                       # the panel is there at once, the ball has something to run on
            if it['k'] == 'ar': it['fr'] = [0, 0]            # the arrow does not move
            elif it['k'] == 'ln' and it.get('c') == '#f2a29b': it.update({'gr': 1, 'mw': [.14, .86]})
            elif it['k'] == 'ci' and it.get('f') == '#e0403a':
                it.update({'mw': [.14, .86]}); ar = [a for a in grp if a['k'] == 'ar'][0]
                it['fr'] = [round(ar['x1'] - ar['x2'], 1), 0]  # starts under the tail of the arrow
        # x_f: its tick and its label appear when the ball arrives
        for it in grp:
            if it['k'] == 'ln' and it.get('c') == 'ink' and it['x1'] == it['x2'] and it['y2'] - it['y1'] == 20:
                ar = [a for a in grp if a['k'] == 'ar'][0]
                if abs(it['x1'] - ar['x2']) < 1: it['a'], it['b'] = .8, .9
            if it['k'] == 'tx' and it.get('f') == 'y' and len(it['p']) == 1 and it['p'][0][1] == 'f': it['a'], it['b'] = .8, .9
        eq['y'] = round(ey + off + ROW, 1); eq['a'], eq['b'] = .9, 1
        v0, v1 = pairs[k]
        new_items.append({'k': 'rd', 'st': k, 'x': 300, 'dx': 165, 'y': round(ey + off + 2, 1), 'z': 24, 'v0': v0, 'v1': v1, 'mw': [.14, .86], 'a': 0, 'b': .12})
    its.extend(new_items)
    sc['H'] = sc['H'] + 6 * ROW
    for i in range(0, len(its[0]['p']), 2):                  # the blue background grows down with the figure
        if its[0]['p'][i + 1] > 1000: its[0]['p'][i + 1] = sc['H']

def r_none(sc): pass

RECIPES = {'k2-0138': r_plane_truck, 'k2-0276': r_figure_in, 'k2-0277': r_figure_in, 'k1-0398': r_throw_cliff, 'k1-0032': r_ruler_ball}

def walk(blocks):
    for b in blocks:
        yield b
        for k in b.get('kids', []) or []:
            yield from walk([k])
        for row in b.get('rows', []) or []:
            for c in row:
                yield from walk(c.get('kids', []) or [])

def _plen(p):
    return sum(math.hypot(p[i + 2] - p[i], p[i + 3] - p[i + 1]) for i in range(0, len(p) - 2, 2))

def chain_rays(sc):
    """a ray that starts where another ray of the same step ends (incident -> reflected -> its extension) must start only when the first one has arrived:
    the rays of a chain share the step, each taking a part of it in proportion to its length (the light moves at one speed)"""
    rays = [i for i in sc['items'] if i['k'] == 'ray' and i.get('st') and 'ch' not in i]
    pred = {}
    for b in rays:
        bx, by = b['p'][0], b['p'][1]
        best, bd = None, None
        for a in rays:
            if a is b or a['st'] != b['st'] or sc['items'].index(a) > sc['items'].index(b): continue     # the author lists a ray after the one it follows
            d = math.hypot(a['p'][-2] - bx, a['p'][-1] - by)
            if d >= 14 or _plen(a['p']) <= 20: continue
            ang = abs(math.atan2(a['p'][-1] - a['p'][-3], a['p'][-2] - a['p'][-4]) - math.atan2(b['p'][3] - by, b['p'][2] - bx)) % (2 * math.pi)
            key = (round(d / 3), min(ang, 2 * math.pi - ang))          # the nearest end; between equals, the one the ray goes on from in the same direction
            if best is None or key < bd: best, bd = a, key
        if best is not None:
            c = best
            while c is not None and c is not b: c = pred.get(id(c))
            if c is None: pred[id(b)] = best           # (never a ring: two rays that start where the other ends)
    if not pred: return
    L = {id(r): max(_plen(r['p']), 1.0) for r in rays}
    start, end = {}, {}
    def ends(r):
        k = id(r)
        if k in end: return end[k]
        a = pred.get(k)
        start[k] = ends(a) if a is not None else 0.0
        end[k] = start[k] + L[k]
        return end[k]
    seen = set()
    for r in rays:
        k = id(r); ends(r)
    for r in rays:                                      # the whole chain's length (longest line of descent) decides the speed
        k = id(r); root = r; tot = end[k]
        a = pred.get(k)
        while a is not None: root = a; a = pred.get(id(a))
        r['_root'] = id(root)
    tot_of = {}
    for r in rays:
        tot_of[r['_root']] = max(tot_of.get(r['_root'], 0), end[id(r)])
    A0, B1 = .02, .88
    for r in rays:
        k = id(r)
        if id(r) not in pred and not any(pred.get(id(x)) is r for x in rays):
            del r['_root']; continue                    # a ray on its own keeps its window
        T = tot_of[r['_root']]
        r['a'] = round(A0 + (B1 - A0) * start[k] / T, 4)
        r['b'] = round(A0 + (B1 - A0) * end[k] / T, 4)
        del r['_root']

def _turn(P):
    """the largest turn (degrees) between two neighbouring segments of a polyline"""
    n = len(P) // 2; m = 0
    for i in range(1, n - 1):
        a1 = math.atan2(P[i * 2 + 1] - P[i * 2 - 1], P[i * 2] - P[i * 2 - 2]); a2 = math.atan2(P[i * 2 + 3] - P[i * 2 + 1], P[i * 2 + 2] - P[i * 2])
        d = abs(a2 - a1) % (2 * math.pi); m = max(m, math.degrees(min(d, 2 * math.pi - d)))
    return m

def smooth_paths(sc):
    """a dashed path of a thrown body that was drawn with a few corner points becomes a smooth curve (Catmull-Rom through the same points)"""
    for it in sc['items']:
        if it['k'] != 'pl' or not it.get('st') or not it.get('d') or it.get('z') or it.get('f') or it.get('ti'): continue
        P = it['p']; n = len(P) // 2
        if not (4 <= n <= 24) or _turn(P) > 38: continue
        pts = [(P[i * 2], P[i * 2 + 1]) for i in range(n)]
        ext = [(2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1])] + pts + [(2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1])]
        out = []
        for i in range(1, len(ext) - 2):
            p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
            for k in range(10):
                t = k / 10; t2 = t * t; t3 = t2 * t
                out.append((round(.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3), 1),
                            round(.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3), 1)))
        out.append(pts[-1])
        it['p'] = [v for q in out for v in q]

def _is_curve(i):
    return i['k'] == 'pl' and i.get('st') and not i.get('z') and not i.get('f') and i.get('c') != 0 and i.get('dr') != 0 and _plen(i['p']) > 50

def graph_order(sc):
    """a graph is built like on the board: first the axes are drawn (the horizontal one, then the vertical one), then their numbers and names,
    then the dashed guide lines, and only then the pen draws the curve; each dot of the curve lights up when the pen passes it"""
    its = sc['items']
    if not any(_is_curve(i) for i in its): return
    zero = [i for i in its if not i.get('st')]
    def axes_of(group):
        return sorted([i for i in group if i['k'] == 'ar' and i.get('c') == 'ink' and math.hypot(i['x2'] - i['x1'], i['y2'] - i['y1']) >= 120], key=lambda a: -abs(a['x2'] - a['x1']))
    # (A) the axes stand there from the start: they get a step of their own in front of everything
    if zero and all(i['k'] in ('ar', 'ln', 'tx', 'dot') for i in zero) and axes_of(zero):
        ax = axes_of(zero)
        for i in its:
            if i.get('st'): i['st'] += 1
        sc['n'] = sc.get('n', 0) + 1
        for k, a in enumerate(ax[:2]):
            a['st'] = 1; a['a'] = 0 if k == 0 else .28; a['b'] = .42 if k == 0 else .66
        for i in zero:
            if not i.get('st'): i['st'] = 1; i['a'] = .62; i['b'] = .92         # the numbers, the ticks, the names
        sc['D'] = max(sc.get('D', 2.2), 2.4)
    changed = False
    for s in sorted({i['st'] for i in its if _is_curve(i)}):
        grp = [i for i in its if i.get('st') == s]
        cur = [i for i in grp if _is_curve(i)]
        if len(cur) > 2 or not all(i['k'] in ('ar', 'ln', 'tx', 'dot', 'pl') for i in grp): continue
        ax = axes_of(grp)
        guides = [i for i in grp if i['k'] == 'ln' and i.get('d')]
        t0 = 0.0
        if ax:                                                                   # (B) the axes are drawn in this step, in front of the curve
            for k, a in enumerate(ax[:2]):
                a['a'] = .02 + .1 * k; a['b'] = .2 + .1 * k
            for i in grp:
                if i['k'] == 'pl' and i.get('f') and not _is_curve(i): i['a'] = 0; i['b'] = .06
                elif i['k'] == 'tx' or (i['k'] == 'ln' and not i.get('d') and _plen([i['x1'], i['y1'], i['x2'], i['y2']]) <= 14): i['a'] = .22; i['b'] = .38
            t0 = .4; changed = True
        for g in guides: g['a'] = t0; g['b'] = t0 + .1
        c0 = t0 + (.14 if guides else 0.0) + (.06 if not ax else 0)
        for c in cur: c['a'] = round(c0, 3); c['b'] = .92
        # the dots light up one after the other as the pen reaches them
        P = [(c, c['p']) for c in cur]; tot = sum(_plen(p) for _, p in P)
        for d in [i for i in grp if i['k'] == 'dot']:
            best = None
            for c, p in P:
                acc = 0.0
                for q in range(0, len(p) - 2, 2):
                    dd = math.hypot(p[q] - d['x'], p[q + 1] - d['y'])
                    if best is None or dd < best[0]: best = (dd, acc / max(_plen(p), 1))
                    acc += math.hypot(p[q + 2] - p[q], p[q + 3] - p[q + 1])
            if best and best[0] < 12:
                a0 = c0 + (.92 - c0) * best[1] - .02
                d['a'] = round(max(0, min(.9, a0)), 3); d['b'] = round(min(1, a0 + .08), 3)
    if changed: sc['D'] = max(sc.get('D', 2.2), 3.6)

NUDGE = None
def nudge(sc, bid):
    """labels that sat on a line (found by test/nudge.html: the glyph pixels of a label against the stroke pixels of the figure, final state)
    are moved to the nearest free spot; tools/nudge.json = {scene id: [[item index, dx, dy, first letters of the label]]}"""
    global NUDGE
    if NUDGE is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nudge.json')
        NUDGE = json.load(open(p)) if os.path.exists(p) else {}
    for i, dx, dy, hint in NUDGE.get(bid, []):
        it = sc['items'][i] if i < len(sc['items']) else None
        if not it or it.get('k') not in ('tx', 'cap'): continue
        s = it.get('s') or ''.join((str(q[0]) + (str(q[1]) if len(q) > 1 and q[1] else '')) for q in it.get('p', []) if q)
        if not str(s).startswith(hint[:6]): continue
        it['x'] = round(it['x'] + dx, 1); it['y'] = round(it['y'] + dy, 1)

FIXES = None
def figfix(sc, bid):
    """hand-made corrections that the automatic nudge cannot find (tools/figfix.json):
    {scene id: {"shift": [dx, dy, [item indexes that stay]], "set": [[item index, {field: value}]]}}"""
    global FIXES
    if FIXES is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figfix.json')
        FIXES = json.load(open(p)) if os.path.exists(p) else {}
    fx = FIXES.get(bid)
    if not fx: return
    if fx.get('shift'):
        dx, dy, keep = fx['shift']
        for i, it in enumerate(sc['items']):
            if i in keep: continue
            for k in ('x', 'x1', 'x2'):
                if k in it and isinstance(it[k], (int, float)): it[k] = round(it[k] + dx, 1)
            for k in ('y', 'y1', 'y2'):
                if k in it and isinstance(it[k], (int, float)): it[k] = round(it[k] + dy, 1)
            if isinstance(it.get('p'), list) and it['k'] == 'pl' or it['k'] in ('ls', 'sl', 'mr', 'pm'):
                pp = it.get('p')
                if isinstance(pp, list) and pp and isinstance(pp[0], (int, float)):
                    it['p'] = [round(v + (dx if j % 2 == 0 else dy), 1) for j, v in enumerate(pp)]
    for i, d in fx.get('set', []):
        sc['items'][i].update(d)
    if fx.get('W'): sc['W'] = fx['W']
    if fx.get('H'): sc['H'] = fx['H']

def apply(blocks):
    n = 0
    for b in walk(blocks):
        if b.get('t') == 'anim' and b.get('sc'):
            sc = b['sc']
            if sc.get('_m'): continue
            auto_vectors(sc)
            chain_rays(sc)
            smooth_paths(sc)
            graph_order(sc)
            fn = RECIPES.get(b['id'])
            if fn: fn(sc)
            nudge(sc, b['id'])
            figfix(sc, b['id'])
            sc['_m'] = 1; n += 1
    return blocks
