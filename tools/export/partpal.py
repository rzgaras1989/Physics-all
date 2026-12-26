"""one light colour family per part (بەش): every part of a booklet has its own frame / heading colour, the layout is identical.
part(grade, sid) -> dict(a, b, soft, soft2, ink)   (CSS '#rrggbb' strings)"""
FAM = {
    'blue':   ('#2a74b8', '#4aa3df', '#e3f1fb', '#f4f9fe', '#1d5f9a'),
    'green':  ('#1f8a5b', '#3dbb85', '#def4e9', '#f3fbf7', '#1f8a5b'),
    'purple': ('#7a4fc4', '#a07ee0', '#ece4fa', '#f8f5fd', '#6a3fb2'),
    'orange': ('#d9731a', '#f2994a', '#fdebd9', '#fff7ef', '#b85c10'),
    'rose':   ('#c2417c', '#e777a8', '#fbe3ee', '#fef5f9', '#a8336a'),
    'teal':   ('#138f93', '#34c0c4', '#d8f3f4', '#f1fbfb', '#0f7a7e'),
    'indigo': ('#3f4fc0', '#6f7fe0', '#e2e5fa', '#f5f6fd', '#3342a8'),
    'coral':  ('#d1493f', '#ef7a70', '#fbe1de', '#fef5f4', '#b53a31'),
}
ORDER = {
    '10': ['blue', 'teal', 'purple', 'orange', 'rose', 'green', 'indigo'],                   # s1 .. s7
    '11': ['green', 'blue', 'purple', 'rose', 'orange', 'teal', 'indigo', 'coral'],          # k1 .. k8
}

def part(grade, sid):
    i = int(sid[1:]) - 1
    names = ORDER[grade]
    a, b, soft, soft2, ink = FAM[names[i % len(names)]]
    return dict(a=a, b=b, soft=soft, soft2=soft2, ink=ink, name=names[i % len(names)])

def hexs(p):
    """(accent text, accent line, soft) without '#', for Word"""
    return (p['a'][1:].upper(), p['b'][1:].upper(), p['soft'][1:].upper())
