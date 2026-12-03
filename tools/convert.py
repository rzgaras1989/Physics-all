# DOCX (Kurdish RTL physics notes) -> structured content blocks for the Physics-all app.
import sys, os, re, json, hashlib, colorsys, copy
from html import escape
from lxml import etree
from PIL import Image
import omml

NS = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
    'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'pic': 'http://schemas.openxmlformats.org/drawingml/2006/picture',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'wps': 'http://schemas.microsoft.com/office/word/2010/wordprocessingShape',
    'wpg': 'http://schemas.microsoft.com/office/word/2010/wordprocessingGroup',
    'mc': 'http://schemas.openxmlformats.org/markup-compatibility/2006',
    'v': 'urn:schemas-microsoft-com:vml',
    'rel': 'http://schemas.openxmlformats.org/package/2006/relationships',
    'dgm': 'http://schemas.openxmlformats.org/drawingml/2006/diagram',
}
def Q(p, n): return '{%s}%s' % (NS[p], n)
W = '{%s}' % NS['w']; Mn = '{%s}' % NS['m']; A = '{%s}' % NS['a']
ARABIC = re.compile(r'[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]')
EMU_PX = 9525.0

# ---------------------------------------------------------------- colours
def hex2rgb(h):
    h = h.strip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def rgb2hex(r, g, b):
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(x * 255))) for x in (r, g, b))
def lum(h):
    r, g, b = hex2rgb(h)
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
def text_pair(h):
    """Return (light-mode colour, dark-mode colour) for a text colour."""
    r, g, b = hex2rgb(h)
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    h = '#' + h.strip('#')
    light = h
    if lum(h) > 0.45:  # too light on white paper -> darken
        light = rgb2hex(*colorsys.hls_to_rgb(hh, 0.38, min(1, s)))
    dl = max(l, 0.72) if s > 0.15 else 0.88
    dark = rgb2hex(*colorsys.hls_to_rgb(hh, dl, min(1, s * 0.95 + 0.05)))
    return light.lower(), dark.lower()
def fill_pair(h):
    """Return (light bg, dark bg) for a fill colour."""
    h = '#' + h.strip('#')
    r, g, b = hex2rgb(h)
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    light = h
    if l > 0.85:
        dark = rgb2hex(*colorsys.hls_to_rgb(hh, 0.17, min(0.45, s)))
    elif l > 0.6:
        dark = rgb2hex(*colorsys.hls_to_rgb(hh, 0.24, min(0.5, s)))
    else:
        dark = rgb2hex(*colorsys.hls_to_rgb(hh, max(0.22, min(l, 0.36)), s))
    return light.lower(), dark.lower()
def apply_mods(h, el):
    r, g, b = hex2rgb(h)
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    for m in el:
        n = etree.QName(m).localname
        v = int(m.get('val', '100000')) / 100000
        if n == 'lumMod': l = l * v
        elif n == 'lumOff': l = l + v
        elif n == 'tint': l = l * v + (1 - v)
        elif n == 'shade': l = l * v
        elif n == 'satMod': s = min(1, s * v)
    return rgb2hex(*colorsys.hls_to_rgb(hh, max(0, min(1, l)), max(0, min(1, s))))

HL = {'yellow': '#ffff00', 'green': '#00ff00', 'cyan': '#00ffff', 'magenta': '#ff00ff', 'blue': '#0000ff',
      'red': '#ff0000', 'darkBlue': '#000080', 'darkCyan': '#008080', 'darkGreen': '#008000', 'darkMagenta': '#800080',
      'darkRed': '#800000', 'darkYellow': '#808000', 'darkGray': '#808080', 'lightGray': '#c0c0c0', 'black': '#000000'}

SYMBOL_MAP = {'F0A7': '▪', 'F0B7': '•', 'F076': '❖', 'F0D8': '➢', 'F0FC': '✔', 'F0E0': '→',
              'F0E8': '➔', 'F0B2': '≥', 'F0A3': '≤', 'F0B4': '×', 'F0BB': '≈', 'F0AE': '→',
              'F0DE': '⇒', 'F0DB': '⇔', 'F0B0': '°', 'F06C': '●', 'F06E': '■', 'F071': '❖'}

# ---------------------------------------------------------------- document
class Docx:
    def __init__(self, root, sec):
        self.root = root; self.sec = sec
        self.doc = etree.parse(os.path.join(root, 'word/document.xml'))
        rels = etree.parse(os.path.join(root, 'word/_rels/document.xml.rels'))
        self.rels = {r.get('Id'): r.get('Target') for r in rels.getroot()}
        self.styles = {}
        self.defaults_r = {}
        sp = os.path.join(root, 'word/styles.xml')
        if os.path.exists(sp):
            st = etree.parse(sp).getroot()
            dd = st.find(W + 'docDefaults/' + W + 'rPrDefault/' + W + 'rPr')
            if dd is not None: self.defaults_r = self.rprops(dd, {})
            for s in st.findall(W + 'style'):
                sid = s.get(W + 'styleId')
                b = s.find(W + 'basedOn')
                nm = s.find(W + 'name')
                self.styles[sid] = {'type': s.get(W + 'type'), 'based': b.get(W + 'val') if b is not None else None,
                                    'rpr': s.find(W + 'rPr'), 'ppr': s.find(W + 'pPr'), 'name': nm.get(W + 'val') if nm is not None else sid}
        self.theme = {}
        tp = os.path.join(root, 'word/theme/theme1.xml')
        if os.path.exists(tp):
            th = etree.parse(tp).getroot()
            cs = th.find('.//' + A + 'clrScheme')
            if cs is not None:
                for c in cs:
                    n = etree.QName(c).localname
                    x = c[0]
                    v = x.get('val') if etree.QName(x).localname == 'srgbClr' else x.get('lastClr', '000000')
                    self.theme[n] = v
            for a, b in (('tx1', 'dk1'), ('bg1', 'lt1'), ('tx2', 'dk2'), ('bg2', 'lt2')):
                if b in self.theme: self.theme[a] = self.theme[b]
        self.num = {}
        self.abstract = {}
        npth = os.path.join(root, 'word/numbering.xml')
        if os.path.exists(npth):
            nr = etree.parse(npth).getroot()
            for an in nr.findall(W + 'abstractNum'):
                lv = {}
                for l in an.findall(W + 'lvl'):
                    il = int(l.get(W + 'ilvl'))
                    fmt = l.find(W + 'numFmt'); txt = l.find(W + 'lvlText'); stt = l.find(W + 'start')
                    rpr = l.find(W + 'rPr')
                    lv[il] = {'fmt': fmt.get(W + 'val') if fmt is not None else 'decimal',
                              'text': txt.get(W + 'val') if txt is not None else '%1.',
                              'start': int(stt.get(W + 'val')) if stt is not None else 1,
                              'rpr': rpr}
                self.abstract[an.get(W + 'abstractNumId')] = lv
            for n in nr.findall(W + 'num'):
                self.num[n.get(W + 'numId')] = n.find(W + 'abstractNumId').get(W + 'val')
        self.counters = {}
        self.media_out = []
        self.img_count = 0

    def scheme(self, name):
        return self.theme.get(name, '000000')

    # -- colour from a:solidFill etc
    def dml_color(self, el):
        if el is None: return None
        for c in el:
            n = etree.QName(c).localname
            if n == 'srgbClr': return apply_mods(c.get('val'), c)
            if n == 'schemeClr': return apply_mods(self.scheme(c.get('val')), c)
            if n == 'prstClr': return {'white': 'FFFFFF', 'black': '000000'}.get(c.get('val'), '808080')
            if n == 'sysClr': return apply_mods(c.get('lastClr', '000000'), c)
        return None

    # -- run properties
    def rprops(self, rpr, base):
        p = dict(base)
        if rpr is None: return p
        for c in rpr:
            if not isinstance(c.tag, str): continue
            n = etree.QName(c).localname
            v = c.get(W + 'val')
            tog = v is None or v not in ('0', 'false', 'off', 'none')
            if n in ('b', 'bCs', 'i', 'iCs', 'strike', 'vanish', 'caps'): p[n] = tog
            elif n == 'u': p['u'] = v not in (None, 'none')
            elif n == 'color':
                if v and v != 'auto': p['color'] = v
                elif v == 'auto': p.pop('color', None)
            elif n in ('sz', 'szCs'): p[n] = int(v)
            elif n == 'highlight': p['hl'] = v
            elif n == 'shd':
                f = c.get(W + 'fill')
                if f and f != 'auto': p['shd'] = f
            elif n == 'vertAlign': p['va'] = v
            elif n == 'rFonts':
                cs = c.get(W + 'cs') or c.get(W + 'ascii')
                if cs: p['font'] = cs
            elif n == 'rtl': p['rtl'] = tog
            elif n == 'rStyle': p['rStyle'] = v
        return p

    def style_rprops(self, sid, seen=None):
        if not sid or sid not in self.styles: return {}
        seen = seen or set()
        if sid in seen: return {}
        seen.add(sid)
        st = self.styles[sid]
        base = self.style_rprops(st['based'], seen) if st['based'] else {}
        return self.rprops(st['rpr'], base)

    def style_pprops(self, sid, seen=None):
        if not sid or sid not in self.styles: return {}
        seen = seen or set(); seen.add(sid)
        st = self.styles[sid]
        base = self.style_pprops(st['based'], seen) if st['based'] and st['based'] not in seen else {}
        return self.pprops(st['ppr'], base)

    def pprops(self, ppr, base):
        p = dict(base)
        if ppr is None: return p
        jc = ppr.find(W + 'jc')
        if jc is not None: p['jc'] = jc.get(W + 'val')
        shd = ppr.find(W + 'shd')
        if shd is not None and shd.get(W + 'fill') not in (None, 'auto', 'FFFFFF'): p['shd'] = shd.get(W + 'fill')
        if ppr.find(W + 'pBdr') is not None: p['bdr'] = True
        ns = ppr.find(W + 'numPr')
        if ns is not None:
            il = ns.find(W + 'ilvl'); ni = ns.find(W + 'numId')
            if ni is not None and ni.get(W + 'val') != '0':
                p['num'] = (ni.get(W + 'val'), int(il.get(W + 'val')) if il is not None else 0)
        ps = ppr.find(W + 'pStyle')
        if ps is not None: p['style'] = ps.get(W + 'val')
        return p

    # -- numbering label
    def num_label(self, numid, ilvl):
        an = self.num.get(numid)
        if an is None or an not in self.abstract: return None
        lv = self.abstract[an].get(ilvl)
        if not lv: return None
        key = (an,)
        cnt = self.counters.setdefault(key, {})
        cnt[ilvl] = cnt.get(ilvl, lv['start'] - 1) + 1
        for k in list(cnt):
            if k > ilvl: del cnt[k]
        fmt = lv['fmt']
        if fmt == 'bullet':
            t = lv['text']
            if t and ord(t[0]) >= 0xF000: t = SYMBOL_MAP.get('%04X' % ord(t[0]), '•')
            elif t == 'o': t = '◦'
            return t or '•'
        def fmtn(n, f):
            if f in ('decimal', 'decimalZero'): return str(n)
            if f in ('arabicAbjad', 'arabicAlpha'):
                letters = 'ابجدهوزحطیكلمنسعفصقرشتثخذضظغ'
                return letters[(n - 1) % len(letters)]
            if f == 'lowerLetter': return chr(ord('a') + (n - 1) % 26)
            if f == 'upperLetter': return chr(ord('A') + (n - 1) % 26)
            if f == 'lowerRoman': return ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x'][(n - 1) % 10]
            if f == 'hindiNumbers' or f == 'hindiVowels': return ''.join('٠١٢٣٤٥٦٧٨٩'[int(d)] for d in str(n))
            return str(n)
        txt = lv['text']
        for k in range(0, 9):
            if '%%%d' % (k + 1) in txt:
                txt = txt.replace('%%%d' % (k + 1), fmtn(cnt.get(k, 1), self.abstract[an].get(k, lv)['fmt']))
        # Kurdish notes use Kurdish digits in lists
        txt = ''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] if c.isdigit() else c for c in txt)
        return txt

    # ---------------------------------------------------------- images
    def export_image(self, rid, cx, cy, crop=None, recolor=None):
        target = self.rels.get(rid)
        if not target: return None
        path = os.path.normpath(os.path.join(self.root, 'word', target))
        if not os.path.exists(path): return None
        ext = os.path.splitext(path)[1].lower()
        self.img_count += 1
        name = '%s-%02d' % (self.sec, self.img_count)
        try:
            if ext in ('.emf', '.wmf'):
                return None
            im = Image.open(path)
            im.load()
        except Exception as e:
            print('image fail', path, e, file=sys.stderr)
            return None
        if im.mode not in ('RGB', 'RGBA'):
            im = im.convert('RGBA')
        if crop:
            l, t, r, b = crop
            W_, H_ = im.size
            box = (int(W_ * l), int(H_ * t), int(W_ * (1 - r)), int(H_ * (1 - b)))
            if box[2] - box[0] > 4 and box[3] - box[1] > 4:
                im = im.crop(box)
        if recolor:
            im = im.convert('RGBA')
            fr = tuple(int(recolor[i:i + 2], 16) for i in (0, 2, 4))
            px = im.load()
            for y in range(im.size[1]):
                for x in range(im.size[0]):
                    p = px[x, y]
                    if abs(p[0] - fr[0]) < 18 and abs(p[1] - fr[1]) < 18 and abs(p[2] - fr[2]) < 18:
                        px[x, y] = (p[0], p[1], p[2], 0)
        wpx = max(8, round(cx / EMU_PX)); hpx = max(8, round(cy / EMU_PX))
        maxw = 1400
        if im.size[0] > maxw:
            im = im.resize((maxw, round(im.size[1] * maxw / im.size[0])), Image.LANCZOS)
        self.media_out.append((name, im, path))
        return {'name': name, 'w': wpx, 'h': hpx, 'iw': im.size[0], 'ih': im.size[1], 'orig': path}


# ---------------------------------------------------------------- atoms
class Conv:
    def __init__(self, dx):
        self.dx = dx
        self.mctx = omml.Ctx(self.math_color)

    def color_attr(self, hexv):
        l, d = text_pair(hexv)
        return ' class="c" style="--cl:%s;--cd:%s"' % (l, d)

    def math_color(self, rpr):
        if rpr is None: return ''
        c = rpr.find(W + 'color')
        if c is not None and c.get(W + 'val') not in (None, 'auto', '000000', 'FFFFFF', 'FFFF00'):
            return self.color_attr(c.get(W + 'val'))
        return ''

    def math_props(self, om):
        r = om.find('.//' + Mn + 'r')
        if r is None: return {}
        rpr = r.find(W + 'rPr')
        p = self.dx.rprops(rpr, {}) if rpr is not None else {}
        return {k: v for k, v in p.items() if k in ('shd', 'color', 'hl')}

    def run_props(self, r, pbase):
        rpr = r.find(W + 'rPr')
        base = dict(pbase)
        if rpr is not None:
            rs = rpr.find(W + 'rStyle')
            if rs is not None:
                base = {**base, **self.dx.style_rprops(rs.get(W + 'val'))}
        return self.dx.rprops(rpr, base)

    def para(self, p, inherited=None):
        """Convert a w:p into a node dict."""
        dx = self.dx
        ppr = p.find(W + 'pPr')
        pp = self.dx.pprops(ppr, {})
        sty = pp.get('style')
        spp = dx.style_pprops(sty) if sty else {}
        pp = {**spp, **pp}
        pbase = {**dx.defaults_r, **dx.style_rprops(sty or 'Normal')}
        if inherited: pbase.update(inherited)
        atoms = []
        anchors = []
        if 'num' in pp:
            lab = dx.num_label(*pp['num'])
            if lab:
                lv = dx.abstract.get(dx.num.get(pp['num'][0]), {}).get(pp['num'][1], {})
                lprops = dx.rprops(lv.get('rpr'), pbase) if lv else pbase
                atoms.append(('t', lab + ' ', lprops))
        self.walk(p, atoms, anchors, pbase, top=p)
        return {'k': 'p', 'atoms': atoms, 'anchors': anchors, 'pp': pp}

    def walk(self, el, atoms, anchors, pbase, top):
        for c in el:
            if not isinstance(c.tag, str): continue
            tag = c.tag
            if tag == W + 'pPr': continue
            if tag == W + 'r':
                self.run(c, atoms, anchors, pbase)
            elif tag in (W + 'hyperlink', W + 'smartTag', W + 'ins', W + 'sdt', W + 'sdtContent', W + 'fldSimple', W + 'customXml'):
                self.walk(c, atoms, anchors, pbase, top)
            elif tag == Mn + 'oMathPara':
                for om in c.findall(Mn + 'oMath'):
                    atoms.append(('m', omml.omath_to_mathml(om, self.mctx, True), omml.plain(om), True))
            elif tag == Mn + 'oMath':
                atoms.append(('m', omml.omath_to_mathml(c, self.mctx, False), omml.plain(c), False, self.math_props(c)))
            elif tag == W + 'del':
                continue
            elif tag == Q('mc', 'AlternateContent'):
                ch = c.find(Q('mc', 'Choice'))
                self.walk(ch if ch is not None else c.find(Q('mc', 'Fallback')), atoms, anchors, pbase, top)

    def run(self, r, atoms, anchors, pbase):
        props = self.run_props(r, pbase)
        if props.get('vanish'): return
        for c in r:
            if not isinstance(c.tag, str): continue
            tag = c.tag
            if tag == W + 't':
                atoms.append(('t', c.text or '', props))
            elif tag == W + 'tab' or tag == W + 'ptab':
                atoms.append(('t', '  ', props))
            elif tag == W + 'br':
                if c.get(W + 'type') in (None, 'textWrapping'):
                    atoms.append(('br',))
            elif tag == W + 'cr':
                atoms.append(('br',))
            elif tag == W + 'sym':
                ch = c.get(W + 'char', '').upper()
                atoms.append(('t', SYMBOL_MAP.get(ch, ''), props))
            elif tag == W + 'noBreakHyphen':
                atoms.append(('t', '-', props))
            elif tag == W + 'drawing':
                self.drawing(c, atoms, anchors)
            elif tag == W + 'pict':
                self.pict(c, atoms, anchors)
            elif tag == Q('mc', 'AlternateContent'):
                ch = c.find(Q('mc', 'Choice'))
                tgt = ch if ch is not None else c.find(Q('mc', 'Fallback'))
                if tgt is not None:
                    fake = etree.Element(W + 'r')
                    for x in tgt: fake.append(copy.deepcopy(x))
                    self.run(fake, atoms, anchors, props)
            elif tag == Mn + 'oMath':
                atoms.append(('m', omml.omath_to_mathml(c, self.mctx, False), omml.plain(c), False))

    # ------------------------------------------------------ drawings
    def drawing(self, d, atoms, anchors):
        for holder in d:
            if not isinstance(holder.tag, str): continue
            inline = etree.QName(holder).localname == 'inline'
            ext = holder.find(Q('wp', 'extent'))
            cx = int(ext.get('cx')) if ext is not None else 0
            cy = int(ext.get('cy')) if ext is not None else 0
            pos = {'x': 0, 'y': 0, 'behind': holder.get('behindDoc') == '1'}
            ph = holder.find(Q('wp', 'positionH')); pv = holder.find(Q('wp', 'positionV'))
            try:
                if ph is not None and ph.find(Q('wp', 'posOffset')) is not None: pos['x'] = int(ph.find(Q('wp', 'posOffset')).text)
                if pv is not None and pv.find(Q('wp', 'posOffset')) is not None: pos['y'] = int(pv.find(Q('wp', 'posOffset')).text)
                if ph is not None and ph.find(Q('wp', 'align')) is not None: pos['align'] = ph.find(Q('wp', 'align')).text
            except Exception: pass
            wrap = None
            for w in ('wrapNone', 'wrapSquare', 'wrapTight', 'wrapTopAndBottom', 'wrapThrough'):
                if holder.find(Q('wp', w)) is not None: wrap = w
            docpr = holder.find(Q('wp', 'docPr'))
            dname = docpr.get('name', '') if docpr is not None else ''
            gd = holder.find('.//' + A + 'graphicData')
            if gd is None: continue
            node = self.graphic(gd, cx, cy, dname)
            if node is None: continue
            node['pos'] = pos; node['wrap'] = wrap; node['inline'] = inline
            if inline and node['k'] == 'img':
                atoms.append(('img', node))
            else:
                anchors.append(node)

    def graphic(self, gd, cx, cy, dname):
        uri = gd.get('uri', '')
        pic = gd.find(Q('pic', 'pic'))
        if pic is not None:
            return self.picture(pic, cx, cy)
        wsp = gd.find(Q('wps', 'wsp'))
        if wsp is not None:
            return self.shape(wsp, cx, cy, dname)
        grp = gd.find(Q('wpg', 'wgp'))
        if grp is not None:
            return self.group(grp, cx, cy)
        if 'diagram' in uri:
            return {'k': 'diagram', 'cx': cx, 'cy': cy}
        return None

    def picture(self, pic, cx, cy):
        blip = pic.find('.//' + A + 'blip')
        if blip is None: return None
        rid = blip.get(Q('r', 'embed'))
        crop = None
        sr = pic.find('.//' + A + 'srcRect')
        if sr is not None:
            vals = [int(sr.get(k, '0')) / 100000 for k in ('l', 't', 'r', 'b')]
            if any(vals): crop = vals
        recolor = None
        cc = blip.find(A + 'clrChange')
        if cc is not None:
            fr = cc.find(A + 'clrFrom')
            if fr is not None and len(fr):
                recolor = fr[0].get('val')
        info = self.dx.export_image(rid, cx, cy, crop, recolor)
        if not info: return None
        return {'k': 'img', 'img': info}

    def shape(self, wsp, cx, cy, dname):
        sppr = wsp.find(Q('wps', 'spPr'))
        geom = sppr.find(A + 'prstGeom') if sppr is not None else None
        prst = geom.get('prst') if geom is not None else ('custom' if sppr is not None and sppr.find(A + 'custGeom') is not None else 'rect')
        fill = None; line = None
        style = wsp.find(Q('wps', 'style'))
        if sppr is not None:
            if sppr.find(A + 'noFill') is not None: fill = 'none'
            sf = sppr.find(A + 'solidFill')
            if sf is not None: fill = self.dx.dml_color(sf)
            gf = sppr.find(A + 'gradFill')
            if gf is not None:
                gs = gf.find('.//' + A + 'gs')
                if gs is not None: fill = self.dx.dml_color(gs)
            ln = sppr.find(A + 'ln')
            if ln is not None:
                if ln.find(A + 'noFill') is not None: line = 'none'
                lsf = ln.find(A + 'solidFill')
                if lsf is not None: line = self.dx.dml_color(lsf)
        if style is not None:
            if fill is None:
                fr = style.find(A + 'fillRef')
                if fr is not None and fr.get('idx') not in ('0', None): fill = self.dx.dml_color(fr)
            if line is None:
                lr = style.find(A + 'lnRef')
                if lr is not None and lr.get('idx') not in ('0', None): line = self.dx.dml_color(lr)
        txbx = wsp.find(Q('wps', 'txbx'))
        kids = []
        if txbx is not None:
            tc = txbx.find(W + 'txbxContent')
            if tc is not None:
                kids = self.blocks(tc)
        if prst in ('line', 'straightConnector1', 'bentConnector3') and not kids:
            arrow = False
            if sppr is not None:
                ln = sppr.find(A + 'ln')
                if ln is not None and (ln.find(A + 'headEnd') is not None or ln.find(A + 'tailEnd') is not None):
                    he = ln.find(A + 'headEnd'); te = ln.find(A + 'tailEnd')
                    arrow = any(x is not None and x.get('type') not in (None, 'none') for x in (he, te))
            return {'k': 'line', 'cx': cx, 'cy': cy, 'color': line, 'arrow': arrow}
        if not kids:
            return {'k': 'shape', 'prst': prst, 'fill': fill, 'line': line, 'cx': cx, 'cy': cy}
        return {'k': 'box', 'prst': prst, 'fill': None if fill == 'none' else fill, 'line': None if line == 'none' else line,
                'kids': kids, 'cx': cx, 'cy': cy, 'name': dname}

    def group(self, grp, cx, cy):
        kids = []
        for c in grp.iter():
            if c.tag == Q('pic', 'pic'):
                n = self.picture(c, *self.ext_of(c, cx, cy))
                if n: kids.append(n)
            elif c.tag == Q('wps', 'wsp'):
                n = self.shape(c, *self.ext_of(c, cx, cy), '')
                if n and n['k'] in ('box',): kids.append(n)
        if not kids: return None
        return {'k': 'group', 'kids': kids, 'cx': cx, 'cy': cy}

    def ext_of(self, el, cx, cy):
        x = el.find('.//' + A + 'xfrm/' + A + 'ext')
        if x is not None: return int(x.get('cx')), int(x.get('cy'))
        return cx, cy

    def pict(self, pict, atoms, anchors):
        # legacy VML: images or textboxes
        for sh in pict.iter(Q('v', 'shape')):
            im = sh.find(Q('v', 'imagedata'))
            if im is not None:
                rid = im.get(Q('r', 'id'))
                info = self.dx.export_image(rid, 914400, 914400)
                if info: anchors.append({'k': 'img', 'img': info, 'pos': {'x': 0, 'y': 0}, 'wrap': None, 'inline': False})
            tb = sh.find(Q('v', 'textbox'))
            if tb is not None:
                tc = tb.find('.//' + W + 'txbxContent')
                if tc is not None:
                    anchors.append({'k': 'box', 'prst': 'rect', 'fill': None, 'line': None, 'kids': self.blocks(tc), 'cx': 0, 'cy': 0,
                                    'pos': {'x': 0, 'y': 0}, 'wrap': None, 'inline': False, 'name': ''})

    # ------------------------------------------------------ tables
    def table(self, tbl):
        rows = []
        vmerge = {}
        for tr in tbl.findall(W + 'tr'):
            row = []
            col = 0
            for tc in tr.findall(W + 'tc'):
                tcpr = tc.find(W + 'tcPr')
                span = 1; vm = None; shd = None
                if tcpr is not None:
                    gs = tcpr.find(W + 'gridSpan')
                    if gs is not None: span = int(gs.get(W + 'val'))
                    v = tcpr.find(W + 'vMerge')
                    if v is not None: vm = v.get(W + 'val') or 'continue'
                    s = tcpr.find(W + 'shd')
                    if s is not None and s.get(W + 'fill') not in (None, 'auto', 'FFFFFF'): shd = s.get(W + 'fill')
                cell = {'span': span, 'rows': 1, 'shd': shd, 'kids': self.blocks(tc), 'skip': False}
                if vm == 'restart':
                    vmerge[col] = cell
                elif vm == 'continue' and col in vmerge:
                    vmerge[col]['rows'] += 1
                    cell['skip'] = True
                    vmerge[col]['kids'] += cell['kids']
                else:
                    vmerge.pop(col, None)
                row.append(cell)
                col += span
            rows.append(row)
        return {'k': 'tbl', 'rows': rows}

    # ------------------------------------------------------ block container
    def blocks(self, container):
        out = []
        for el in container:
            if not isinstance(el.tag, str): continue
            if el.tag == W + 'p':
                out.append(self.para(el))
            elif el.tag == W + 'tbl':
                out.append(self.table(el))
            elif el.tag in (W + 'sdt',):
                c = el.find(W + 'sdtContent')
                if c is not None: out += self.blocks(c)
            elif el.tag == Q('mc', 'AlternateContent'):
                ch = el.find(Q('mc', 'Choice'))
                if ch is not None: out += self.blocks(ch)
        return out


# ================================================================ post-processing
MARK_Q = re.compile(r'^\s*(پ\s*/|پرسیار\s*/)')
STOP = re.compile(r'^\s*(پ\s*/|پرسیار|نموونە|نمونە|ڕاهێنان|راهێنان|بەندی|پێداچوونەوە|پێداچونەوە|تێبینی|[١٢٣٤٥٦٧٨٩0-9]{1,2}\s*[-.)/]|[اآأبپتجچحخدڕرزسشعفقکگلمنهوێی]\s*[-.)/]|هـ\s*[-.)/]|[a-eA-E]\s*[-.)])')
ANS = re.compile(r'(شیکار\s*[/:]|وەڵام\s*[/:]|وه‌ڵام\s*[/:]|(?<![؀-ۿ])و\s*/)')
SENT_END = set('.؟?!:؛;')


def ptext(n):
    return ''.join(a[1] if a[0] == 't' else (a[2] if a[0] == 'm' else '') for a in n['atoms'])


def is_empty(n):
    if n['k'] != 'p': return False
    if n['anchors']: return False
    for a in n['atoms']:
        if a[0] == 't' and a[1].strip(): return False
        if a[0] in ('m', 'img'): return False
    return True


def math_ratio(n):
    tl = 0; ml = 0
    for a in n['atoms']:
        if a[0] == 't': tl += len(a[1].strip())
        elif a[0] == 'm': ml += max(1, len(a[2]))
    return ml / max(1, tl + ml)


def dom_color(n):
    from collections import Counter
    c = Counter()
    for a in n['atoms']:
        if a[0] == 't' and a[1].strip():
            c[a[2].get('color', '000000').upper()] += len(a[1].strip())
    return c.most_common(1)[0][0] if c else None


def has_display(n):
    return any(a[0] == 'm' and a[3] for a in n['atoms'])


def split_atoms(atoms, idx, off):
    a = atoms[idx]
    left = atoms[:idx] + ([('t', a[1][:off], a[2])] if off > 0 else [])
    right = [('t', a[1][off:], a[2])] + atoms[idx + 1:]
    return left, right


def find_marker(atoms, rx, start_text=False):
    """Find regex in the text atoms; returns (atom index, char offset, match) on the first match."""
    for i, a in enumerate(atoms):
        if a[0] != 't': continue
        m = rx.search(a[1])
        if m: return i, m.start(), m
    return None



def joined(atoms):
    """Concatenate text atoms (math/img -> U+FFFC) and keep a map back to atoms."""
    buf = []; idx = []
    for i, a in enumerate(atoms):
        if a[0] == 't':
            for k, ch in enumerate(a[1]):
                buf.append(ch); idx.append((i, k))
        elif a[0] in ('m', 'img'):
            buf.append('\ufffc'); idx.append((i, -1))
    return ''.join(buf), idx


def cut(atoms, start, end):
    """Split atoms at global text offsets [start, end) of joined(); returns (left, right) without the middle."""
    txt, idx = joined(atoms)
    def pos(g):
        if g >= len(idx): return (len(atoms), 0)
        return idx[g]
    si, so = pos(start); ei, eo = pos(end)
    left = list(atoms[:si])
    if si < len(atoms) and so > 0:
        a = atoms[si]; left.append(('t', a[1][:so], a[2]))
    right = []
    if ei < len(atoms):
        a = atoms[ei]
        if a[0] == 't' and eo >= 0:
            if a[1][eo:]: right.append(('t', a[1][eo:], a[2]))
            right += atoms[ei + 1:]
        else:
            right += atoms[ei:]
    return left, right

def node_text_all(n):
    if n['k'] == 'p': return ptext(n)
    if n['k'] in ('box',): return ' '.join(node_text_all(k) for k in n['kids'])
    if n['k'] == 'tbl': return ' '.join(node_text_all(k) for r in n['rows'] for c in r for k in c['kids'])
    if n['k'] == 'group': return ' '.join(node_text_all(k) for k in n['kids'])
    return ''


def flatten(nodes):
    """Lift anchored drawings out of paragraphs so they become siblings (box/img/etc)."""
    out = []
    for n in nodes:
        if n['k'] == 'p':
            anchors = n['anchors']
            n['anchors'] = []
            # order anchors: solution boxes first, then by vertical, then right-to-left
            def key(a):
                t = node_text_all(a) if a['k'] in ('box', 'group') else ''
                sol = 0 if re.search(r'شیکار', t) else 1
                return (sol, a.get('pos', {}).get('y', 0) // 200000, -a.get('pos', {}).get('x', 0))
            anchors.sort(key=key)
            for a in anchors:
                if a['k'] == 'box': a['kids'] = flatten(a['kids'])
                if a['k'] == 'group':
                    for k in a['kids']:
                        if k['k'] == 'box': k['kids'] = flatten(k['kids'])
            imgs_float = [a for a in anchors if a['k'] == 'img']
            others = [a for a in anchors if a['k'] != 'img']
            # floating images go before their paragraph so text wraps around them
            out += imgs_float
            parts = [[]]
            for a in n['atoms']:
                if a[0] == 'br': parts.append([])
                else: parts[-1].append(a)
            for k, pa in enumerate(parts):
                if k == 0: out.append({**n, 'atoms': pa})
                else: out.append({**n, 'atoms': pa, 'pp': {kk: v for kk, v in n['pp'].items() if kk != 'num'}, 'brk': True})
            out += others
        elif n['k'] == 'tbl':
            for r in n['rows']:
                for c in r: c['kids'] = flatten(c['kids'])
            out.append(n)
        else:
            out.append(n)
    return out


def merge_lines(nodes):
    """Join manually-wrapped continuation lines into one paragraph."""
    out = []
    for n in nodes:
        if n['k'] == 'box': n['kids'] = merge_lines(n['kids'])
        if (out and n['k'] == 'p' and out[-1]['k'] == 'p'):
            prev = out[-1]
            pt = ptext(prev).rstrip(); nt = ptext(n).strip()
            if (pt and nt and not has_display(prev) and not has_display(n) and 'num' not in n['pp']
                    and pt[-1] not in SENT_END and not STOP.match(nt) and not ANS.match(nt)
                    and not prev.get('h') and len(pt) > 25 and not any(a[0] == 'img' for a in n['atoms'])
                    and n['pp'].get('jc') != 'center' and prev['pp'].get('jc') != 'center'
                    and math_ratio(n) < 0.6 and math_ratio(prev) < 0.6):
                prev['atoms'] = prev['atoms'] + [('t', ' ', {})] + n['atoms']
                continue
        out.append(n)
    return out


def drop_empty(nodes):
    out = []
    for n in nodes:
        if n['k'] == 'p' and is_empty(n): continue
        if n['k'] == 'shape': continue
        if n['k'] == 'line':
            if n['cx'] > 4 * max(n['cy'], 1) and not n.get('arrow'):
                if out and out[-1]['k'] == 'hr': continue
                out.append({'k': 'hr'})
            continue
        if n['k'] == 'box':
            n['kids'] = drop_empty(n['kids'])
            if not n['kids']: continue
        out.append(n)
    while out and out[-1]['k'] == 'hr': out.pop()
    return out


def classify_headings(nodes, base_sz=28):
    for n in nodes:
        if n['k'] != 'p': continue
        t = ptext(n).strip()
        if not t or len(t) > 80: continue
        if has_display(n) or n['atoms'] and n['atoms'][0][0] == 'img': continue
        if ANS.search(t) or MARK_Q.match(t): continue
        szs = [a[2].get('szCs', a[2].get('sz', base_sz)) for a in n['atoms'] if a[0] == 't' and a[1].strip()]
        bold = [a[2].get('bCs', a[2].get('b', False)) for a in n['atoms'] if a[0] == 't' and a[1].strip()]
        fonts = [a[2].get('font', '') for a in n['atoms'] if a[0] == 't' and a[1].strip()]
        avg = sum(szs) / max(1, len(szs))
        if re.match(r'^\s*بەندی', t) and len(t) < 70:
            n['h'] = 1
        elif re.match(r'^\s*(پێداچوونەوەی|پێداچونەوەی)', t):
            n['h'] = 2
        elif t[-1] not in '.؟?!،,:' and not STOP.match(t) and (avg >= base_sz + 3 or any('TV' in f or 'Banoka' in f for f in fonts)
                                                              or (n['pp'].get('jc') == 'center' and avg >= base_sz and all(bold) and len(t) < 50)):
            n['h'] = 2
        elif re.match(r'^\s*(نموونەی|نموونە|نمونەی|ڕاهێنانی|ڕاهێنان)\s*[\(\d١٢٣٤٥٦٧٨٩〔]', t) or re.match(r'^\s*(نموونەی|ڕاهێنانی)\s', t):
            n['h'] = 3
    return nodes


def solution_cont(n, kind, color):
    if n['k'] in ('box', 'group', 'img'): return True
    if n['k'] == 'hr': return False
    if n['k'] == 'tbl': return False
    if n['k'] != 'p': return False
    if n.get('h'): return False
    t = ptext(n).strip()
    if not t: return True
    if MARK_Q.match(t): return False
    if kind == 'sol':
        if t.startswith('∴') or t.startswith('⟹') or re.match(r'^\s*(کەواتە|لەبەرئەوە|بۆیە)', t): return True
        first = next((a for a in n['atoms'] if a[0] == 'm' or (a[0] == 't' and a[1].strip())), None)
        if first is not None and first[0] == 'm' and not STOP.match(t) and not MARK_Q.match(t): return True
        if math_ratio(n) >= 0.5: return True
        if STOP.match(t): return False
        if ANS.match(t): return False
        return dom_color(n) == color and math_ratio(n) > 0.15
    else:
        if STOP.match(t) and not re.match(r'^\s*[١٢٣٤٥٦٧٨٩0-9]{1,2}\s*[-.)]', t): return False
        if re.match(r'^\s*(تێبینی|نموونە|ڕاهێنان)', t): return False
        if ANS.match(t): return False
        dc = dom_color(n)
        return dc == color or (dc is None and math_ratio(n) > 0.3)


def group_solutions(nodes):
    """Wrap answers/solutions into collapsible 'sol' nodes."""
    out = []
    cur = None  # open solution container
    pend_q = False  # a پ/ question ended with ؟ and has no explicit answer yet
    i = 0
    while i < len(nodes):
        n = nodes[i]
        if n['k'] == 'box': n['kids'] = group_solutions(n['kids'])
        if cur is not None:
            ok = solution_cont(n, cur['kind'], cur['color'])
            if ok and n['k'] == 'img':
                j = i + 1
                while j < len(nodes) and nodes[j]['k'] == 'img': j += 1
                if j >= len(nodes) or not solution_cont(nodes[j], cur['kind'], cur['color']) or cur['kind'] == 'ans':
                    ok = False
            if ok:
                cur['kids'].append(n); i += 1; continue
            cur = None
        if n['k'] == 'box':
            t = node_text_all(n)
            if re.search(r'شیکار\s*[/:]', t):
                cur = {'k': 'sol', 'kind': 'sol', 'label': 'شیکار', 'kids': [n], 'color': None}
                strip_marker(n)
                out.append(cur); i += 1; continue
        if n['k'] == 'p':
            res = split_answer(n)
            if res:
                before, label, kind, after = res
                if before is not None: out.append(before)
                cur = {'k': 'sol', 'kind': kind, 'label': label, 'kids': [], 'color': None}
                if after is not None:
                    cur['color'] = dom_color(after)
                    # an answer paragraph may itself contain the next پ/ question
                    jt, _ = joined(after['atoms'])
                    q2m = re.search(r'(?<![\u0600-\u06FF])پ\s*/', jt)
                    if q2m and jt[:q2m.start()].strip():
                        l, r = cut(after['atoms'], q2m.start(), q2m.start())
                        cur['kids'].append({**after, 'atoms': l})
                        out.append(cur); cur = None
                        rest = {**after, 'atoms': r}
                        nodes = nodes[:i + 1] + [rest] + nodes[i + 1:]
                        i += 1; continue
                    cur['kids'].append(after)
                else:
                    # answer is in following paragraphs
                    for j in range(i + 1, min(i + 4, len(nodes))):
                        if nodes[j]['k'] == 'p' and ptext(nodes[j]).strip():
                            cur['color'] = dom_color(nodes[j]); break
                out.append(cur); i += 1; continue
        if n['k'] == 'p' and not n.get('h'):
            t = ptext(n).strip()
            if t and t[-1] in '؟?' and (STOP.match(t) or MARK_Q.match(t)) and not re.match(r'^\s*(نموونە|ڕاهێنان|تێبینی|بەندی)', t):
                qc = dom_color(n)
                j = i + 1
                while j < len(nodes) and nodes[j]['k'] == 'p' and is_empty(nodes[j]): j += 1
                if j < len(nodes) and nodes[j]['k'] == 'p' and not nodes[j].get('h'):
                    nt = ptext(nodes[j]).strip()
                    nc = dom_color(nodes[j])
                    if nt and nc != qc and not ANS.match(nt) and not MARK_Q.match(nt) and not (nt[-1] in '؟?' and nc == qc):
                        out.append(n)
                        cur = {'k': 'sol', 'kind': 'ans', 'label': 'وەڵام', 'kids': [], 'color': nc}
                        out.append(cur); i += 1; continue
        out.append(n); i += 1
    # drop empty solutions -> keep label text visible
    res = []
    for n in out:
        if n['k'] == 'sol' and not any(not is_empty(k) for k in n['kids']):
            continue
        res.append(n)
    return res


def strip_marker(box):
    for k in box['kids']:
        if k['k'] == 'p':
            f = find_marker(k['atoms'], re.compile(r'شیکار\s*[/:]'))
            if f:
                i, off, m = f
                a = k['atoms'][i]
                k['atoms'][i] = ('t', a[1][:off] + a[1][m.end():], a[2])
                return True
        if k['k'] == 'box' and strip_marker(k): return True
    return False


def split_answer(n):
    atoms = n['atoms']
    t = ptext(n)
    txt, idx = joined(atoms)
    m = ANS.search(txt)
    if m:
        label_raw = m.group(1)
        kind = 'sol' if 'شیکار' in label_raw else 'ans'
        label = 'شیکار' if kind == 'sol' else 'وەڵام'
        l, _ = cut(atoms, m.start(), m.start())
        _, r = cut(atoms, m.end(), m.end())
        rest_text = ''.join(a[1] if a[0] == 't' else 'x' for a in r if a[0] in ('t', 'm', 'img'))
        if re.fullmatch(r'[\s.…ـ_\-]*', rest_text) and not any(a[0] in ('m', 'img') for a in r):
            if kind == 'ans':
                return None  # fill-in blank, not an answer
        before = {**n, 'atoms': l} if ptext({'atoms': l}).strip() or any(a[0] in ('m', 'img') for a in l) else None
        after = {**n, 'atoms': r, 'pp': {k: v for k, v in n['pp'].items() if k != 'num'}}
        if not ptext(after).strip() and not any(a[0] in ('m', 'img') for a in r):
            after = None
        return before, label, kind, after
    # پ/ question without explicit answer marker: answer follows the question mark
    if MARK_Q.match(t):
        mm = re.search(r'[؟?]', txt)
        if mm:
            l, r = cut(atoms, mm.end(), mm.end())
            rest = ''.join(x[1] if x[0] == 't' else 'x' for x in r)
            if rest.strip() and not MARK_Q.match(rest):
                return {**n, 'atoms': l}, 'وەڵام', 'ans', {**n, 'atoms': r}
            return {**n, 'atoms': l}, 'وەڵام', 'ans', None
    return None


# ================================================================ HTML rendering
def css_props(p, base_sz=28, dark=False):
    cls = []; style = []
    col = p.get('color')
    if col and col.upper() not in ('000000',):
        l, d = text_pair(col)
        if dark and lum('#' + col.strip('#')) > 0.4: l = d = '#' + col.strip('#').lower()
        cls.append('c'); style.append('--cl:%s;--cd:%s' % (l, d))
    return cls, style


def esc_text(s):
    s = escape(s, quote=False)
    s = re.sub(r' {3,}', '\ue000', s)
    s = s.replace('\u2003\u2003', '\ue000')
    s = re.sub(r'([A-Za-z][A-Za-z0-9.,°/²³⁻\-+=]*|[0-9][0-9.,]*[A-Za-z°%]*)', r'<span class="lt">\1</span>', s)
    return s.replace('\ue000', '<span class="gap"></span>')


def atoms_html(atoms, base_sz=28, dark=False):
    html = []
    # trim leading spaces
    first = True
    for a in atoms:
        if a[0] == 't':
            text = a[1]
            if first:
                text = text.lstrip()
                if not text: continue
            first = False
            p = a[2]
            inner = esc_text(text)
            if p.get('va') == 'superscript': inner = '<sup>%s</sup>' % inner
            elif p.get('va') == 'subscript': inner = '<sub>%s</sub>' % inner
            if p.get('bCs') or p.get('b'): inner = '<b>%s</b>' % inner
            if p.get('u'): inner = '<u>%s</u>' % inner
            cls, style = css_props(p, dark=dark)
            sz = p.get('szCs', p.get('sz', base_sz))
            if abs(sz - base_sz) >= 4:
                style.append('font-size:%.2fem' % max(0.8, min(1.9, sz / base_sz)))
            if p.get('shd') and p['shd'].upper() not in ('FFFFFF', 'AUTO'):
                l, d = fill_pair(p['shd'])
                tl, td = text_pair(p.get('color', 'FFFFFF') if p.get('color') else ('FFFFFF' if lum(p['shd']) < 0.3 else '000000'))
                if p.get('color', '').upper() in ('FFFFFF', 'FFFF00'):
                    tl = td = '#' + p['color'].lower()
                cls = ['bdg']; style = [s for s in style if not s.startswith('--cl')] + ['--bl:%s;--bd:%s;--tl:%s;--td:%s' % (l, d, tl, td)]
            if p.get('hl'):
                inner = '<mark class="hl hl-%s">%s</mark>' % (p['hl'], inner)
            if cls or style:
                inner = '<span%s%s>%s</span>' % (' class="%s"' % ' '.join(cls) if cls else '', ' style="%s"' % ';'.join(style) if style else '', inner)
            html.append(inner)
        elif a[0] == 'm':
            first = False
            mp = a[4] if len(a) > 4 else {}
            if mp.get('shd') and mp['shd'].upper() not in ('FFFFFF', 'AUTO'):
                l, d = fill_pair(mp['shd'])
                col = mp.get('color', 'FFFFFF' if lum(mp['shd']) < 0.3 else '000000')
                tl, td = text_pair(col) if col.upper() not in ('FFFFFF', 'FFFF00') else ('#' + col.lower(), '#' + col.lower())
                html.append('<span class="bdg" style="--bl:%s;--bd:%s;--tl:%s;--td:%s">%s</span>' % (l, d, tl, td, a[1]))
            elif mp.get('hl'):
                html.append('<mark class="hl hl-%s">%s</mark>' % (mp['hl'], a[1]))
            else:
                html.append(a[1])
        elif a[0] == 'br':
            html.append('<br>')
        elif a[0] == 'img':
            first = False
            html.append(img_html(a[1], inline=True))
    out = ''.join(html)
    # merge adjacent identical spans
    for _ in range(3):
        out = re.sub(r'(<span (class="[^"]*" )?style="[^"]*">)([^<]*(?:<(?!/?span)[^<]*)*)</span>\1', r'\1\3', out)
    return out.strip()


def img_html(node, inline=False):
    im = node['img']
    return '<img data-m="%s" width="%d" height="%d" alt="">' % (im['name'], im['w'], im['h'])


class Out:
    def __init__(self, sec):
        self.sec = sec; self.n = 0; self.toc = []
    def nid(self):
        self.n += 1
        return '%s-%04d' % (self.sec, self.n)


def emit(nodes, o, depth=0, dark=False):
    res = []
    for n in nodes:
        k = n['k']
        if k == 'p':
            h = atoms_html(n['atoms'], dark=dark)
            if not h: continue
            b = {'id': o.nid(), 't': 'p', 'h': h}
            jc = n['pp'].get('jc')
            if jc == 'center': b['a'] = 'c'
            elif jc in ('both', 'distribute'): b['a'] = 'j'
            if has_display(n) and math_ratio(n) > 0.85: b['t'] = 'eq'
            if n['pp'].get('shd'):
                b['bg'] = fill_pair(n['pp']['shd'])
            if n.get('h'):
                b['t'] = 'h'; b['lv'] = n['h']
                if depth == 0:
                    o.toc.append({'id': b['id'], 'lv': n['h'], 'tx': re.sub(r'\s+', ' ', ptext(n)).strip().replace('〔', '').replace('〕', '')})
            res.append(b)
        elif k == 'img':
            im = n['img']
            b = {'id': o.nid(), 't': 'img', 'm': im['name'], 'w': im['w'], 'hh': im['h']}
            if not n.get('inline') and im['w'] < 420: b['f'] = 1  # float beside text
            res.append(b)
        elif k == 'box':
            dk = bool(n.get('fill')) and n['fill'] != 'none' and lum('#' + n['fill'].strip('#')) < 0.35
            kids = emit(n['kids'], o, depth + 1, dark=dk)
            if not kids: continue
            b = {'id': o.nid(), 't': 'box', 'kids': kids, 'shape': n.get('prst')}
            if n.get('fill'):
                b['bg'] = fill_pair(n['fill'])
                if lum('#' + n['fill'].strip('#')) < 0.3: b['ink'] = 1
            if n.get('line'): b['bd'] = text_pair(n['line'])
            res.append(b)
        elif k == 'group':
            kids = emit(n['kids'], o, depth + 1)
            if kids: res.append({'id': o.nid(), 't': 'grp', 'kids': kids})
        elif k == 'tbl':
            rows = []
            for r in n['rows']:
                rr = []
                for c in r:
                    if c['skip']: continue
                    dk = bool(c['shd']) and lum('#' + c['shd'].strip('#')) < 0.35
                    cell = {'kids': emit(c['kids'], o, depth + 1, dark=dk)}
                    if c['span'] > 1: cell['cs'] = c['span']
                    if c['rows'] > 1: cell['rs'] = c['rows']
                    if c['shd']: cell['bg'] = fill_pair(c['shd'])
                    rr.append(cell)
                rows.append(rr)
            res.append({'id': o.nid(), 't': 'tbl', 'rows': rows})
        elif k == 'sol':
            kids = emit(n['kids'], o, depth + 1)
            if kids: res.append({'id': o.nid(), 't': 'sol', 'kind': n['kind'], 'label': n['label'], 'kids': kids})
        elif k == 'hr':
            res.append({'id': o.nid(), 't': 'hr'})
        elif k == 'diagram':
            res.append({'id': o.nid(), 't': 'diagram'})
    return res


def convert(root, sec, outdir):
    dx = Docx(root, sec)
    cv = Conv(dx)
    body = dx.doc.getroot().find(W + 'body')
    nodes = cv.blocks(body)
    nodes = flatten(nodes)
    nodes = drop_empty(nodes)
    nodes = classify_headings(nodes)
    nodes = merge_lines(nodes)
    nodes = group_solutions(nodes)
    o = Out(sec)
    blocks = emit(nodes, o)
    # media
    os.makedirs(outdir, exist_ok=True)
    media = {}
    for name, im, orig in dx.media_out:
        fn = os.path.join(outdir, name + '.webp')
        if im.mode == 'RGBA' and im.getextrema()[3][0] == 255:
            im = im.convert('RGB')
        im.save(fn, 'WEBP', quality=84, method=6)
        media[name] = {'orig': orig, 'w': im.size[0], 'h': im.size[1]}
    return {'blocks': blocks, 'toc': o.toc, 'media': media}


if __name__ == '__main__':
    root, sec, outdir, outjson = sys.argv[1:5]
    res = convert(root, sec, outdir)
    json.dump(res, open(outjson, 'w', encoding='utf8'), ensure_ascii=False)
    print(sec, 'blocks', len(res['blocks']), 'toc', len(res['toc']), 'media', len(res['media']))
