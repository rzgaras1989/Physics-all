"""grade 11: some answer boxes stop right after the givens row (the colour of the next line changed in the Word file), so the working that follows
stayed outside the box and was visible without pressing the button.  An answer box that holds nothing but the givens line(s) takes the lines that
follow it: equations, figures and paragraphs that contain formulas, up to the next heading, box, table, question number («3–», «٤.») or text line."""
import re
Q = re.compile(r'^[\s\u200f]*([0-9٠-٩]+)\s*[–\-.]')
def _txt(h): return re.sub(r'<[^>]+>', '', h or '').strip()
def _given(x):
    h = x.get('h', '')
    return x.get('t') == 'p' and 'class="bdg"' in h and ('f2dbdb' in h.lower() or 'e5b8b7' in h.lower())
STOP = {'h', 'sol', 'tbl', 'box', 'hr', 'grp', 'note'}
def _ok(n):
    t = n.get('t')
    if t in STOP or n.get('lv'): return False
    if t in ('eq', 'seq', 'anim', 'svg', 'img'): return True
    if t == 'p':
        s = _txt(n.get('h'))
        if not s: return True
        if Q.match(s) or s.endswith('؟') or 'پ/' in s or s.startswith('•'): return False
        return '<math' in n.get('h', '')
    return False

def apply(blocks):
    def walk(arr):
        for b in arr:
            if b.get('kids'): b['kids'] = walk(b['kids'])
        out = []; i = 0
        while i < len(arr):
            b = arr[i]; out.append(b); i += 1
            if b.get('t') == 'sol' and b.get('kind') == 'ans' and b.get('kids') and len(b['kids']) <= 3 and all(_given(k) for k in b['kids']):
                while i < len(arr) and _ok(arr[i]):
                    b['kids'].append(arr[i]); i += 1
        return out
    return walk(list(blocks))
