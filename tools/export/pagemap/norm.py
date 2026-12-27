import re, unicodedata, json
BIDI = re.compile(r'[\u200e\u200f\u202a-\u202e\u2066-\u2069\u200c\u200d\ufeff]')
DIAC = re.compile(r'[\u064b-\u065f\u0670\u0640]')
DIG = {ord(c): str(i) for i, c in enumerate('٠١٢٣٤٥٦٧٨٩')}
DIG.update({ord(c): str(i) for i, c in enumerate('۰۱۲۳۴۵۶۷۸۹')})
MAP = {'ي': 'ی', 'ى': 'ی', 'ك': 'ک', 'ہ': 'ە', 'ھ': 'ه', 'ۀ': 'ە', 'ې': 'ێ', 'ۆ': 'ۆ', 'ڵ': 'ڵ'}
import os
SKEL = bool(os.environ.get('SKEL'))
SK = {ord(a): b for a, b in {'ە': 'ه', 'ێ': 'ی', 'ڕ': 'ر', 'ڵ': 'ل', 'ۆ': 'و', 'ڤ': 'ف', 'ۊ': 'و', 'ۇ': 'و', 'ې': 'ی', 'ئ': '', 'ء': '', 'ۋ': 'و', 'ے': 'ی', 'ڑ': 'ر', 'ݜ': 'ش', 'ؤ': 'و', 'ة': 'ه', 'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا'}.items()}
def norm(s):
    s = BIDI.sub('', s)
    s = unicodedata.normalize('NFKC', s)
    s = DIAC.sub('', s)
    s = s.translate(DIG)
    s = ''.join(MAP.get(c, c) for c in s)
    s = s.lower()
    if SKEL: s = s.translate(SK)           # his grade 11 reference mixes the Kurdish letters with Arabic ones (ه for ە, ك for ک, ی for ێ ...): compare skeletons
    s = s.replace('ڵا', 'L').replace('اڵ', 'L').replace('لا', 'L').replace('ال', 'L')          # lam-alef ligature comes out reversed in the Word PDF
    s = ''.join(c for c in s if c.isalnum())
    return s
TAG = re.compile(r'<[^>]+>')
def html_text(h):
    h = re.sub(r'<br\s*/?>', ' ', h or '')
    h = TAG.sub('', h)
    h = h.replace('&nbsp;', ' ').replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
    return h
def btext(b):
    t = b.get('t')
    out = []
    if 'h' in b and t in ('p', 'h', 'eq'): out.append(html_text(b['h']))
    if t == 'tbl':
        for r in b['rows']:
            for c in r:
                for k in c.get('kids', []): out.append(btext(k))
    for k in b.get('kids', []) or []: out.append(btext(k))
    return ' '.join(x for x in out if x)
