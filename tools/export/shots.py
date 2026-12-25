"""screenshots of every figure block (svg / anim / img / grp of figures) for the Word export -> pics/<id>.png"""
import asyncio, json, sys, os
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
grade = sys.argv[1]; secs = sys.argv[2:] or [f's{i}' for i in range(1, 8)]
def figs(blocks, out):
    for b in blocks:
        t = b['t']
        if t in ('svg', 'anim', 'img'): out.append(b['id'])
        elif t == 'grp':
            if any(k['t'] == 'box' for k in b['kids']): figs(b['kids'], out)
            else: out.append(b['id'])
        else:
            if b.get('kids'): figs(b['kids'], out)
            for r in b.get('rows', []) or []:
                for c in r: figs(c.get('kids', []), out)
    return out
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for sid in secs:
            d = json.load(open(f'{HERE}/data/{"g11_" if grade == "11" else ""}{sid}.json'))
            ids = figs(d['blocks'], [])
            ctx = await br.new_context(viewport={'width': 760, 'height': 1000}, device_scale_factor=2.5)
            pg = await ctx.new_page()
            await pg.goto(f'http://localhost:8765/export/print.html?sec={sid}&grade={grade}')
            await pg.wait_for_function('window.READY===1', timeout=240000)
            await pg.add_style_tag(content='body,#doc{background:#fff!important}')
            n = 0
            for i in ids:
                loc = pg.locator(f'[data-id="{i}"]').first
                if await loc.count() == 0: print('missing', i); continue
                await loc.scroll_into_view_if_needed()
                await loc.screenshot(path=f'{HERE}/pics/{i}.png', omit_background=False)
                n += 1
            print(sid, n, 'figures')
            await ctx.close()
        await br.close()
asyncio.run(main())
