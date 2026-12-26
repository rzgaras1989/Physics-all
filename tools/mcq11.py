"""Grade-11 section 4 (sound) is a raw multiple-choice bank typed in the OLD Arabic orthography of Kurdish (ة ي ى ك ث ط ... + fatha/kasra)
with the four options (a-/b-/c-/d-, A) / (A ...) glued behind each other and the next question glued to the last option.
mcq11.apply(blocks) converts the spelling to modern Sorani and rebuilds every question as
    <question number> question text  [year badge]
    A / B / C / D options (one line when they are short, otherwise one paragraph each)
Figures (img) stay next to the question that mentions them; the answer-key tables are kept."""
import re

DIG_A = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'wbr'}

# ------------------------------------------------------------------ spelling
_MAP = {'ة': 'ە', 'ي': 'ی', 'ى': 'ی', 'ك': 'ک', 'ؤ': 'ۆ', 'ط': 'گ', 'ض': 'چ', 'ث': 'پ', 'ذ': 'ژ', 'ظ': 'ڤ'}

def norm(s):
    s = s.replace('\u0640', '')
    s = s.replace('رِ', 'ڕ')
    s = re.sub('ي\u064e+', 'ێ', s)
    s = re.sub('ى\u064e+', 'ێ', s)
    s = re.sub('لا\u064e', 'ڵا', s)
    s = re.sub('ل\u064e+', 'ڵ', s)
    s = s.replace('\u064e', '').replace('\u0650', '')
    return ''.join(_MAP.get(c, c) for c in s)

def norm_html(h):
    return ''.join(p if p.startswith('<') else norm(p) for p in re.split(r'(<[^>]*>)', h))

FIX = [(re.compile(r'\(<span class="lt">s</span>\s*/\s*<span class="lt">m</span>\s*<span class="lt">35</span>\s*\('), '(<span class="lt">35 m/s</span>)')]   # a unit typed in the wrong direction

def fix_html(h):
    for pat, rep in FIX: h = pat.sub(rep, h)
    h = LABEL_MATH.sub(r'<span class="lt">\1</span>', h)
    return LABEL_MATH2.sub(r'<span class="lt">\1</span>', h)

LABEL_MATH2 = re.compile(r'<math>\s*<mi mathvariant="normal"[^>]*>([A-Da-d])</mi>\s*</math>')
LABEL_MATH = re.compile(r'<math>\s*<mi[^>]*>([A-Da-d])</mi>\s*</math>(?=(?:<[^>]+>)*\s*[-–)])')

def norm_obj(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'h' and isinstance(v, str): o[k] = fix_html(norm_html(v))
            else: norm_obj(v)
    elif isinstance(o, list):
        for v in o: norm_obj(v)

# ------------------------------------------------------------------ html helpers
TOK = re.compile(r'<(/?)([A-Za-z][A-Za-z0-9]*)([^>]*?)(/?)>|&[a-zA-Z#0-9]+;|[^<&]|&')

def plain_map(h):
    """plain text of an html string, html index of every plain char, whether the char sits inside <math>, and
    whether it is a one-letter label <span class="lt">x</span>"""
    txt, idx, inm, lt = [], [], [], []
    depth = 0
    for m in TOK.finditer(h):
        g = m.group(0)
        if g.startswith('<'):
            if m.group(2) == 'math': depth += -1 if m.group(1) else 1
            continue
        ch = {'&lt;': '<', '&gt;': '>', '&amp;': '&', '&nbsp;': '\u00a0'}.get(g, g if len(g) == 1 else '?')
        txt.append(ch); idx.append(m.start()); inm.append(depth > 0); lt.append(False)
    for m in re.finditer(r'<span class="lt">([A-Za-z])</span>', h):
        for k, i in enumerate(idx):
            if i == m.start(1): lt[k] = True; break
    return ''.join(txt), idx, inm, lt

def stack_at(h, pos):
    st = []
    for m in TOK.finditer(h):
        if m.start() >= pos: break
        g = m.group(0)
        if not g.startswith('<'): continue
        name = m.group(2)
        if m.group(4) or name in VOID: continue
        if m.group(1):
            for k in range(len(st) - 1, -1, -1):
                if st[k][0] == name: del st[k:]; break
        else: st.append((name, g))
    return st

def cut(h, a, b):
    """balanced html of h[a:b]"""
    s0 = stack_at(h, a); s1 = stack_at(h, b)
    return ''.join(g for _, g in s0) + h[a:b] + ''.join(f'</{n}>' for n, _ in reversed(s1))

def clean(h):
    """drop empty wrappers and white space at the edges"""
    prev = None
    while prev != h:
        prev = h
        h = re.sub(r'<(span|b|i|u)(?: [^>]*)?>\s*</\1>', '', h)
        h = re.sub(r'^(?:\s|&nbsp;|\u00a0|\u200c|\u200f|\u200e)+', '', h)
        h = re.sub(r'(?:\s|&nbsp;|\u00a0|\u200c|\u200f|\u200e)+$', '', h)
        h = re.sub(r'^((?:<[^/][^>]*>)+)(?:\s|&nbsp;|\u00a0)+', r'\1', h)
        h = re.sub(r'(?:\s|&nbsp;|\u00a0)+((?:</[^>]+>)+)$', r'\1', h)
    return h

def ptxt(h):
    return plain_map(h)[0]

# ------------------------------------------------------------------ markers
def qpat(n):
    a = str(n); b = a.translate(DIG_A)
    return re.compile(r'(?<![0-9٠-٩.,/])(?:%s|%s)\s*(?:[-–]|\.(?!\s*[0-9٠-٩]))' % (a, b))

def opat(letter, kind):
    L = '[%s%s]' % (letter, letter.upper())
    if kind == 'dash': return re.compile(r'(?<![0-9])%s\s*[-–]' % L)
    if kind == 'paren': return re.compile(r'(?<![0-9])%s\s*\)' % L)
    return re.compile(r'\(\s*%s(?![A-Za-z])' % L)

KINDS = ('dash', 'paren', 'open')

def find_free(pat, S, inm, start, end):
    """first match of pat in S[start:end] that is not inside <math>"""
    pos = start
    while pos < end:
        m = pat.search(S, pos, end)
        if not m: return None
        if not any(inm[m.start():m.end()]):
            prev = S[m.start() - 1] if m.start() else ' '
            if not (prev in 'dmkμ' and m.group().strip()[-1:] == ')' and m.group().strip()[:1] in 'AaBb'):   # dB) mA)
                return m
        pos = m.start() + 1
    return None

def find_lt(letter, S, inm, LT, start, end):
    """a label letter that sits alone in <span class="lt">: (start, end) with the '(' in front and the '-' / ')' behind it included"""
    for p in range(start, end):
        if LT[p] and S[p].lower() == letter and not inm[p]:
            a = p
            j = p - 1
            while j >= start and S[j] in ' \u00a0': j -= 1
            if j >= start and S[j] == '(': a = j
            b = p + 1
            k = b
            while k < end and S[k] in ' \u00a0': k += 1
            if k < end and S[k] in '-–)': b = k + 1
            return (a, b)
    return None

def find_options(S, inm, LT, start, end):
    """(kind, [(s,e) of a,b,c,d]) for the options between start and end, or None"""
    for kind in ('lt',) + KINDS:
        pos = start
        while True:
            if kind == 'lt':
                ma = find_lt('a', S, inm, LT, pos, end)
                if not ma: break
                a0, a1 = ma
            else:
                m = find_free(opat('a', kind), S, inm, pos, end)
                if not m: break
                a0, a1 = m.start(), m.end()
            marks = [(a0, a1)]; cur = a1
            for L in 'bcd':
                if kind == 'lt': m2 = find_lt(L, S, inm, LT, cur, end)
                else:
                    m = find_free(opat(L, kind), S, inm, cur, end)
                    m2 = (m.start(), m.end()) if m else None
                if not m2: marks = None; break
                marks.append(m2); cur = m2[1]
            if marks: return kind, marks
            pos = a0 + 1
    # the last label may have lost its dash:  a-300Hzb-600Hzc-900Hzd1200Hz
    for kind in ('dash',):
        pos = start
        while True:
            m = find_free(opat('a', kind), S, inm, pos, end)
            if not m: break
            marks = [(m.start(), m.end())]; cur = m.end()
            for L in 'bc':
                m2 = find_free(opat(L, kind), S, inm, cur, end)
                if not m2: marks = None; break
                marks.append((m2.start(), m2.end())); cur = m2.end()
            if marks:
                m3 = find_free(re.compile(r'[dD](?:(?=[0-9٠-٩])|\s+(?=\S))'), S, inm, cur, end)
                if m3: marks.append((m3.start(), m3.end())); return kind, marks
            pos = m.start() + 1
    return None

# ------------------------------------------------------------------ build
TAG_STYLE = '--bl:#e1ecfa;--bd:#2c4a73;--tl:#1f497d;--td:#d6e6ff'
NUM_STYLE = '--cl:#c00000;--cd:#ff8a8a'
OPT_STYLE = '--cl:#0070c0;--cd:#70c3ff'

def badge(box):
    parts = []
    for k in box.get('kids', []):
        t = clean(re.sub(r'<(/?)p\b[^>]*>', '', k.get('h', '')))
        if ptxt(t).strip(): parts.append(t)
    if not parts: return ''
    body = ' &#8226; '.join(parts)
    body = re.sub(r'<span class="lt">(\d{4})</span>\s*([-–])\s*<span class="lt">(\d{4})</span>', r'<span class="lt">\1\2\3</span>', body)
    return f'<span class="bdg" style="font-size:.84em;{TAG_STYLE}">' + body + '</span>'

def opt_html(letter, body):
    return f'<span class="c" style="{OPT_STYLE}"><b><span class="lt mqo">{letter}</span></b></span>\u2002{body}'

def convert(blocks, report=None, lesson=0):
    """blocks of ONE lesson (no headings); returns the rebuilt list"""
    # stream of paragraphs
    P = []                                     # (block index, html, plain, idx, inm)
    for bi, b in enumerate(blocks):
        if b['t'] == 'p':
            t, ix, im, lt = plain_map(b['h'])
            P.append((bi, b['h'], t, ix, im, lt))
    S = ''; INM = []; LT = []; seg = []        # joined plain text and, per paragraph, its start in S
    for k, (bi, h, t, ix, im, lt) in enumerate(P):
        seg.append(len(S)); S += t + '\n'; INM += im + [False]; LT += lt + [False]
    seg.append(len(S))

    def locate(pos):                           # S position -> (paragraph k, plain index)
        lo, hi = 0, len(P) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if seg[mid] <= pos: lo = mid
            else: hi = mid - 1
        return lo, pos - seg[lo]

    def hslice(p0, i0, p1, i1):                # html between (paragraph, plain index) points: list of per-paragraph pieces
        out = []
        for k in range(p0, p1 + 1):
            bi, h, t, ix, im, lt = P[k]
            a = 0 if k > p0 else (ix[i0] if i0 < len(ix) else len(h))
            b = len(h) if k < p1 else (ix[i1] if i1 < len(ix) else len(h))
            if b > a: out.append(cut(h, a, b))
        return ' '.join(x for x in (clean(o) for o in out) if ptxt(x).strip() or '<math' in x)

    def html_of_raw(a, b):
        p0, i0 = locate(a); p1, i1 = locate(b)
        if i1 == 0 and p1 > p0: p1 -= 1; i1 = len(P[p1][2])
        return hslice(p0, i0, p1, i1)

    # questions
    qs = []; pos = 0; n = 1
    while True:
        m = find_free(qpat(n), S, INM, pos, len(S))
        if not m: break
        qs.append([n, m.start(), m.end()]); pos = m.end(); n += 1
    if not qs: return blocks
    for k, q in enumerate(qs):
        end = qs[k + 1][1] if k + 1 < len(qs) else len(S)
        q.append(end)
    qstart_block = {}
    items = []                                 # per question dict
    for n, s, e, end in qs:
        opts = find_options(S, INM, LT, e, end)
        d = {'n': n, 's': s, 'e': e, 'end': end}
        if opts:
            kind, marks = opts; d['kind'] = kind
            d['q'] = (e, marks[0][0])
            d['o'] = [(marks[i][1], marks[i + 1][0] if i < 3 else end) for i in range(4)]
        else:
            d['kind'] = None; d['q'] = (e, end); d['o'] = None
            maths = re.findall(r'<math>.*?</math>', html_of_raw(e, end), re.S)          # options that are only formulas, the labels typed INSIDE them
            if len(maths) >= 4:
                d['math'] = [re.sub(r'<mspace[^>]*></mspace><mo stretchy="false">\(</mo><mi>[A-D]</mi><mspace[^>]*></mspace>', '', mm) for mm in maths[-4:]]
        items.append(d)

    CARRY = '-ئۆتۆمبیلێکی جوڵاو'            # a statement for the next question that was glued behind the last option
    for k, d in enumerate(items):
        if d['o'] and k + 1 < len(items):
            a, b = d['o'][3]
            p = S.find(CARRY, a, b)
            if p != -1:
                d['o'][3] = (a, p); items[k + 1]['carry'] = (p + 1, b)

    STEM = '* ئەم دەقە'                      # a text for the next questions that was glued behind the last option
    for k, d in enumerate(items):
        if d['o'] and k + 1 < len(items):
            a, b = d['o'][3]
            p = S.find(STEM, a, b)
            if p != -1:
                d['o'][3] = (a, p); items[k + 1]['stem'] = (p, b)

    def html_of(a, b):
        p0, i0 = locate(a); p1, i1 = locate(b)
        if i1 == 0 and p1 > p0: p1 -= 1; i1 = len(P[p1][2])   # the cut sits right at a paragraph start
        return hslice(p0, i0, p1, i1)

    # attachments (non-paragraph blocks).  The docx converter puts a floating picture BEFORE the paragraph it is anchored in and
    # a floating box AFTER its paragraph, so: a box belongs to the question that is running at the end of the paragraph in front of it,
    # a picture to the question running at the start of the paragraph behind it (or to the next question when only that one speaks of a picture)
    def running(pos):                          # index of the last question that started at or before pos (None before the first)
        r = None
        for k, d in enumerate(items):
            if d['s'] <= pos: r = k
        return r
    mention = lambda x: bool(re.search('وێن', ptxt(html_of(x['q'][0], x['q'][1]))))
    imgs = {}; tags = {}; loose = []
    pcount = 0
    for bi, b in enumerate(blocks):
        if b['t'] == 'p':
            pcount += 1; continue
        at = seg[pcount] if pcount < len(seg) else len(S)
        if b['t'] == 'box':
            qi = running(at - 1) if at > 0 else None
            if qi is None: loose.append((bi, b))
            else: tags.setdefault(qi, []).append(b)
        elif b['t'] == 'img':
            qi = running(at)
            if qi is None: qi = 0
            target = qi
            if not mention(items[qi]) and qi + 1 < len(items) and mention(items[qi + 1]): target = qi + 1
            imgs.setdefault(target, []).append(b)
        else:
            loose.append((bi, b))

    out = []
    # blocks before question 1: paragraphs of the first block that precede the number, other blocks as they are
    p0, i0 = locate(items[0]['s'])
    for bi, b in enumerate(blocks):
        if b['t'] == 'p':
            k = [x[0] for x in P].index(bi)
            if k < p0: out.append(b)
        elif bi in [l[0] for l in loose] and blocks.index(b) < (P[p0][0] if P else 0):
            out.append(b)
    lead = hslice(p0, 0, p0, i0) if i0 else ''
    if ptxt(lead).strip(): out.append({'id': f'{blocks[P[p0][0]]["id"]}-l', 't': 'p', 'a': 'j', 'h': lead})

    flags = []
    for k, d in enumerate(items):
        n = d['n']
        bid = f'k4L{lesson}q{n}'
        qh = clean(html_of(*d['q']))
        if d.get('stem'):
            out.append({'id': f'{bid}s', 't': 'p', 'a': 'j', 'h': '<b>' + clean(html_of(*d['stem'])).lstrip('* ') + '</b>'})
        if d.get('carry'): qh = clean(html_of(*d['carry'])) + ' ' + qh
        tg = ' '.join(x for x in (badge(t) for t in tags.get(k, [])) if x)
        head = f'<b><span class="mqn">{n}</span></b>\u2002' + qh + ((' ' + tg) if tg else '')
        out.append({'id': f'{bid}', 't': 'p', 'a': 'j', 'cls': 'mq-q', 'h': head})
        for im in imgs.get(k, []): out.append(im)
        if d['o']:
            ob = [clean(html_of(a, b)) for a, b in d['o']]
            for L, o in zip('ABCD', ob):
                if not ptxt(o).strip() and '<math' not in o: flags.append((n, 'empty option ' + L))
            short = all(len(ptxt(o).strip()) <= 16 for o in ob) and sum(len(ptxt(o).strip()) for o in ob) <= 48
            if short:
                gap = '<span class="gap"></span><span class="gap"></span>'
                out.append({'id': f'{bid}o', 't': 'p', 'cls': 'mq-o', 'h': gap.join('<span class="mqk">' + opt_html(L, o) + '</span>' for L, o in zip('ABCD', ob))})
            else:
                for L, o in zip('ABCD', ob):
                    out.append({'id': f'{bid}{L.lower()}', 't': 'p', 'cls': 'mq-o', 'h': opt_html(L, o)})
        elif d.get('math'):
            for L, o in zip('ABCD', d['math']):
                out.append({'id': f'{bid}{L.lower()}', 't': 'p', 'cls': 'mq-o', 'h': opt_html(L, o)})
            flags.append((n, 'options rebuilt from formulas'))
        else:
            flags.append((n, 'no options found'))
    for bi, b in loose:
        if b['t'] != 'box': out.append(b)
    if report is not None: report.extend(flags)
    return out

def key_box(tbl, nq, report=None):
    """the answer-key table of a lesson (rows: numbers, letters, blank) -> a framed box of small number/letter chips"""
    rows = [[' '.join(ptxt(k.get('h', '')).strip() for k in c.get('kids', [])).strip() for c in r] for r in tbl['rows']]
    title = rows[0][0] if rows and rows[0] else ''
    key = {}
    i = 1
    while i < len(rows) - 1:
        nums, lets = rows[i], rows[i + 1]
        if nums and all(re.fullmatch(r'\d+', x) for x in nums if x) and any(nums):
            for a, b in zip(nums, lets):
                if a and b: key[int(a)] = b.strip().upper()
            i += 2
        else: i += 1
    if not key or sorted(key) != list(range(1, max(key) + 1)) or not all(v in ('A', 'B', 'C', 'D') for v in key.values()):
        if report is not None: report.append(('key', 'cannot read the answer table'))
        return tbl
    if report is not None and max(key) != nq: report.append(('key', f'{max(key)} answers for {nq} questions'))
    chips = ['<span class="mqa"><span class="lt">%d</span>\u2002<b><span class="lt">%s</span></b></span>' % (n, key[n]) for n in sorted(key)]
    bid = tbl['id']
    kids = [{'id': f'{bid}t', 't': 'p', 'a': 'c', 'h': '<span class="c" style="--cl:#1b5e20;--cd:#8fe0a4;font-size:1.08em"><b>' + clean(title) + '</b></span>'}]
    for k in range(0, len(chips), 5):
        kids.append({'id': f'{bid}r{k // 5}', 't': 'p', 'a': 'c', 'cls': 'mq-key', 'h': ' '.join(chips[k:k + 5])})
    return {'id': bid, 't': 'box', 'shape': 'roundRect', 'bg': ['#eaf5ec', '#1b3324'], 'bd': ['#538135', '#7fbf6a'], 'kids': kids}

def apply(blocks, report=None):
    """blocks of the whole section: headings (lesson titles) split the section; the answer key tables stay behind their lesson"""
    norm_obj(blocks)
    out = []; cur = []; lesson = 0
    def flush():
        nonlocal cur
        if not cur: return
        tbls = []
        while cur and cur[-1]['t'] == 'tbl': tbls.insert(0, cur.pop())
        conv = convert(cur, report, lesson)
        nq = sum(1 for x in conv if re.fullmatch(r'k4L\d+q\d+', x['id']))
        out.extend(conv); out.extend(key_box(t, nq, report) for t in tbls); cur = []
    for b in blocks:
        if b['t'] == 'h':
            flush(); out.append(b)
            if ptxt(b['h']).strip().startswith('بەند'): lesson += 1
        else: cur.append(b)
    flush()
    return out
