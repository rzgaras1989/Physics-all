"""Grade-11 sections (converted from the docx files k1..k8) -> the same structure the grade-10 sections have:
a title box first, a level-1 heading for every lesson («بەندی ٥-١  title») and a table of contents built from the headings."""
import re, json, copy

KICK = {1: 'بەشی یەکەم', 2: 'بەشی دووەم', 3: 'بەشی سێیەم', 4: 'بەشی چوارەم', 5: 'بەشی پێنجەم', 6: 'بەشی شەشەم', 7: 'بەشی حەوتەم', 8: 'بەشی هەشتەم'}
TITLE = {1: 'جووڵە لە یەک دووریدا', 2: 'جووڵە لە ڕووتەختدا', 3: 'یاساکانی نیوتن لە جووڵەدا', 4: 'دەنگ — پرسیاری هەڵبژاردن',
         5: 'تەوژمی بەهێڵ و بەریەککەوتنەکان', 6: 'هێز و بوارە کارەباییەکان', 7: 'وزەی کارەبا و تەزووی کارەبایی', 8: 'سوڕە کارەباییەکان و بەرگریەکان'}
BG = {1: ['#d9e4f5', '#243a5c'], 2: ['#d4ecec', '#1d4747'], 3: ['#ebf1de', '#323d1a'], 4: ['#fbe5d0', '#5a3a1a'],
      5: ['#ccc1da', '#3b2e4d'], 6: ['#d6e3f8', '#22385c'], 7: ['#f6d6dc', '#5a2230'], 8: ['#d8efe0', '#1f4a32']}
LESSON1 = {'k1-0006': 'جووڵە لەیەک دووریدا'}     # the heading of that lesson is missing in the docx
ARAB_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

def txt(h):
    return re.sub(r'<[^>]+>', '', h or '').replace('\u200c', '').strip()

def tx_of(b):
    return re.sub(r'\s+', ' ', txt(b.get('h')))

def title_box(n, idg):
    return {'id': f'k{n}-t', 't': 'box', 'kids': [
        {'id': f'k{n}-t1', 't': 'p', 'a': 'c', 'h': f'<span class="c" style="--cl:#c00000;--cd:#ff7070;font-size:1.57em"><b>{KICK[n]}</b></span>'},
        {'id': f'k{n}-t2', 't': 'p', 'a': 'c', 'h': f'<span class="c" style="--cl:#00703c;--cd:#70ffb1;font-size:1.43em"><b>{TITLE[n]}</b></span>'}],
        'shape': 'roundRect', 'bg': BG[n], 'bd': ['#215968', '#91cede']}

def lesson_h(bid, num, title):
    return {'id': bid, 't': 'h', 'lv': 1, 'h':
            f'<span class="bdg" style="font-size:1.14em;--bl:#244061;--bd:#244061;--tl:#ffff00;--td:#ffff00"><b>بەندی ({num})</b></span>'
            f'<span class="c" style="--cl:#00b050;--cd:#70ffb1;font-size:1.14em"><b> </b><b><span class="gap"></span></b></span>'
            f'<span class="c" style="--cl:#00b050;--cd:#70ffb1;font-size:1.14em"><b>{title}</b></span>'}

def apply(sid, d):
    n = int(sid[1:])
    if n == 4:                                  # section 4 is a raw multiple-choice bank in the old Arabic spelling of Kurdish
        import mcq11
        d = dict(d); d['blocks'] = mcq11.apply(copy.deepcopy(d['blocks']))
    bl = d['blocks']
    out = []
    i = 0
    # ---- section title
    first = bl[0]
    if first['t'] == 'grp' and first['kids'] and first['kids'][0]['t'] == 'box':
        first = first['kids'][0]
        kb = copy.deepcopy(first)
        for k in kb['kids']:
            k.pop('bg', None)
        kb['id'] = first['id']
        out.append(kb); i = 1
    elif first['t'] == 'box' and len(first.get('kids', [])) >= 2 and txt(first['kids'][0].get('h')).startswith('بەشی'):
        out.append(first); i = 1
    else:
        # titles written as plain headings (k2, k4)
        while i < len(bl) and bl[i]['t'] == 'h' and i < 2 and (i == 0 or n == 2):
            i += 1
        if n == 4: i = 1
        out.append(title_box(n, None))
    # ---- lessons
    rest = bl[i:]
    j = 0
    while j < len(rest):
        b = rest[j]
        nxt = rest[j + 1] if j + 1 < len(rest) else None
        n2 = rest[j + 2] if j + 2 < len(rest) else None
        if b['t'] == 'h' and nxt and nxt['t'] == 'h' and n2 and n2['t'] == 'box' and len(n2.get('kids', [])) == 1 and re.match(r'^بەندی\s*[٠-٩0-9]+\s*-\s*[٠-٩0-9]+$', tx_of(n2['kids'][0])):
            num = re.search(r'([٠-٩0-9]+)\s*-\s*([٠-٩0-9]+)', tx_of(n2['kids'][0]))
            out.append(lesson_h(b['id'], f'{num.group(1)}-{num.group(2)}', tx_of(b)))
            out.append(nxt)
            j += 3; continue
        if b['t'] == 'h' and b.get('lv') == 2 and nxt and nxt['t'] == 'box' and len(nxt.get('kids', [])) == 1 and re.match(r'^بەندی\s*[٠-٩0-9]+\s*-\s*[٠-٩0-9]+$', tx_of(nxt['kids'][0])):
            num = re.search(r'([٠-٩0-9]+)\s*-\s*([٠-٩0-9]+)', tx_of(nxt['kids'][0]))
            out.append(lesson_h(b['id'], f'{num.group(1)}-{num.group(2)}', tx_of(b)))
            j += 2; continue
        if b['t'] == 'box' and len(b.get('kids', [])) == 1 and re.match(r'^بەندی\s*[٠-٩0-9]+\s*-\s*[٠-٩0-9]+$', tx_of(b['kids'][0])):
            num = re.search(r'([٠-٩0-9]+)\s*-\s*([٠-٩0-9]+)', tx_of(b['kids'][0]))
            t = LESSON1.get(b['id'])
            if t:
                out.append(lesson_h(b['id'], f'{num.group(1)}-{num.group(2)}', t)); j += 1; continue
        out.append(b); j += 1
    # lv-2 headings that sit just before a lesson heading and were already consumed are gone; k2 keeps «سەرەتایەک …» as a sub-heading
    toc = []
    def walk(arr):
        for b in arr:
            if b['t'] == 'h':
                toc.append({'id': b['id'], 'lv': b.get('lv', 2), 'tx': tx_of(b)})
            if b.get('kids') and b['t'] in ('grp', 'sol', 'box'):
                pass
    walk(out)
    d = dict(d); d['blocks'] = out; d['toc'] = toc
    return d
