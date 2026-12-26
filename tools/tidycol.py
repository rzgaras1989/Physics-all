"""colours of the old Word file that look bad in the app: yellow text (used on dark Word backgrounds) becomes white, khaki / yellow backgrounds become a soft blue.
   the pink 'given' colours (#f2dbdb, #e5b8b7) are NOT touched (render.js uses them to find the givens)."""
import re
YT = re.compile(r'(--(?:cl|cd|tl|td)):#ffff00', re.I)
BLUE = {'#c4bc96': ('#d3e0f6', '#24355a'), '#ddd9c3': ('#d3e0f6', '#24355a'), '#eeece1': ('#e4ecfa', '#1d2a48'), '#fff8c6': ('#e4ecfa', '#1d2a48'),
        '#fdf6dc': ('#e4ecfa', '#1d2a48'), '#ffff00': ('#d3e0f6', '#24355a'), '#d9b300': ('#4a66c8', '#7f9aea'), '#b8860b': ('#4a66c8', '#7f9aea')}
BD = re.compile(r'(--bl):(#[0-9a-fA-F]{6});(--bd):(#[0-9a-fA-F]{6})')

EMPTY = re.compile(r'<span class="bdg" style="[^"]*--bl:(#[0-9a-fA-F]{6})[^"]*">(?:\s|&nbsp;|\u00a0|\u200c|\u200f|<b>|</b>|<i>|</i>)*</span>')
GIVEN = ('#f2dbdb', '#e5b8b7')

def _h(s):
    s = YT.sub(r'\1:#ffffff', s)
    # a badge with nothing in it but spaces is drawn as an empty coloured pill: it is dropped (the pink 'given' ones are separators and stay)
    s = EMPTY.sub(lambda m: m.group(0) if m.group(1).lower() in GIVEN else ' ', s)
    def rep(m):
        k = m.group(2).lower()
        if k in BLUE: return f'--bl:{BLUE[k][0]};--bd:{BLUE[k][1]}'
        return m.group(0)
    return BD.sub(rep, s)

def apply(blocks):
    def walk(arr):
        for b in arr:
            if isinstance(b.get('h'), str): b['h'] = _h(b['h'])
            for k in ('bg', 'bd'):
                v = b.get(k)
                if isinstance(v, list) and v and str(v[0]).lower() in BLUE: b[k] = list(BLUE[str(v[0]).lower()])
                elif isinstance(v, str) and v.lower() in BLUE: b[k] = BLUE[v.lower()][0]
            if b.get('kids'): walk(b['kids'])
            for r in b.get('rows') or []:
                for c in r:
                    if isinstance(c.get('h'), str): c['h'] = _h(c['h'])
                    if isinstance(c.get('bg'), list) and c['bg'] and str(c['bg'][0]).lower() in BLUE: c['bg'] = list(BLUE[str(c['bg'][0]).lower()])
                    walk(c.get('kids') or [])
    walk(blocks); return blocks
