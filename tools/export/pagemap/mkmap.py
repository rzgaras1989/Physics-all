import sys, json, collections
from refine import refine
g = sys.argv[1]
blocks, ref = refine(g)
# a part's title box goes with the page of the lesson heading that follows it
for i, b in enumerate(blocks):
    if i + 1 < len(blocks) and b['sid'] == blocks[i + 1]['sid'] and b['t'] == 'box' and b['k'] == 0:
        b['pg'] = blocks[i + 1]['pg'] if blocks[i + 1]['pg'] > b['pg'] else b['pg']
# monotone
last = 0
for b in blocks:
    if b['pg'] < last: b['pg'] = last
    last = b['pg']
starts = []
seen = set()
for b in blocks:
    if b['pg'] not in seen:
        seen.add(b['pg']); starts.append({'id': b['id'], 'sid': b['sid'], 'pg': b['pg']})
cnt = collections.Counter(b['pg'] for b in blocks)
print(g, 'units', len(starts), 'ref pages', len(ref), 'pages w/o unit', [p['n'] for p in ref if cnt[p['n']] == 0])
json.dump({'grade': g, 'starts': starts, 'pages': {b['id']: b['pg'] for b in blocks}}, open(f'pm{g}.json', 'w'), ensure_ascii=False)
