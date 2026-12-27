"""Word (.docx) book from the block data.  usage: make_docx.py <grade 10|11> [sections ...] [--out file.docx]
 - font 47_Sarchia_Jihad (Word shows it when installed), maths as real Word equations (OMML)
 - every part and every «بەندی» (lv1 heading) starts on a new page, frame + header + footer + page numbers
"""
import json, re, sys, os, io, copy
from docx import Document
from docx.shared import Pt, Mm, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement, parse_xml
from lxml import html as LH, etree
import mathml2omml
import partpal
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
FONT = 'Sarchia_Jihad'                      # the family name inside his font file (47_Sarchia_Jihad.ttf); the font itself is embedded in every Word file
MFONT = 'Cambria Math'
BASE = 14  # pt: body text in Sarchia Jihad
HEAD = 16  # pt: headings
SMALL = 10  # pt: header / footer / contents
# light colours only (dark fills print badly) -- one family per grade: (accent text, accent line, soft tint)
PAL = {'10': ('2A74B8', '4AA3DF', 'E3F1FB'), '11': ('1F8A5B', '3DBB85', 'DEF4E9')}      # cover / contents; every part has its own family (partpal.py)
GOLD = 'F2B632'; GOLD2 = 'F2B632'
PHONE = '07702111022'
OUT_W, INN_W = 11, 18                           # text margins (mm): free edge / binding edge
FT = 'ئامادەیی هەڵگورد ...... پەیمانگای (ژیوا) ...... پەیمانگای (میلان)'   # both grades; «وانیار» no longer exists
SECNAME = {'s1': 'بەشی یەکەم', 's2': 'بەشی دووەم', 's3': 'بەشی سێیەم', 's4': 'بەشی چوارەم', 's5': 'بەشی پێنجەم', 's6': 'بەشی شەشەم', 's7': 'بەشی حەوتەم'}
GNAME = {'10': 'پۆلی دەیەمی زانستی', '11': 'پۆلی یازدەیەمی زانستی'}
ARAB = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')

args = sys.argv[1:]
grade = args.pop(0)
out = None
if '--out' in args:
    i = args.index('--out'); out = args[i + 1]; del args[i:i + 2]
RFROM, RTO, NOCOVER, PAGES = 0, None, False, None
if '--from' in args:
    i = args.index('--from'); RFROM = int(args[i + 1]); del args[i:i + 2]
if '--to' in args:
    i = args.index('--to'); RTO = int(args[i + 1]); del args[i:i + 2]
if '--pages' in args:
    i = args.index('--pages'); PAGES = args[i + 1]; del args[i:i + 2]
if '--nocover' in args:
    args.remove('--nocover'); NOCOVER = True
secs = args or ([f'k{i}' for i in range(1, 9)] if grade == '11' else [f's{i}' for i in range(1, 8)])
out = out or f'{HERE}/out/physics_grade{grade}.docx'


# ------------------------------------------------------------------ low level helpers
def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn('w:' + k), str(v))
    return e


def set_fonts(rpr, font=FONT):
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = el('w:rFonts'); rpr.insert(0, rf)
    for a in ('ascii', 'hAnsi', 'cs', 'eastAsia'):
        rf.set(qn('w:' + a), font)


def hexcol(c, default=None):
    if not c: return default
    c = c.strip().lstrip('#')
    if re.fullmatch(r'[0-9a-fA-F]{6}', c): return c.upper()
    if re.fullmatch(r'[0-9a-fA-F]{3}', c): return ''.join(x * 2 for x in c).upper()
    return default


def shade(pr, fill):
    for s in pr.findall(qn('w:shd')): pr.remove(s)
    pr.append(el('w:shd', val='clear', color='auto', fill=fill))


def parse_style(s):
    d = {}
    for part in (s or '').split(';'):
        if ':' in part:
            k, v = part.split(':', 1); d[k.strip()] = v.strip()
    return d


# ------------------------------------------------------------------ document / styles
doc = Document()
st = doc.styles['Normal']
st.font.size = Pt(BASE)
set_fonts(st.element.get_or_add_rPr())
rp = st.element.get_or_add_rPr()
rp.append(el('w:szCs', val=BASE * 2))
pf = st.paragraph_format
pf.space_after = Pt(1.5); pf.space_before = Pt(0); pf.line_spacing = 0.833      # the reference book: 16.4 pt lines for 14 pt Sarchia Jihad (= 0.8 x the natural height)
# default paragraph properties: right-to-left
ppd = st.element.get_or_add_pPr(); ppd.append(el('w:bidi'))
# document defaults for complex script language
dd = doc.styles.element.find(qn('w:docDefaults'))
if dd is not None:
    rpd = dd.find('.//' + qn('w:rPr'))
    if rpd is not None:
        lang = rpd.find(qn('w:lang'))
        if lang is None:
            lang = el('w:lang'); rpd.append(lang)
        lang.set(qn('w:bidi'), 'ckb-IQ')
        set_fonts(rpd)

doc.settings.element.find(qn('w:zoom')).addnext(el('w:mirrorMargins'))
doc.settings.odd_and_even_pages_header_footer = True                          # the page frame picture is mirrored on even pages     # odd / even pages: the binding margin alternates
sec0 = doc.sections[0]
sec0.page_width = Mm(210); sec0.page_height = Mm(297)


def add_run(p, text, color=None, bold=False, size=None, italic=False, sup=False, sub=False, shd=None, hl=None, font=FONT):
    if text == '': return None
    parts = []
    # split into runs by script so every run has the right direction/font
    for m in re.finditer(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF\u200c\u200d]+|[^\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF\u200c\u200d]+', text):
        parts.append(m.group(0))
    last = None
    for seg in parts:
        arab = bool(ARAB.search(seg))
        if not arab and not seg.strip() and last is not None:   # keep spaces with the neighbour script
            arab = last
        r = p.add_run(seg)
        rpr = r._r.get_or_add_rPr()
        set_fonts(rpr, font)
        if arab: rpr.append(el('w:rtl'))
        if bold:
            rpr.append(el('w:b')); rpr.append(el('w:bCs'))
        if italic:
            rpr.append(el('w:i')); rpr.append(el('w:iCs'))
        if color: rpr.append(el('w:color', val=color))
        if size:
            rpr.append(el('w:sz', val=int(round(size * 2)))); rpr.append(el('w:szCs', val=int(round(size * 2))))
        if hl: rpr.append(el('w:highlight', val=hl))
        if shd: rpr.append(el('w:shd', val='clear', color='auto', fill=shd))
        if sup: rpr.append(el('w:vertAlign', val='superscript'))
        if sub: rpr.append(el('w:vertAlign', val='subscript'))
        # schema order: rFonts b bCs i iCs color sz szCs highlight u shd vertAlign rtl   -> sort
        order = ['rFonts', 'b', 'bCs', 'i', 'iCs', 'color', 'sz', 'szCs', 'highlight', 'shd', 'vertAlign', 'rtl']
        kids = list(rpr)
        kids.sort(key=lambda k: order.index(etree.QName(k).localname) if etree.QName(k).localname in order else 99)
        for k in kids: rpr.remove(k)
        for k in kids: rpr.append(k)
        last = arab
    return None


def leaf_colors(m, default):
    """colour of every non-empty text leaf of a MathML tree (document order)"""
    res = []
    def walk(e, col):
        css = parse_style(e.get('style')) if isinstance(e.tag, str) else {}
        if '--cl' in css: col = hexcol(css['--cl'], col)
        if e.tag in ('mi', 'mn', 'mo', 'mtext'):
            if (e.text or '').strip() != '' or (e.text or '') != '':
                if (e.text or '') != '': res.append(col)
            return
        for c in e:
            if isinstance(c.tag, str): walk(c, col)
    walk(m, default)
    return res


UNIT1 = set('m s g N J W K C A V T Ω'.split())
UNITM = set('kg cm mm km mg ms mol Pa Hz eV cal kW MJ kJ mL nm μm µm ml cd min rad Wb Bq Gy kPa atm kN μF mF μC mC nC pF μs ns kV mV mA μA kΩ MΩ mT μT μg ng dm pm fm kHz MHz GHz kWh'.split())
LINKS = set('°℃·⋅∙./')


def _txt(e): return ''.join(e.itertext()).strip()


def _unit_tree(e):
    """True if every letter-token (mi) inside e is a unit symbol and there is no number: a fraction like J / kg.degC"""
    mis = [x for x in e.iter() if isinstance(x.tag, str) and x.tag == 'mi']
    return bool(mis) and not any(isinstance(x.tag, str) and x.tag == 'mn' for x in e.iter()) and all(_txt(x) in UNIT1 or _txt(x) in UNITM for x in mis)


def _upright(e):
    for x in e.iter():
        if isinstance(x.tag, str) and x.tag == 'mi': x.set('mathvariant', 'normal')


def _unwrap(e):
    while e is not None and e.tag == 'mrow':
        ks = [c for c in e if isinstance(c.tag, str)]
        if len(ks) != 1: break
        e = ks[0]
    return e


def _chain(parent, chain):
    kids = [k for k in parent if isinstance(k.tag, str)]
    i = 0
    while i < len(kids):
        k = kids[i]; t = k.tag; step = 1
        if t == 'mn': chain = True
        elif t == 'mspace': pass
        elif t == 'mo': chain = chain and (_txt(k) in LINKS or _txt(k) == '')
        elif t == 'mi':
            x = _txt(k)
            done = False
            if chain:
                for L in (3, 2):                               # k g -> kg, P a -> Pa, H z -> Hz (the units are stored letter by letter)
                    seq = kids[i:i + L]
                    if len(seq) == L and all(c.tag == 'mi' and len(_txt(c)) == 1 for c in seq) and ''.join(_txt(c) for c in seq) in UNITM:
                        for c in seq: c.set('mathvariant', 'normal')
                        step = L; done = True; break
            if not done:
                nxt = kids[i + 1] if i + 1 < len(kids) else None
                lone = x in UNIT1 and not (nxt is not None and nxt.tag == 'mi' and _txt(nxt) not in UNIT1 and _txt(nxt) not in UNITM)
                if chain and (lone or x in UNITM): k.set('mathvariant', 'normal')
                else: chain = False
        elif t in ('msup', 'msub', 'msubsup'):
            base = _unwrap(next((c for c in k if isinstance(c.tag, str)), None))
            if base is None: chain = False
            elif base.tag == 'mi' and chain and (_txt(base) in UNIT1 or _txt(base) in UNITM): base.set('mathvariant', 'normal')
            elif base.tag == 'mn' or (base.tag == 'mrow' and any(isinstance(c.tag, str) and c.tag == 'mn' for c in base)): chain = True
            else: chain = False
        elif t == 'mfrac':
            if chain and _unit_tree(k): _upright(k)
            else: chain = False
        elif t == 'mrow': chain = _chain(k, chain)
        else: chain = False
        i += step
    return chain


def mark_units(m):
    """his book: a unit (kg, m, N, J/kg.degC ...) stands upright, only the letters of quantities are slanted"""
    _chain(m, False)
    return m



def omml(m, color=None, size=None, display=False):
    """m: lxml <math> element (parsed with the html parser)"""
    mark_units(m)
    cols = leaf_colors(m, color)
    x = etree.tostring(m, method='xml', with_tail=False).decode()
    x = re.sub(r'<math\b', '<math xmlns="http://www.w3.org/1998/Math/MathML"', x, count=1)
    try:
        x = mathml2omml.convert(x)
    except Exception as e:  # pragma: no cover
        print('omml fail', e, x[:80]); return None
    x = re.sub(r'(<m:pos m:val="(?:top|bot)"/>)</m:groupChr>', r'\1</m:groupChrPr>', x)
    try:
        root = etree.fromstring(f'<root xmlns:m="{M_NS}" xmlns:w="{W_NS}">{x}</root>')
    except etree.XMLSyntaxError as e:
        print('omml bad xml', e); return None
    for bx in list(root.iter(f'{{{M_NS}}}box')):               # <m:box> wrappers (from <mrow>) hide the whole formula in LibreOffice: unwrap them
        if bx.find(f'{{{M_NS}}}boxPr') is not None: continue
        es = bx.findall(f'{{{M_NS}}}e')
        if len(es) != 1 or len(bx) != 1: continue
        par = bx.getparent(); at = par.index(bx)
        for k, ch in enumerate(list(es[0])): par.insert(at + k, ch)
        par.remove(bx)
    runs = list(root.iter(f'{{{M_NS}}}r'))
    full = [r for r in runs if (r.find(f'{{{M_NS}}}t') is not None and (r.find(f'{{{M_NS}}}t').text or '') != '')]
    use = cols if len(cols) == len(full) else None
    fullset = set(id(r) for r in full)
    k = 0
    for r in runs:
        t = r.find(f'{{{M_NS}}}t')
        txt = (t.text or '') if t is not None else ''
        if t is not None and txt == '':          # <mspace>: a real (non-breaking) space in a normal-text run
            t.text = '\u00a0'
            rp0 = r.find(f'{{{M_NS}}}rPr')
            if rp0 is None:
                rp0 = etree.Element(f'{{{M_NS}}}rPr'); r.insert(0, rp0)
            if rp0.find(f'{{{M_NS}}}nor') is None: etree.SubElement(rp0, f'{{{M_NS}}}nor')
            txt = '\u00a0'
        c = color
        if id(r) in fullset and use is not None:
            c = use[k]; k += 1
        wr = etree.Element(f'{{{W_NS}}}rPr')
        rf = etree.SubElement(wr, f'{{{W_NS}}}rFonts')
        f = FONT if ARAB.search(txt) else MFONT
        for a in ('ascii', 'hAnsi', 'cs', 'eastAsia'): rf.set(f'{{{W_NS}}}{a}', f)
        if c:
            ce = etree.SubElement(wr, f'{{{W_NS}}}color'); ce.set(f'{{{W_NS}}}val', c)
        if size:
            s1 = etree.SubElement(wr, f'{{{W_NS}}}sz'); s1.set(f'{{{W_NS}}}val', str(int(size * 2)))
            s2 = etree.SubElement(wr, f'{{{W_NS}}}szCs'); s2.set(f'{{{W_NS}}}val', str(int(size * 2)))
        rpr = r.find(f'{{{M_NS}}}rPr')
        if rpr is not None: rpr.addnext(wr)
        else: r.insert(0, wr)
    om = root[0]
    wrapper = f'<w:p xmlns:w="{W_NS}" xmlns:m="{M_NS}">{etree.tostring(om).decode()}</w:p>'
    return parse_xml(wrapper)[0]


# ------------------------------------------------------------------ Word styles
# The book uses real Word styles, so the font, size, line / paragraph spacing, the look of a question or of an answer are changed in ONE place
# (Home > Styles > right click a style > Modify) instead of paragraph by paragraph.  Colours of headings / boxes are per part and stay on the paragraph.
S_HEAD = {1: 'Heading1', 2: 'Heading2', 3: 'Heading3'}
S_QUEST, S_EQ, S_FIG, S_ALAB, S_ATXT = 'PAQuestion', 'PAEquation', 'PAFigure', 'PAAnswerLabel', 'PAAnswerText'
# effective values: twips for spacing, half-points for size, line in 240ths (auto)
SPEC = {
    None:      dict(before=0, after=30, line=200, sz=BASE * 2, b=False, jc=None, keepNext=False, keepLines=False),
    S_HEAD[1]: dict(before=220, after=100, line=240, sz=HEAD * 2, b=True, jc=None, keepNext=True, keepLines=True),
    S_HEAD[2]: dict(before=160, after=80, line=240, sz=HEAD * 2, b=True, jc=None, keepNext=True, keepLines=True),
    S_HEAD[3]: dict(before=140, after=60, line=240, sz=HEAD * 2, b=True, jc=None, keepNext=True, keepLines=True),
    S_QUEST:   dict(before=0, after=30, line=200, sz=BASE * 2, b=False, jc=None, keepNext=False, keepLines=False),
    S_EQ:      dict(before=40, after=40, line=240, sz=BASE * 2, b=False, jc='center', keepNext=False, keepLines=True),
    S_FIG:     dict(before=80, after=80, line=240, sz=BASE * 2, b=False, jc='center', keepNext=False, keepLines=True),
    S_ALAB:    dict(before=0, after=20, line=240, sz=19, b=True, jc=None, keepNext=True, keepLines=False),
    S_ATXT:    dict(before=0, after=30, line=200, sz=BASE * 2, b=False, jc=None, keepNext=False, keepLines=False),
}


def _sty(sid, name, ppr='', rpr='', based='Normal', prio=None, custom=True, nxt='Normal'):
    cs = ' w:customStyle="1"' if custom else ''
    return parse_xml(
        f'<w:style xmlns:w="{W_NS}" w:type="paragraph"{cs} w:styleId="{sid}"><w:name w:val="{name}"/>'
        f'<w:basedOn w:val="{based}"/><w:next w:val="{nxt}"/>' + (f'<w:uiPriority w:val="{prio}"/>' if prio else '') + '<w:qFormat/>'
        + (f'<w:pPr>{ppr}</w:pPr>' if ppr else '') + (f'<w:rPr>{rpr}</w:rPr>' if rpr else '') + '</w:style>')


def setup_styles():
    root = doc.styles.element
    for rf in root.iter(qn('w:rFonts')):                        # fonts by name only (no theme fonts), so the Normal style decides
        for a in list(rf.attrib):
            if etree.QName(a).localname.lower().endswith('theme'): del rf.attrib[a]
    for st_ in root.findall(qn('w:style')):
        sid = st_.get(qn('w:styleId'))
        rpr = st_.find(qn('w:rPr'))
        if sid != 'Normal' and rpr is not None:
            for rf in rpr.findall(qn('w:rFonts')): rpr.remove(rf)      # every style inherits the Normal font
        if sid in ('Heading1', 'Heading2', 'Heading3', 'Heading1Char', 'Heading2Char', 'Heading3Char'): root.remove(st_)
    bold = '<w:b/><w:bCs/>'
    def p_(k):                                                          # pPr xml from a SPEC entry (only what differs from Normal is written)
        v = SPEC[k]; x = ''
        if v['keepNext']: x += '<w:keepNext/>'
        if v['keepLines']: x += '<w:keepLines/>'
        x += f'<w:spacing w:before="{v["before"]}" w:after="{v["after"]}" w:line="{v["line"]}" w:lineRule="auto"/>'
        return x
    new = []
    for lv in (1, 2, 3):
        k = S_HEAD[lv]
        new.append(_sty(f'Heading{lv}', f'heading {lv}', p_(k) + f'<w:outlineLvl w:val="{lv - 1}"/>', bold + f'<w:sz w:val="{HEAD * 2}"/><w:szCs w:val="{HEAD * 2}"/>', custom=False, prio=9))
    new.append(_sty(S_QUEST, 'پرسیار', p_(S_QUEST), prio=10))
    new.append(_sty(S_EQ, 'هاوکێشە', p_(S_EQ) + '<w:jc w:val="center"/>', prio=11))
    new.append(_sty(S_FIG, 'وێنە', p_(S_FIG) + '<w:jc w:val="center"/>', prio=12))
    new.append(_sty(S_ALAB, 'ناونیشانی وەڵام', p_(S_ALAB), bold + '<w:sz w:val="19"/><w:szCs w:val="19"/>', prio=13))
    new.append(_sty(S_ATXT, 'نووسینی وەڵام', p_(S_ATXT), prio=14))
    for e in new: root.append(e)
    # the Normal style must hold exactly the SPEC values
    nm = root.find(f".//{qn('w:style')}[@{qn('w:styleId')}='Normal']")
    for sp in nm.findall(qn('w:pPr') + '/' + qn('w:spacing')): sp.attrib.clear(); sp.set(qn('w:before'), '0'); sp.set(qn('w:after'), '30'); sp.set(qn('w:line'), str(SPEC[None]['line'])); sp.set(qn('w:lineRule'), 'auto')
    rpr = nm.find(qn('w:rPr'))
    for t_ in ('sz', 'szCs'):
        for e in rpr.findall(qn('w:' + t_)): rpr.remove(e)
    rpr.append(el('w:sz', val=BASE * 2)); rpr.append(el('w:szCs', val=BASE * 2))


setup_styles()


def use_style(p, sid):
    ppr = p._p.get_or_add_pPr()
    for e in ppr.findall(qn('w:pStyle')): ppr.remove(e)
    ppr.insert(0, el('w:pStyle', val=sid))
    return p


def strip_fonts(root):
    """header / footer: the font comes from the Normal style as well (sizes stay as they are)"""
    W = lambda t: qn('w:' + t)
    for r in root.iter(W('r')):
        rpr = r.find(W('rPr'))
        if rpr is None: continue
        rf = rpr.find(W('rFonts'))
        if rf is not None and all(rf.get(W(a)) in (None, FONT) for a in ('ascii', 'hAnsi', 'cs', 'eastAsia')): rpr.remove(rf)
        if not len(rpr): r.remove(rpr)


def clean_direct(body):
    """drops direct formatting that only repeats what the paragraph's style already says, so changing a style really changes the whole book"""
    W = lambda t: qn('w:' + t)
    for p in body.iter(W('p')):
        ppr = p.find(W('pPr'))
        ps = ppr.find(W('pStyle')) if ppr is not None else None
        sid = ps.get(W('val')) if ps is not None else None
        sp_ = SPEC.get(sid, SPEC[None])
        if ppr is not None:
            b_ = ppr.find(W('bidi'))
            if b_ is not None: ppr.remove(b_)                    # every style is right-to-left (Normal)
            for t_, key in (('keepNext', 'keepNext'), ('keepLines', 'keepLines')):
                e = ppr.find(W(t_))
                if e is not None and sp_[key]: ppr.remove(e)
            sp = ppr.find(W('spacing'))
            if sp is not None:
                for a, key in (('before', 'before'), ('after', 'after')):
                    if sp.get(W(a)) is not None and sp.get(W(a)) == str(sp_[key]): del sp.attrib[W(a)]
                if sp.get(W('line')) is not None and sp.get(W('lineRule')) in (None, 'auto') and sp.get(W('line')) == str(sp_['line']):
                    del sp.attrib[W('line')]
                    if sp.get(W('lineRule')) is not None: del sp.attrib[W('lineRule')]
                if not sp.attrib: ppr.remove(sp)
            jc = ppr.find(W('jc'))
            if jc is not None and jc.get(W('val')) == sp_['jc']: ppr.remove(jc)
        for r in list(p.iter(W('r'))):
            if etree.QName(r.getparent()).namespace == M_NS: continue
            rpr = r.find(W('rPr'))
            if rpr is None: continue
            rf = rpr.find(W('rFonts'))
            if rf is not None and all(rf.get(W(a)) in (None, FONT) for a in ('ascii', 'hAnsi', 'cs', 'eastAsia')): rpr.remove(rf)
            for t_ in ('sz', 'szCs'):
                e = rpr.find(W(t_))
                if e is not None and e.get(W('val')) == str(sp_['sz']): rpr.remove(e)
            if sp_['b']:
                for t_ in ('b', 'bCs'):
                    e = rpr.find(W(t_))
                    if e is not None and e.get(W('val')) in (None, '1', 'true'): rpr.remove(e)
            if not len(rpr): r.remove(rpr)


# ------------------------------------------------------------------ block rendering
class Ctx:
    def __init__(self, sec, th, width_cm):
        self.sec = sec; self.th = th; self.width_cm = width_cm
        self.ink = None; self.size = BASE; self.bold = False


def new_par(cont, ctx=None, align=None, keep_next=False, keep_lines=False, before=None, after=None):
    if hasattr(cont, '_fresh') and cont._fresh:
        p = cont._fresh_p; cont._fresh = False
    else:
        p = cont.add_paragraph()
    ppr = p._p.get_or_add_pPr()
    if ppr.find(qn('w:bidi')) is None: ppr.append(el('w:bidi'))
    if align == 'c': p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == 'j': p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if keep_next: p.paragraph_format.keep_with_next = True
    if keep_lines: p.paragraph_format.keep_together = True
    if before is not None: p.paragraph_format.space_before = Pt(before)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p


def inline(p, node, st, ctx):
    """st = dict(color,bold,size,italic,sup,sub,shd,hl)"""
    def emit(t, s):
        t = t.replace('\u00a0', ' ')
        if t: add_run(p, t, color=s.get('color'), bold=s.get('bold'), size=s.get('size'), italic=s.get('italic'), sup=s.get('sup'), sub=s.get('sub'), shd=s.get('shd'), hl=s.get('hl'))
    if node.text: emit(re.sub(r'\s+', ' ', node.text), st)
    for ch in node:
        tag = ch.tag if isinstance(ch.tag, str) else ''
        s = dict(st)
        cls = (ch.get('class') or '').split()
        css = parse_style(ch.get('style'))
        if tag == 'math' and math_simple(ch):
            for txt, ital in math_runs(ch):
                s2 = dict(s); s2['italic'] = ital or s.get('italic')
                t2 = txt.replace('\u00a0', ' ')
                add_run(p, t2, color=s2.get('color'), bold=s2.get('bold'), size=s2.get('size') or ctx.size, italic=s2['italic'], sup=s2.get('sup'), sub=s2.get('sub'), shd=s2.get('shd'), hl=s2.get('hl'), font=FONT if ARAB.search(t2) else MFONT)
        elif tag == 'math':
            o = omml(ch, color=s.get('color'), size=s.get('size') or ctx.size)
            if o is not None: p._p.append(o)
            else:
                for txt, ital in math_runs(ch):
                    add_run(p, txt, color=s.get('color'), size=s.get('size') or ctx.size, italic=ital, font=MFONT)
        elif tag == 'br':
            p.add_run().add_break()
        elif tag in ('svg', 'img'):
            pass
        else:
            if tag in ('b', 'strong'): s['bold'] = True
            if tag in ('i', 'em'): s['italic'] = True
            if tag == 'sup': s['sup'] = True
            if tag == 'sub': s['sub'] = True
            if tag == 'mark': s['hl'] = 'yellow'
            if 'c' in cls and '--cl' in css and not ctx.ink: s['color'] = hexcol(css['--cl'], s.get('color'))
            if 'bdg' in cls:
                s['bold'] = True
                if getattr(ctx, 'force_color', None): s['color'] = ctx.force_color
                elif '--tl' in css: s['color'] = hexcol(css['--tl'], s.get('color'))
            if 'hl' in cls:
                if 'hl-yellow' in cls: s['hl'] = 'yellow'
                else: s['shd'] = 'B7E4E4'
            if 'font-size' in css and css['font-size'].endswith('em'):
                try: s['size'] = (s.get('size') or ctx.size) * float(css['font-size'][:-2])
                except ValueError: pass
            if css.get('font-weight') in ('700', 'bold', '800', '900'): s['bold'] = True
            if 'gap' in cls:
                emit('    ', s)
            if 'tnum' in cls: pass
            inline(p, ch, s, ctx)
        if ch.tail: emit(re.sub(r'\s+', ' ', ch.tail), st)


SIMPLE = {'mrow', 'mi', 'mn', 'mo', 'mtext', 'mspace'}


def math_simple(m):
    """a label / plain text written in <math>: Kurdish words and bare spaces stay ordinary text.  Every other formula, quantity or unit
    (numbers with units, symbols, fractions, ...) becomes a real Word equation (OMML) -- as in his book."""
    for e in m.iter():
        if e is m or not isinstance(e.tag, str): continue
        if e.tag not in SIMPLE: return False
    txt = ''.join(m.itertext())
    return bool(ARAB.search(txt)) or not txt.strip()


def math_runs(m):
    out = []
    for e in m.iter():
        if e is m or not isinstance(e.tag, str): continue
        if e.tag == 'mspace':
            w = re.sub(r'[^0-9.]', '', e.get('width') or '0.28') or '0.28'
            try: n = max(1, min(6, round(float(w) / 0.28)))
            except ValueError: n = 1
            out.append((' ' * n, False))
        elif e.tag in ('mi', 'mn', 'mo', 'mtext'):
            t = (e.text or '')
            if not t: continue
            ital = e.tag == 'mi' and len(t) == 1 and e.get('mathvariant') != 'normal' and not ARAB.search(t)
            out.append((t, ital))
    return out


def frag(h):
    return LH.fragment_fromstring(h or '', create_parent='div')


def do_p(b, cont, ctx, **kw):
    if len(re.sub(r'<[^>]+>', '', b.get('h') or '')) <= 600: kw.setdefault('keep_lines', True)      # a short paragraph is never cut between two pages
    p = new_par(cont, ctx, align={'c': 'c', 'j': 'j'}.get(b.get('a')), **kw)
    if STRONG.match(btext(b)): use_style(p, S_QUEST)
    st = {'color': ctx.ink, 'bold': ctx.bold, 'size': ctx.size}
    inline(p, frag(b['h']), st, ctx)
    return p


def do_eq(b, cont, ctx):
    p = new_par(cont, ctx, align='c', before=2, after=2, keep_lines=True)
    use_style(p, S_EQ)
    m = frag(b['h'])
    if len(m) == 1 and m[0].tag == 'math': m = m[0]
    else:
        mm = m.find('.//math')
        m = mm if mm is not None else None
    if m is None: return p
    base = {'color': ctx.ink, 'size': ctx.size, 'bold': ctx.bold}
    if math_simple(m):                      # a label / plain number: ordinary text, not a Word equation
        cols = leaf_colors(m, ctx.ink)
        k = 0
        for e in m.iter():
            if not isinstance(e.tag, str) or e is m: continue
            if e.tag == 'mspace':
                add_run(p, ' ', size=ctx.size); continue
            if e.tag in ('mi', 'mn', 'mo', 'mtext') and (e.text or '') != '':
                t = e.text; c = cols[k] if k < len(cols) else ctx.ink; k += 1
                ital = e.tag == 'mi' and len(t) == 1 and e.get('mathvariant') != 'normal' and not ARAB.search(t)
                add_run(p, t, color=c, size=ctx.size, italic=ital, bold=('mb' in (e.get('class') or '').split()) and False, font=FONT if ARAB.search(t) else MFONT)
        return p
    o = omml(m, color=ctx.ink, size=ctx.size)
    if o is not None:
        mp = etree.Element(f'{{{M_NS}}}oMathPara', nsmap={'m': M_NS}); mp.append(o)
        p._p.append(mp)
    else:
        for txt, ital in math_runs(m):
            add_run(p, txt, color=ctx.ink, size=ctx.size, italic=ital, font=MFONT)
    return p


def do_h(b, cont, ctx):
    lv = b.get('lv', 1)
    th = ctx.th
    p = new_par(cont, ctx, align='c' if b.get('a') == 'c' else None, keep_next=True, keep_lines=True, before={1: 11, 2: 8, 3: 7}[min(max(lv, 1), 3)], after={1: 5, 2: 4, 3: 3}[min(max(lv, 1), 3)])
    use_style(p, S_HEAD[min(max(lv, 1), 3)])
    ppr = p._p.get_or_add_pPr()
    if lv == 1:                                        # light tinted bar: accent frame, gold end
        shade(ppr, th[2])
        pb = el('w:pBdr')
        pb.append(el('w:top', val='single', sz=10, space=2, color=th[1]))
        pb.append(el('w:left', val='single', sz=10, space=4, color=th[1]))
        pb.append(el('w:bottom', val='single', sz=10, space=2, color=th[1]))
        pb.append(el('w:right', val='single', sz=36, space=4, color=GOLD))
        ppr.append(pb)
        st = {'color': th[0], 'bold': True, 'size': HEAD}
    elif lv == 2:
        pb = el('w:pBdr')
        pb.append(el('w:bottom', val='single', sz=8, space=1, color=th[1]))
        pb.append(el('w:right', val='single', sz=30, space=4, color=th[1]))
        ppr.append(pb)
        shade(ppr, th[2])
        st = {'color': th[0], 'bold': True, 'size': HEAD}
    else:
        st = {'color': th[0], 'bold': True, 'size': HEAD}
    # heading paragraphs keep their own colours only on level 3
    sav = ctx.ink
    ctx.force_color = None if lv == 1 else th[0]
    ctx.ink = 'x' if lv != 3 else None   # truthy: ignore span colours (.c) inside lv1/lv2 headings (white / dark ink)
    bm = None
    if lv == 1:
        ctx.lesson_no = getattr(ctx, 'lesson_no', -1) + 1
        bm = f'les_{ctx.sec}_{ctx.lesson_no}'
        BMID[0] += 1
        p._p.append(el('w:bookmarkStart', id=BMID[0], name=bm))
    inline(p, frag(b['h']), st, ctx)
    if bm: p._p.append(el('w:bookmarkEnd', id=BMID[0]))
    ctx.ink = sav; ctx.force_color = None
    # ppr child order (shd/pBdr must precede spacing etc.) -> sort
    order = ['keepNext', 'keepLines', 'pageBreakBefore', 'pBdr', 'shd', 'bidi', 'spacing', 'ind', 'jc']
    kids = list(ppr)
    kids.sort(key=lambda k: order.index(etree.QName(k).localname) if etree.QName(k).localname in order else 50)
    for k in kids: ppr.remove(k)
    for k in kids: ppr.append(k)
    return p


def cell_borders(cell, color, sz=6, sides=('top', 'left', 'bottom', 'right')):
    tcpr = cell._tc.get_or_add_tcPr()
    b = el('w:tcBorders')
    for s in ('top', 'left', 'bottom', 'right'):
        if s in sides: b.append(el('w:' + s, val='single', sz=sz, space=0, color=color))
        else: b.append(el('w:' + s, val='nil'))
    tcpr.append(b)


def cell_margins(cell, top=60, bottom=60, left=110, right=110):
    tcpr = cell._tc.get_or_add_tcPr()
    m = el('w:tcMar')
    for k, v in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        m.append(el('w:' + k, w=v, type='dxa'))
    tcpr.append(m)


def tc_sort(cell):
    tcpr = cell._tc.get_or_add_tcPr()
    order = ['cnfStyle', 'tcW', 'gridSpan', 'hMerge', 'vMerge', 'tcBorders', 'shd', 'noWrap', 'tcMar', 'textDirection', 'tcFitText', 'vAlign', 'hideMark']
    kids = list(tcpr)
    kids.sort(key=lambda k: order.index(etree.QName(k).localname) if etree.QName(k).localname in order else 50)
    for k in kids: tcpr.remove(k)
    for k in kids: tcpr.append(k)


def make_table(cont, rows, cols, width_cm):
    t = cont.add_table(rows=rows, cols=cols)
    if getattr(cont, '_fresh', False):      # table first in a cell: the empty start paragraph is not needed
        cont._fresh_p._p.getparent().remove(cont._fresh_p._p); cont._fresh = False
    tblpr = t._tbl.tblPr
    tblpr.append(el('w:bidiVisual'))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    lay = el('w:tblLayout', type='fixed'); tblpr.append(lay)
    tw = tblpr.find(qn('w:tblW'))
    if tw is None:
        tw = el('w:tblW'); tblpr.append(tw)
    tw.set(qn('w:w'), str(int(width_cm / 2.54 * 1440))); tw.set(qn('w:type'), 'dxa')
    order = ['tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize', 'tblStyleColBandSize', 'tblW', 'jc', 'tblCellSpacing', 'tblInd', 'tblBorders', 'shd', 'tblLayout', 'tblCellMar', 'tblLook']
    kids = list(tblpr)
    kids.sort(key=lambda k: order.index(etree.QName(k).localname) if etree.QName(k).localname in order else 50)
    for k in kids: tblpr.remove(k)
    for k in kids: tblpr.append(k)
    return t


def mark_fresh(cell):
    cell._fresh = True
    cell._fresh_p = cell.paragraphs[0]
    p = cell.paragraphs[0]._p.get_or_add_pPr()
    if p.find(qn('w:bidi')) is None: p.append(el('w:bidi'))


def set_col_width(t, widths_cm):
    grid = t._tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn('w:gridCol'))):
        gc.set(qn('w:w'), str(int(widths_cm[i] / 2.54 * 1440)))


def fill_cell_end(cell):
    """Word needs a paragraph last in every cell; drop an unused empty first paragraph when there is content"""
    if getattr(cell, '_fresh', False):
        cell._fresh = False
        # unused: leave the single empty paragraph (it is the required one)
        p = cell._fresh_p
        pp = p.paragraph_format; pp.space_after = Pt(0); pp.space_before = Pt(0)
        for r in p.runs: pass
    else:
        last = cell.paragraphs[-1]
        if not last.text.strip() and len(cell._tc) > 2 and last._p.getprevious() is not None and last._p.getprevious().tag == qn('w:tbl'):
            pass  # the paragraph after a nested table must stay


def do_box(b, cont, ctx, title=False):
    th = ctx.th
    bg = hexcol((b.get('bg') or [None])[0], 'F4F7FD'); bd = hexcol((b.get('bd') or [None])[0], th[1])
    if title: bg, bd = th[2], th[1]
    t = make_table(cont, 1, 1, ctx.width_cm)
    c = t.cell(0, 0)
    set_col_width(t, [ctx.width_cm])
    tcpr = c._tc.get_or_add_tcPr(); tcpr.append(el('w:shd', val='clear', color='auto', fill=bg))
    cell_borders(c, bd, 24 if title else 12); cell_margins(c, 60 if title else 110, 60 if title else 110, 180, 180); tc_sort(c)
    mark_fresh(c)
    sub = copy.copy(ctx); sub.width_cm = ctx.width_cm - 0.8
    if title: sub.title_mode = True
    if b.get('ink'): sub.ink = hexcol(b['ink'] if isinstance(b['ink'], str) else (b['ink'][0] if isinstance(b['ink'], list) else None), None) or 'FFFFFF'
    render(b['kids'], c, sub)
    fill_cell_end(c)
    spacer(cont)


def spacer(cont, pt=3):
    p = new_par(cont, None, after=0, before=0)
    p.paragraph_format.line_spacing = Pt(pt)
    r = p.add_run(' '); r.font.size = Pt(2)


def do_boxrow(boxes, cont, ctx):
    """2-3 boxes in ONE row (a table without borders, every cell holds one box)"""
    n = len(boxes)
    t = make_table(cont, 1, n, ctx.width_cm)
    cw = ctx.width_cm / n
    set_col_width(t, [cw] * n)
    t.rows[0]._tr.get_or_add_trPr().append(el('w:cantSplit'))
    for i, bx in enumerate(boxes):
        c = t.cell(0, i)
        cell_margins(c, 0, 0, 40, 40); tc_sort(c); mark_fresh(c)
        sub = copy.copy(ctx); sub.width_cm = cw - 0.2
        do_box(bx, c, sub)
        fill_cell_end(c)
    spacer(cont, 2)


def do_sol(b, cont, ctx):
    th = ctx.th
    ans = b.get('kind') == 'ans'
    col = 'D97706' if ans else th[1]
    fill = 'FFF7F0' if ans else 'F3F8FF'
    label = '\u00a0' + (b.get('label') or ('وەڵام' if ans else 'شیکار')) + '\u00a0'
    if PM and ctx.width_cm > 10:                          # page-parity mode: the label stands BESIDE the box (as in the PDF), not on top of it
        LW = 1.35
        t = make_table(cont, 1, 2, ctx.width_cm)
        set_col_width(t, [LW, ctx.width_cm - LW])
        t.rows[0]._tr.get_or_add_trPr().append(el('w:cantSplit'))
        lc, bc = t.cell(0, 0), t.cell(0, 1)
        for c in (lc, bc): tc_sort(c)
        lc._tc.get_or_add_tcPr().append(el('w:vAlign', val='top'))
        cell_margins(lc, 20, 0, 0, 30)
        mark_fresh(lc)
        lp = lc.paragraphs[0]
        pp = lp.paragraph_format; pp.space_after = Pt(0); pp.space_before = Pt(0); pp.line_spacing = 1.0
        lc._fresh = False
        use_style(lp, S_ALAB)
        add_run(lp, label, color='FFFFFF', bold=True, size=9.5, shd=col)
        bc._tc.get_or_add_tcPr().append(el('w:shd', val='clear', color='auto', fill=fill))
        cell_borders(bc, col, 8); cell_margins(bc, 20, 35, 110, 110)
        mark_fresh(bc)
        sub = copy.copy(ctx); sub.width_cm = ctx.width_cm - LW - 0.4
        kids, k = b['kids'], 0
        while k < len(kids):
            if kids[k]['t'] == 'box' and k + 1 < len(kids) and kids[k + 1]['t'] == 'box':     # the "given" boxes stand side by side (as in the PDF)
                j = k
                while j < len(kids) and kids[j]['t'] == 'box' and j - k < 3: j += 1
                do_boxrow(kids[k:j], bc, sub); k = j
            else:
                render([kids[k]], bc, sub); k += 1
        fill_cell_end(bc)
        first = 0
    else:
        t = make_table(cont, 1, 1, ctx.width_cm)
        set_col_width(t, [ctx.width_cm])
        t.rows[0]._tr.get_or_add_trPr().append(el('w:cantSplit'))      # an answer box stays whole on one page
        bc = t.cell(0, 0)
        bc._tc.get_or_add_tcPr().append(el('w:shd', val='clear', color='auto', fill=fill))
        cell_borders(bc, col, 8); cell_margins(bc, 25, 45, 120, 120); tc_sort(bc)
        mark_fresh(bc)
        lp = new_par(bc, None, keep_next=True, after=1, before=0)
        lp.paragraph_format.line_spacing = 1.0
        use_style(lp, S_ALAB)
        add_run(lp, label, color='FFFFFF', bold=True, size=9.5, shd=col)
        sub = copy.copy(ctx); sub.width_cm = ctx.width_cm - 0.5
        render(b['kids'], bc, sub)
        fill_cell_end(bc)
        first = 1
    for p in bc.paragraphs[first:]:                      # tighter lines inside the box (the PDF box is compact)
        ps_ = p._p.pPr.find(qn('w:pStyle')) if p._p.pPr is not None else None
        sid_ = ps_.get(qn('w:val')) if ps_ is not None else None
        if sid_ in (None, S_QUEST):
            use_style(p, S_ATXT)                             # text inside an answer box: its own style (tight lines)
            continue
        if p.paragraph_format.line_spacing is None or p.paragraph_format.line_spacing > 1.1: p.paragraph_format.line_spacing = 1.08
        if p.paragraph_format.space_after is None or p.paragraph_format.space_after > Pt(2): p.paragraph_format.space_after = Pt(1.5)
    spacer(cont)


def do_tbl(b, cont, ctx):
    th = ctx.th
    rows = b['rows']
    ncols = max(sum(c.get('cs', 1) for c in r) for r in rows)
    t = make_table(cont, len(rows), ncols, ctx.width_cm)
    cw = ctx.width_cm / ncols
    set_col_width(t, [cw] * ncols)
    for ri, r in enumerate(rows):
        ci = 0
        trpr = t.rows[ri]._tr.get_or_add_trPr(); trpr.append(el('w:cantSplit'))
        for cdef in r:
            cs = cdef.get('cs', 1)
            cell = t.cell(ri, ci)
            if cs > 1:
                cell = cell.merge(t.cell(ri, ci + cs - 1))
            ci += cs
            bg = hexcol((cdef.get('bg') or [None])[0], 'FFFFFF')
            cell._tc.get_or_add_tcPr().append(el('w:shd', val='clear', color='auto', fill=bg))
            cell_borders(cell, th[1], 6); cell_margins(cell, 50 if not b.get('sz') else 25, 50 if not b.get('sz') else 25, 90, 90)
            tcpr = cell._tc.get_or_add_tcPr(); tcpr.append(el('w:vAlign', val='center'))
            tc_sort(cell)
            mark_fresh(cell)
            sub = copy.copy(ctx); sub.width_cm = max(1.2, cw * cs - 0.4); sub.size = b.get('sz') or (BASE - 1)
            render(cdef.get('kids', []), cell, sub)
            fill_cell_end(cell)
    spacer(cont)


def optimise(bid):
    src = f'{HERE}/pics/{bid}.png'
    os.makedirs(f'{HERE}/pics_opt', exist_ok=True)
    for ext in ('png', 'jpg'):
        if os.path.exists(f'{HERE}/pics_opt/{bid}.{ext}') and os.path.getmtime(f'{HERE}/pics_opt/{bid}.{ext}') >= os.path.getmtime(src):
            return f'{HERE}/pics_opt/{bid}.{ext}'
    im = Image.open(src).convert('RGB')
    cols = im.getcolors(maxcolors=20000)
    if cols is None:                       # photograph
        dst = f'{HERE}/pics_opt/{bid}.jpg'; im.save(dst, quality=88, optimize=True, subsampling=0)
    else:                                  # line art: palette PNG
        dst = f'{HERE}/pics_opt/{bid}.png'; im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(dst, optimize=True)
    return dst


def pic_dims(bid, ctx, maxw=None):
    f0 = f'{HERE}/pics/{bid}.png'
    if not os.path.exists(f0): return None
    wpx, hpx = Image.open(f0).size
    wcm = wpx / 2.5 * 0.75 / 72 * 2.54 * 0.78   # css px -> cm at 96dpi
    wcm = min(wcm, (maxw or ctx.width_cm), ctx.width_cm)
    hcm = wcm * hpx / wpx
    maxh = 19.5
    if hcm > maxh:
        wcm *= maxh / hcm; hcm = maxh
    return wcm, hcm


def do_pic(bid, cont, ctx, align='c', maxw=None):
    d = pic_dims(bid, ctx, maxw)
    if d is None:
        print('no pic', bid); return
    f = optimise(bid)
    wcm, hcm = d
    p = new_par(cont, ctx, align='c', before=4, after=4, keep_lines=True)
    use_style(p, S_FIG)
    r = p.add_run()
    r.add_picture(f, width=Cm(wcm))


def do_img(b, cont, ctx):
    do_pic(b['id'], cont, ctx)


FIGT = ('img', 'svg', 'anim')
STRONG = re.compile(r'^[\s\u200f\u200e]*(?:[\d\u0660-\u0669]+\s*[-\u2013\u2212.)/]|[\d\u0660-\u0669]+\s|\u067e[\d\u0660-\u0669]*\s*/|\u0646\u0645\u0648\u0648\u0646\u06d5|\u0695\u0627\u0647\u06ce\u0646\u0627\u0646)')


def btext(b):
    return re.sub(r'\s+', ' ', re.sub(r'&[a-z#0-9]+;', ' ', re.sub(r'<[^>]+>', ' ', b.get('h') or ''))).strip()


def is_small(b):
    w = b.get('w') or 0
    try: w = float(w)
    except (TypeError, ValueError): w = 0
    return b['t'] in FIGT and w > 0 and (w <= 400 or (b.get('f') and w <= 450))


def est_h(b, width_cm):
    """rough height (cm) of a text block of this width"""
    n = len(btext(b)); cpl = max(10, width_cm * 4.2)
    return (-(-n // int(cpl))) * 0.56 + 0.15


def plan(blocks, ctx):
    """[('blk', b) | ('row', fig, [p...], fig_first)] -- a small picture is joined with the text it belongs to"""
    items = []; i = 0; n = len(blocks)
    while i < n:
        b = blocks[i]
        if b['t'] == 'seq' and b.get('side') and ctx.width_cm > 10 and pic_dims(b['kids'][0]['id'], ctx) is not None:
            fig = dict(b['kids'][0]); fig['_frac'] = b['side'] if 0 < b['side'] < 1 else 0.44      # layout11.py: a figure to the left of the blocks that follow it
            items.append(('row', fig, b['kids'][1:], True)); i += 1; continue
        if is_small(b) and ctx.width_cm > 10:
            d = pic_dims(b['id'], ctx, ctx.width_cm * 0.44)
            nx = blocks[i + 1] if i + 1 < n else None
            if nx is not None and nx.get('pg') is not None: nx = None
            if d and nx is not None and nx['t'] == 'p' and btext(nx):
                tw = ctx.width_cm - d[0] - 0.8
                ps = []; est = 0; k = i + 1
                while k < n and blocks[k]['t'] == 'p' and btext(blocks[k]) and len(ps) < 4 and (k == i + 1 or blocks[k].get('pg') is None):
                    if ps and (STRONG.match(btext(blocks[k])) or est >= d[1]): break
                    ps.append(blocks[k]); est += est_h(blocks[k], tw); k += 1
                items.append(('row', b, ps, True)); i = k; continue
            if d and items and items[-1][0] == 'blk' and items[-1][1]['t'] == 'p' and btext(items[-1][1]) and b.get('pg') is None:
                pv = items.pop()[1]; items.append(('row', b, [pv], False)); i += 1; continue
        items.append(('blk', b)); i += 1
    return items


def unit_keep(items):
    """indexes of the items that must stay on the same page as the NEXT item: question (+ picture) -> answer box"""
    keep = set()
    def typ(it): return 'row' if it[0] == 'row' else it[1]['t']
    def txt(it): return btext(it[2][0]) if it[0] == 'row' and it[3] is False else (btext(it[2][0]) if it[0] == 'row' else btext(it[1]))
    ATT = ('p', 'eq', 'img', 'svg', 'anim', 'tbl', 'row')
    for k, it in enumerate(items):
        if typ(it) != 'sol': continue
        start = k; strong = False
        for j in range(k - 1, -1, -1):
            if k - j > 7 or typ(items[j]) not in ATT or j in keep: break
            start = j
            if typ(items[j]) in ('p', 'row') and STRONG.match(txt(items[j]) or ''): strong = True; break
        if not strong and k - start > 4: start = k - 2
        for j in range(start, k): keep.add(j)
    return keep


def do_row(fig, ps, fig_first, cont, ctx):
    wcm, hcm = pic_dims(fig['id'], ctx, ctx.width_cm * fig.get('_frac', 0.44))
    fw = wcm + 0.6; tw = ctx.width_cm - fw
    t = make_table(cont, 1, 2, ctx.width_cm)
    set_col_width(t, [tw, fw])
    t.rows[0]._tr.get_or_add_trPr().append(el('w:cantSplit'))
    c0, c1 = t.cell(0, 0), t.cell(0, 1)
    for c in (c0, c1):
        cell_margins(c, 0, 0, 70, 70); tc_sort(c); mark_fresh(c)
    sub = copy.copy(ctx); sub.width_cm = tw - 0.3
    render(ps, c0, sub)
    fill_cell_end(c0)
    sub2 = copy.copy(ctx); sub2.width_cm = fw - 0.2
    do_pic(fig['id'], c1, sub2, maxw=wcm)
    fill_cell_end(c1)
    spacer(cont)


def _new_children(cont, n0, fresh):
    el_ = cont._tc if hasattr(cont, '_tc') else cont.element.body
    kids = list(el_)
    tail = 1 if not hasattr(cont, '_tc') else 0          # the body ends with its sectPr
    lo = 0 if fresh else max(0, n0 - tail)
    return kids[lo:len(kids) - tail]


def _count(cont):
    el_ = cont._tc if hasattr(cont, '_tc') else cont.element.body
    return len(el_)


def keep_next_on(elems):
    for e in elems:
        for p in ([e] if e.tag == qn('w:p') else list(e.iter(qn('w:p')))):
            ppr = p.get_or_add_pPr() if hasattr(p, 'get_or_add_pPr') else None
            if ppr is None:
                ppr = p.find(qn('w:pPr'))
                if ppr is None:
                    ppr = OxmlElement('w:pPr'); p.insert(0, ppr)
            if ppr.find(qn('w:keepNext')) is None: ppr.append(el('w:keepNext'))


def page_break_before(elems):
    """the first paragraph of the first element begins a new page (layout flag pb)"""
    for e in elems:
        p = e if e.tag == qn('w:p') else next(e.iter(qn('w:p')), None)
        if p is None: continue
        ppr = p.find(qn('w:pPr'))
        if ppr is None:
            ppr = OxmlElement('w:pPr'); p.insert(0, ppr)
        if ppr.find(qn('w:pageBreakBefore')) is None: ppr.append(el('w:pageBreakBefore'))
        return


def _first_block(it):
    """the block of a plan item that comes FIRST in the book"""
    if it[0] == 'blk': return it[1]
    return it[1] if it[3] else (it[2][0] if it[2] else it[1])


def render(blocks, cont, ctx, flow=False):
    if flow:
        items = plan(blocks, ctx)
        keep = unit_keep(items)
        units = []                                                   # [(pg, [top-level elements])]  (page-parity mode)
        cur = None
        for idx, it in enumerate(items):
            n0 = _count(cont); fresh = getattr(cont, '_fresh', False)
            fb = _first_block(it)
            if PM:
                if cur is not None and len(units) == 1 and not cur[2] and fb.get('pg') is not None:
                    cur[0] = fb.get('pg'); cur[2] = True                  # the part title box / lesson heading before the first page start belong to that first page
                elif fb.get('pg') is not None or cur is None:
                    cur = [fb.get('pg') if fb.get('pg') is not None else fb.get('upg'), [], fb.get('pg') is not None]
                    units.append(cur)
            if it[0] == 'row': do_row(it[1], it[2], it[3], cont, ctx)
            else: render_one(it[1], cont, ctx)
            new = _new_children(cont, n0, fresh)
            if PM: cur[1].extend(new)
            nxt_unit = PM and idx + 1 < len(items) and _first_block(items[idx + 1]).get('pg') is not None
            if idx in keep and not nxt_unit: keep_next_on(new)
            if not PM and it[0] == 'blk' and it[1].get('pb'): page_break_before(new)
        if PM: finish_units(units, ctx)
        return
    for b in blocks:
        n0 = _count(cont); fresh = getattr(cont, '_fresh', False)
        render_one(b, cont, ctx)
        if b.get('pb') and not PM: page_break_before(_new_children(cont, n0, fresh))


def finish_units(units, ctx):
    """every unit = one page of the reference book: a page break before it, and its size fitted to the page (ZW from calibrate_docx.py)"""
    for k, (pg, elems, started) in enumerate(units):
        if not elems: continue
        if k > 0 and started: page_break_before(elems)
        zw = ZW.get(str(pg), {})
        z, fz, tight = zw.get('z', 1.0), zw.get('fz', 1.0), zw.get('tight', False)
        if z != 1.0 or fz != 1.0 or tight: scale_unit(elems, z, fz, tight)
        if UMARK and started: mark_unit(elems, pg)
        if os.environ.get('NOMATH'):                                 # calibration in LibreOffice: its formula objects ignore the run size, so the formulas are left out and counted
            cnt = 0
            for e in elems:
                cnt += len(list(e.iter(f'{{{M_NS}}}f'))) + len(list(e.iter(f'{{{M_NS}}}mr')))
                for om in list(e.iter(f'{{{M_NS}}}oMath')):
                    pr = om.getparent()
                    if pr is not None and pr.tag != f'{{{M_NS}}}oMathPara': pr.remove(om)
                for om in list(e.iter(f'{{{M_NS}}}oMathPara')):
                    pr = om.getparent()
                    if pr is not None: pr.remove(om)
            cf = os.environ.get('CNTFILE')
            if cf:
                dd = json.load(open(cf)) if os.path.exists(cf) else {}
                dd[str(pg)] = cnt
                json.dump(dd, open(cf, 'w'))


def mark_unit(elems, pg):
    for e in elems:
        p = e if e.tag == qn('w:p') else next(e.iter(qn('w:p')), None)
        if p is None: continue
        r = parse_xml(f'<w:r xmlns:w="{W_NS}"><w:rPr><w:color w:val="FFFFFF"/><w:sz w:val="2"/><w:szCs w:val="2"/></w:rPr><w:t>zqU{pg}zq</w:t></w:r>')
        ppr = p.find(qn('w:pPr'))
        if ppr is not None: ppr.addnext(r)
        else: p.insert(0, r)
        return


def scale_unit(elems, z, fz=1.0, tight=False):
    """the text of a unit gets the factor z, its pictures z*fz; `tight` = smaller line / paragraph gaps (the same ladder as print.js)"""
    Wq = qn
    gap = 0.6 if tight else 1.0
    def sz_of(p, rpr):
        e = rpr.find(Wq('w:sz')) if rpr is not None else None
        if e is not None: return int(e.get(Wq('w:val')))
        ppr = p.find(Wq('w:pPr')); st = None
        if ppr is not None and ppr.find(Wq('w:pStyle')) is not None: st = ppr.find(Wq('w:pStyle')).get(Wq('w:val'))
        return SPEC.get(st, SPEC[None])['sz']
    def set_sz(rpr, v):
        for t_ in ('sz', 'szCs'):
            e = rpr.find(Wq('w:' + t_))
            if e is None: e = etree.SubElement(rpr, Wq('w:' + t_))
            e.set(Wq('w:val'), str(v))
    for e in elems:
        for p in ([e] if e.tag == Wq('w:p') else list(e.iter(Wq('w:p')))):
            ppr = p.find(Wq('w:pPr'))
            if ppr is None: ppr = etree.Element(Wq('w:pPr')); p.insert(0, ppr)
            st = ppr.find(Wq('w:pStyle')); st = st.get(Wq('w:val')) if st is not None else None
            spec = SPEC.get(st, SPEC[None])
            sp = ppr.find(Wq('w:spacing'))
            if sp is None: sp = etree.SubElement(ppr, Wq('w:spacing'))
            rule = sp.get(Wq('w:lineRule'), 'auto')
            if sp.get(Wq('w:scaled')) is None:
                for a, dflt in (('before', spec['before']), ('after', spec['after'])):
                    v = int(sp.get(Wq('w:' + a), dflt)); sp.set(Wq('w:' + a), str(max(0, int(round(v * z * gap)))))
                ln = int(sp.get(Wq('w:line'), spec['line']))
                if rule == 'auto':
                    sp.set(Wq('w:line'), str(int(round(ln * (0.94 if tight else 1.0)))))
                else:
                    sp.set(Wq('w:line'), str(max(10, int(round(ln * z)))))
                sp.set(Wq('w:lineRule'), rule)
            prp = ppr.find(Wq('w:rPr'))                                  # the paragraph mark sets the height of an empty / math line
            if prp is None: prp = etree.SubElement(ppr, Wq('w:rPr'))
            set_sz(prp, max(6, int(round(sz_of(p, prp) * z))))
            for cp in p.iter(f'{{{M_NS}}}ctrlPr'):
                crp = cp.find(Wq('w:rPr'))
                if crp is None: crp = etree.SubElement(cp, Wq('w:rPr'))
                set_sz(crp, max(6, int(round(sz_of(p, crp) * z))))
            for r in list(p.iter(Wq('w:r'))) + list(p.iter(f'{{{M_NS}}}r')):
                rpr = r.find(Wq('w:rPr'))
                if rpr is None:
                    rpr = etree.Element(Wq('w:rPr'))
                    mr = r.find(f'{{{M_NS}}}rPr')
                    if mr is not None: mr.addnext(rpr)
                    else: r.insert(0, rpr)
                base = sz_of(p, rpr)
                set_sz(rpr, max(6, int(round(base * z))))
    for e in elems:
        zz = z * fz
        for ext in e.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'):
            ext.set('cx', str(int(int(ext.get('cx')) * zz))); ext.set('cy', str(int(int(ext.get('cy')) * zz)))
        for ext in e.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}ext'):
            if ext.get('cx') is not None: ext.set('cx', str(int(int(ext.get('cx')) * zz))); ext.set('cy', str(int(int(ext.get('cy')) * zz)))
        for m_ in e.iter(Wq('w:tcMar')):
            for c in m_:
                if c.get(Wq('w:w')): c.set(Wq('w:w'), str(int(int(c.get(Wq('w:w'))) * z)))
        for h_ in e.iter(Wq('w:trHeight')):
            if h_.get(Wq('w:val')): h_.set(Wq('w:val'), str(int(int(h_.get(Wq('w:val'))) * z)))


def render_one(b, cont, ctx):
    if True:
        t = b['t']
        if t == 'p': do_p(b, cont, ctx)
        elif t == 'eq': do_eq(b, cont, ctx)
        elif t == 'h': do_h(b, cont, ctx)
        elif t == 'box': do_box(b, cont, ctx, title=getattr(ctx, 'is_first', False) and b is ctx.first_block)
        elif t == 'sol': do_sol(b, cont, ctx)
        elif t == 'tbl': do_tbl(b, cont, ctx)
        elif t in ('svg', 'anim', 'img'): do_pic(b['id'], cont, ctx)
        elif t == 'grp':
            if any(k['t'] == 'box' for k in b['kids']): render(b['kids'], cont, ctx)
            else: do_pic(b['id'], cont, ctx)
        elif t in ('seq',):
            n0 = _count(cont); fresh = getattr(cont, '_fresh', False)
            render(b['kids'], cont, ctx)
            if b.get('keep'):                                    # layout flag: the kids stay on one page
                new = _new_children(cont, n0, fresh)
                keep_next_on(new[:-1])
        elif t == 'note':
            render(b.get('kids', []), cont, ctx)
        elif t == 'hr':
            p = new_par(cont, None, after=2, before=2)
            pb = el('w:pBdr'); pb.append(el('w:bottom', val='single', sz=4, space=1, color='BBBBBB')); p._p.get_or_add_pPr().append(pb)
            p.paragraph_format.line_spacing = Pt(4)
        else:
            print('skip block type', t)


# ------------------------------------------------------------------ page furniture
def set_borders(sec, color):
    sp = sec._sectPr
    for e in sp.findall(qn('w:pgBorders')): sp.remove(e)
    pb = el('w:pgBorders', offsetFrom='text')      # measured from the text: the frame follows the (mirrored) margins and stays clear of the paper edge
    for side in ('top', 'left', 'bottom', 'right'):                 # thick outer + thin inner line, 3.5 mm clear of the text (the PDF frame)
        pb.append(el('w:' + side, val='thickThinSmallGap', sz=12, space=10, color=color))
    mar = sp.find(qn('w:pgMar'))
    mar.addnext(pb)


def field(p, instr, **kw):
    def run_with(child):
        r = p.add_run()
        rpr = r._r.get_or_add_rPr(); set_fonts(rpr)
        if kw.get('color'): rpr.append(el('w:color', val=kw['color']))
        rpr.insert(1, el('w:b')); rpr.append(el('w:sz', val=kw.get('sz', 26)))
        if kw.get('shd'): rpr.append(el('w:shd', val='clear', color='auto', fill=kw['shd']))
        r._r.append(child)
    run_with(el('w:fldChar', fldCharType='begin'))
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' ' + instr + ' '
    run_with(it)
    run_with(el('w:fldChar', fldCharType='separate'))
    tx = OxmlElement('w:t'); tx.text = '1'
    run_with(tx)
    run_with(el('w:fldChar', fldCharType='end'))


def hf_table(part, widths_cm, border_side, color):
    """a borderless one-row table in a header/footer (columns run right to left); only one side carries the rule"""
    tw = sum(widths_cm)
    t = part.add_table(1, len(widths_cm), Cm(tw))
    tblpr = t._tbl.tblPr
    tblpr.append(el('w:bidiVisual'))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblpr.append(el('w:tblLayout', type='fixed'))
    tww = tblpr.find(qn('w:tblW'))
    if tww is None:
        tww = el('w:tblW'); tblpr.append(tww)
    tww.set(qn('w:w'), str(int(tw / 2.54 * 1440))); tww.set(qn('w:type'), 'dxa')
    order = ['tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize', 'tblStyleColBandSize', 'tblW', 'jc', 'tblCellSpacing', 'tblInd', 'tblBorders', 'shd', 'tblLayout', 'tblCellMar', 'tblLook']
    kids = list(tblpr)
    for k in kids: tblpr.remove(k)
    for k in sorted(kids, key=lambda k: order.index(etree.QName(k).localname) if etree.QName(k).localname in order else 99): tblpr.append(k)
    set_col_width(t, widths_cm)
    t.rows[0]._tr.get_or_add_trPr().append(el('w:trHeight', val=352, hRule='exact'))      # 6.2 mm like the PDF header / footer
    cells = []
    for i, c in enumerate(t.rows[0].cells):
        tcpr = c._tc.get_or_add_tcPr()
        tb = el('w:tcBorders')
        tb.append(el(f'w:{border_side}', val='single', sz=8, space=0, color=color))
        tcpr.append(tb)
        cell_margins(c, 10, 10, 20, 20)
        tcpr.append(el('w:vAlign', val='center'))
        tc_sort(c)
        p = c.paragraphs[0]
        ppr = p._p.get_or_add_pPr()
        if ppr.find(qn('w:bidi')) is None: ppr.append(el('w:bidi'))
        p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        cells.append(p)
    return t, cells


def tiny_tail(part, t):
    """Word wants a paragraph after a table in a header/footer: the original first paragraph, made 1 pt high, goes behind the table"""
    hp = part.paragraphs[0]
    for p in list(part.paragraphs)[1:]: p._p.getparent().remove(p._p)
    for r in list(hp.runs): r._r.getparent().remove(r._r)
    t._tbl.getparent().remove(t._tbl); hp._p.addprevious(t._tbl)
    ppr = hp._p.get_or_add_pPr()
    for e in list(ppr): ppr.remove(e)
    ppr.append(el('w:spacing', before=0, after=0, line=20, lineRule='exact'))
    r = hp.add_run(''); rpr = r._r.get_or_add_rPr(); rpr.append(el('w:sz', val=2)); rpr.append(el('w:szCs', val=2))


_DOCPR = [900000]


def frame_picture(part, p, th, tl, tr):
    """the PDF page frame (rounded double frame, soft corner tints) as a full-page picture behind the text, anchored in the header"""
    import frames
    path = frames.get(th[0], th[1], tl, tr)
    run = p.add_run()
    inl = run.add_picture(path, width=Mm(210), height=Mm(297))._inline
    _DOCPR[0] += 1
    WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
    anc = parse_xml(
        f'<wp:anchor xmlns:wp="{WP}" distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="0" behindDoc="1" locked="1" layoutInCell="1" allowOverlap="1">'
        f'<wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH>'
        f'<wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV>'
        f'<wp:extent cx="{inl.extent.cx}" cy="{inl.extent.cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/>'
        f'<wp:docPr id="{_DOCPR[0]}" name="Page frame {_DOCPR[0]}"/><wp:cNvGraphicFramePr/></wp:anchor>')
    anc.append(copy.deepcopy(inl.graphic))
    inl.getparent().replace(inl, anc)


def furniture(sec, sid, th, kick, sub='', title=None, numbered=True):
    """header / footer like the PDF page: [title | part | author] above, [number bubble | school text] below; odd and even pages have the frame
    picture of their own side (the binding margin alternates)"""
    W = (210 - OUT_W - INN_W) / 10
    for hdr, ftr, (tl, tr) in ((sec.header, sec.footer, (OUT_W, INN_W)), (sec.even_page_header, sec.even_page_footer, (INN_W, OUT_W))):
        hdr.is_linked_to_previous = False
        ftr.is_linked_to_previous = False
        # ---- header
        ht, hc = hf_table(hdr, [W * .31, W * .38, W * .31], 'bottom', th[1])
        add_run(hc[0], f'فیزیا : {GNAME[grade]}', color=th[0], bold=True, size=SMALL + 1.5)
        if title is None:
            add_run(hc[1], '\u00a0' + kick + '\u00a0', color='17233D', bold=True, size=SMALL, shd=GOLD)
            if sub: add_run(hc[1], '  ' + sub, color='17233D', bold=True, size=SMALL + 1.5)
        else:
            add_run(hc[1], title, color='17233D', bold=True, size=SMALL + 1.5)
        hc[1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_run(hc[2], 'ئامادەکردنی م. ڕزگار سعید', color='1A2540', bold=True, size=SMALL + 1)
        hc[2].alignment = WD_ALIGN_PARAGRAPH.RIGHT        # in a right-to-left paragraph "right" is the end = the left edge of the page
        tiny_tail(hdr, ht)
        frame_picture(hdr, hdr.paragraphs[-1], th, tl, tr)
        # ---- footer
        ft, fc = hf_table(ftr, [W * .1, W * .8, W * .1], 'top', th[1])
        add_run(fc[1], FT, color=th[0], bold=True, size=SMALL + 0.5)
        fc[1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if numbered:                                       # the contents page carries no number
            add_run(fc[2], '\u00a0', size=SMALL, shd=th[0])
            field(fc[2], 'PAGE', color='FFFFFF', sz=22, shd=th[0])
            add_run(fc[2], '\u00a0', size=SMALL, shd=th[0])
            fc[2].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        tiny_tail(ftr, ft)


def page_setup(sec):
    sec.page_width = Mm(210); sec.page_height = Mm(297)
    # print-safe + spiral binding: mirrored margins.  The section is LTR, so on odd pages left = pgMar.left (the free edge, 12 mm) and right = pgMar.right
    # (the spine side of an RTL booklet, 17 mm); on even pages the two swap.  The frame is >= 9 mm from the paper edge, the text >= 12 mm.
    sec.top_margin = Mm(17.5); sec.bottom_margin = Mm(17.2 + float(os.environ.get('CALPAD', '0')))   # CALPAD: safety strip used only by the LibreOffice calibration
    sec.left_margin = Mm(OUT_W); sec.right_margin = Mm(INN_W)
    sec.header_distance = Mm(9.7); sec.footer_distance = Mm(9.5)


PPR = 'pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange'.split()
RPR = 'rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath'.split()
TRPR = 'cnfStyle divId gridBefore gridAfter wBefore wAfter cantSplit trHeight tblHeader tblCellSpacing jc hidden'.split()


def sort_children(root):
    for tag, order in (('pPr', PPR), ('rPr', RPR), ('trPr', TRPR)):
        for e in root.iter(qn('w:' + tag)):
            if e.getparent() is not None and etree.QName(e.getparent()).namespace == M_NS: pass
            kids = list(e)
            idx = lambda k: order.index(etree.QName(k).localname) if (etree.QName(k).namespace == W_NS and etree.QName(k).localname in order) else 999
            srt = sorted(kids, key=idx)
            if srt != kids:
                for k in kids: e.remove(k)
                for k in srt: e.append(k)


BMID = [0]
SECW = {1: 'یەکەم', 2: 'دووەم', 3: 'سێیەم', 4: 'چوارەم', 5: 'پێنجەم', 6: 'شەشەم', 7: 'حەوتەم', 8: 'هەشتەم'}


def ptxt(h):
    return re.sub(r'\s+', ' ', re.sub(r'ـ+', '', re.sub(r'<[^>]+>', '', h or ''))).strip()


# page parity with the reference book (pagemap/pm<grade>.json): the first block of every page of the reference carries `pg`
PMF = f'{HERE}/pagemap/pm{grade}.json'
PM = json.load(open(PMF)) if os.path.exists(PMF) and not os.environ.get('NOPM') else None
ZWF = os.environ.get('ZWFILE') or f'{HERE}/pagemap/zw{grade}.json'
ZW = json.load(open(ZWF)) if PM and os.path.exists(ZWF) else {}       # per unit: z (text size), fz (picture factor), tight
UMARK = bool(os.environ.get('UMARK'))                                    # calibration only: an invisible marker at the start of every unit


def data_of(sid):
    bl = json.load(open(f'{HERE}/data/{"g11_" if grade == "11" else ""}{sid}.json'))['blocks']
    if PM:
        st = {x['id']: x['pg'] for x in PM['starts']}
        for b in bl:
            b['upg'] = PM['pages'].get(b['id'])
            if b['id'] in st: b['pg'] = st[b['id']]
    return bl


def toc_rows():
    """[(sid, kick, sub, [(num, title)])] -- the parts and their lessons, for the contents page"""
    rows = []
    for sid in secs:
        d = data_of(sid); f = d[0]
        kick = ptxt(f['kids'][0]['h']) if f['t'] == 'box' else ''
        sub = ptxt(f['kids'][1]['h']) if f['t'] == 'box' and len(f['kids']) > 1 else ''
        les = []
        for i, b in enumerate(d):
            if b['t'] == 'h' and b.get('lv') == 1:
                t = ptxt(b['h']).replace('−', '-')
                m = re.match(r'^(?:بەندی)\s*\(?\s*([\d٠-٩]+\s*-\s*[\d٠-٩]+)\s*\)?\s*(.*)$', t)
                num, title = (m.group(1).replace(' ', ''), m.group(2).strip()) if m else ('', t)
                if not title:
                    for x in d[i + 1:i + 4]:
                        mm = re.search(r'class="c"[^>]*>([^<]{2,40}?)\s*[:/]?\s*</span>', x.get('h') or '')
                        if x['t'] == 'p' and mm: title = ptxt(mm.group(1)); break
                les.append((num, title))
        rows.append((sid, kick, sub, les))
    return rows


TOC_D = 0.0


def toc_cells(t, ri, text_runs, bm, pg, level, th):
    """one contents row of a 2-column table: [link text | page number (PAGEREF field, cached value pg)], dotted line below"""
    c0, c1 = t.cell(ri, 0), t.cell(ri, 1)
    fill = th[2] if level == 0 else 'FFFFFF'
    for c in (c0, c1):
        tcpr = c._tc.get_or_add_tcPr()
        bd = el('w:tcBorders')
        for sd in ('top', 'left', 'right'): bd.append(el('w:' + sd, val='nil'))
        bd.append(el('w:bottom', val='dotted' if level else 'single', sz=6 if level else 8, space=0, color=th[1]))
        tcpr.append(bd)
        tcpr.append(el('w:shd', val='clear', color='auto', fill=fill))
        cell_margins(c, 10 if level else 30, 10 if level else 30, 90, 90)
        tc_sort(c)
        pp = c.paragraphs[0]._p.get_or_add_pPr()
        if pp.find(qn('w:bidi')) is None: pp.append(el('w:bidi'))
    p = c0.paragraphs[0]
    p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
    if level: p.paragraph_format.right_indent = Cm(0.7)
    if TOC_D: p.paragraph_format.line_spacing = Pt(15 if level == 0 else 13.5)     # long list: exact line pitch, so it fits one page
    hl = el('w:hyperlink', anchor=bm); hl.set(qn('w:history'), '1')
    p._p.append(hl)
    for txt_, col, bold, size in text_runs:
        r = p.add_run(); r.font.size = Pt(size); r.font.bold = bold
        rpr = r._r.get_or_add_rPr(); set_fonts(rpr); rpr.append(el('w:color', val=col))
        if ARAB.search(txt_): rpr.append(el('w:rtl'))
        t_ = OxmlElement('w:t'); t_.set(qn('xml:space'), 'preserve'); t_.text = txt_; r._r.append(t_)
        hl.append(r._r)
    q = c1.paragraphs[0]
    q.paragraph_format.space_before = Pt(0); q.paragraph_format.space_after = Pt(0); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if TOC_D: q.paragraph_format.line_spacing = Pt(15 if level == 0 else 13.5)
    def run_with(child):
        rr = q.add_run(); rpr = rr._r.get_or_add_rPr(); set_fonts(rpr); rpr.append(el('w:b')); rpr.append(el('w:color', val=th[0])); rpr.append(el('w:sz', val=int((SMALL + (1 if level == 0 else 0) - TOC_D) * 2)))
        rr._r.append(child)
    run_with(el('w:fldChar', fldCharType='begin'))
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = f' PAGEREF {bm} \\h '
    run_with(it)
    run_with(el('w:fldChar', fldCharType='separate'))
    tx = OxmlElement('w:t'); tx.text = str(pg); run_with(tx)
    run_with(el('w:fldChar', fldCharType='end'))


def make_toc(th, pages):
    p = doc.add_paragraph()
    ppr = p._p.get_or_add_pPr(); ppr.append(el('w:bidi'))
    shade(ppr, th[2])
    pb = el('w:pBdr')
    for side, sz, col in (('top', 12, th[1]), ('bottom', 12, th[1]), ('left', 36, GOLD), ('right', 36, GOLD)): pb.append(el('w:' + side, val='single', sz=sz, space=3, color=col))
    ppr.append(pb)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run('پێڕست'); r.font.size = Pt(22); r.font.bold = True
    rpr = r._r.get_or_add_rPr(); set_fonts(rpr); rpr.append(el('w:color', val=th[0]))
    rows = toc_rows()
    n = sum(1 + len(les) for _, _, _, les in rows)
    global TOC_D
    TOC_D = 1.0 if n > 34 else 0.0                     # a long contents list (grade 11) is set one point smaller so it stays on ONE page
    wcm = (210 - OUT_W - INN_W) / 10 - 0.3
    t = make_table(doc, n, 2, wcm)
    set_col_width(t, [wcm - 2.4, 2.4])
    for r_ in t.rows:
        r_._tr.get_or_add_trPr().append(el('w:cantSplit'))
    ri = 0
    for sid, kick, sub, les in rows:
        th = partpal.hexs(partpal.part(grade, sid))                    # the contents carry each part's own colour
        toc_cells(t, ri, [(kick, th[0], True, SMALL + 1 - TOC_D), ('   ' + sub, '17233D', True, SMALL + 1 - TOC_D)], f'les_{sid}_0', pages.get(f'les_{sid}_0', 0), 0, th); ri += 1
        for i, (num, title) in enumerate(les):
            toc_cells(t, ri, [((f'بەندی ({num})   ' if num else ''), th[0], True, SMALL - TOC_D), (title, '17233D', False, SMALL - TOC_D)], f'les_{sid}_{i}', pages.get(f'les_{sid}_{i}', 0), 1, th); ri += 1


def embed_font(path):
    """embeds the Sarchia Jihad font in the .docx (obfuscated .odttf, as Word does itself) so the text looks right on every computer"""
    import zipfile, uuid
    ff = f'{HERE}/fonts/SarchiaJihad.ttf'
    if not os.path.exists(ff): return
    guid = str(uuid.uuid4()).upper()
    key = bytes.fromhex(guid.replace('-', ''))[::-1]
    data = bytearray(open(ff, 'rb').read())
    for i in range(32): data[i] ^= key[i % 16]
    zin = zipfile.ZipFile(path)
    items = [(zi, zin.read(zi.filename)) for zi in zin.infolist()]
    zin.close()
    out_items = []
    for zi, b in items:
        n = zi.filename
        if n == '[Content_Types].xml' and b'odttf' not in b:
            b = b.replace(b'<Default ', b'<Default Extension="odttf" ContentType="application/vnd.openxmlformats-officedocument.obfuscatedFont"/><Default ', 1)
        elif n == 'word/fontTable.xml':
            t = b.decode('utf8')
            ent = (f'<w:font w:name="{FONT}"><w:panose1 w:val="00000000000000000000"/><w:charset w:val="B2"/><w:family w:val="auto"/><w:pitch w:val="variable"/>'
                   f'<w:embedRegular r:id="rIdF1" w:fontKey="{{{guid}}}"/></w:font>')
            t = t.replace('</w:fonts>', ent + '</w:fonts>')
            b = t.encode('utf8')
        elif n == 'word/settings.xml':
            t = b.decode('utf8')
            if '<w:embedTrueTypeFonts' not in t:
                t = re.sub(r'(<w:zoom[^>]*/>)', r'\1<w:embedTrueTypeFonts/>', t, count=1)
            b = t.encode('utf8')
        out_items.append((n, b))
    out_items.append(('word/fonts/font1.odttf', bytes(data)))
    out_items.append(('word/_rels/fontTable.xml.rels', ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                      '<Relationship Id="rIdF1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font" Target="fonts/font1.odttf"/></Relationships>').encode('utf8')))
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, b in out_items: z.writestr(n, b)
    os.replace(tmp, path)


def main():
    th = PAL[grade]
    pages = json.load(open(PAGES)) if PAGES and os.path.exists(PAGES) else {}
    cov = f'{HERE}/out/cover_{grade}.png'
    front = not NOCOVER and RFROM == 0 and os.path.exists(cov)
    if not NOCOVER and not os.path.exists(cov): print('WARNING: no cover image', cov, '- build the whole-book PDF first')
    sec = doc.sections[0]
    if front:
        # cover page: its own section without frame/header/footer
        sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Mm(0)
        sec.header_distance = sec.footer_distance = Mm(0)
        p = doc.paragraphs[0] if doc.paragraphs else doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
        p.add_run().add_picture(cov, width=Mm(209.5), height=Mm(296))
        sec = doc.add_section(WD_SECTION.NEW_PAGE)
        page_setup(sec); furniture(sec, 'toc', th, 'پێڕست', title='پێڕست', numbered=False)
        make_toc(th, pages)
    for n, sid in enumerate(secs):
        d = data_of(sid)
        blocks = d[RFROM:RTO]
        f0 = d[0]
        kick = ptxt(f0['kids'][0]['h']) if f0.get('t') == 'box' else ''
        sub = ptxt(f0['kids'][1]['h']) if f0.get('t') == 'box' and len(f0['kids']) > 1 else ''
        gap = 0
        if PM and n > 0 and front:                    # page map: the reference book has a blank page where a part ended on an odd page -> the same blank page here (LibreOffice ignores the odd-page section break, Word keeps it)
            pg_of = lambda sx: [x['pg'] for x in PM['starts'] if x['sid'] == sx]
            if pg_of(sid) and pg_of(secs[n - 1]): gap = max(0, min(pg_of(sid)) - max(pg_of(secs[n - 1])) - 1)
            for _ in range(gap):                         # a blank page: one tiny paragraph that starts a new page (a trailing page-break paragraph could itself be pushed onto an extra page)
                bq = doc.add_paragraph(); bq.paragraph_format.space_after = Pt(0); bq.paragraph_format.space_before = Pt(0)
                bq.paragraph_format.page_break_before = True
                rq = bq.add_run('\u00a0'); rq.font.size = Pt(1)
        if n > 0 or front: sec = doc.add_section((WD_SECTION.NEW_PAGE if gap or PM else WD_SECTION.ODD_PAGE) if n > 0 else WD_SECTION.NEW_PAGE)   # every part starts on an odd page (a blank page fills the gap)
        page_setup(sec)
        pth = partpal.hexs(partpal.part(grade, sid))
        furniture(sec, sid, pth, kick, sub)
        sp_ = sec._sectPr
        for e in sp_.findall(qn('w:pgNumType')): sp_.remove(e)          # add_section copies the previous section's properties
        if n == 0 and front: sp_.find(qn('w:pgMar')).addnext(el('w:pgNumType', start=1))     # the first part is page 1 (cover and contents have no number)
        width_cm = (210 - OUT_W - INN_W) / 10 - 0.2
        ctx = Ctx(sid, pth, width_cm)
        ctx.newpage = False
        ctx.is_first = RFROM == 0; ctx.first_block = blocks[0]
        render(blocks, doc, ctx, flow=True)
        print(sid, 'blocks', len(blocks))
    clean_direct(doc.element.body)
    sort_children(doc.element)
    sort_children(doc.styles.element)
    for sct in doc.sections:
        for part in (sct.header, sct.footer, sct.even_page_header, sct.even_page_footer):
            strip_fonts(part._element)
            sort_children(part._element)
    cp = doc.core_properties
    cp.title = f'فیزیا - {GNAME[grade]}'; cp.author = 'م. ڕزگار سعید'; cp.language = 'ckb'
    doc.save(out)
    embed_font(out)
    print('saved', out)


main()
