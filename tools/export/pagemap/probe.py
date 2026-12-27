import sys; sys.path.insert(0, "/home/claude/export")
import sys, json, asyncio
from playwright.async_api import async_playwright
import partpal
grade, sid = sys.argv[1], sys.argv[2]
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 760, 'height': 1000})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        P = partpal.part(grade, sid)
        await pg.goto(f'http://localhost:8765/export/print.html?sec={sid}&grade={grade}&z=1.0&pa={P["a"][1:]}&pb={P["b"][1:]}&ps={P["soft"][1:]}')
        await pg.wait_for_function('window.READY===1', timeout=240000)
        U = await pg.evaluate('window.UNITS')
        out = f'/tmp/ref/_c_{grade}_{sid}.pdf'
        await pg.pdf(path=out, format='A4', print_background=True, prefer_css_page_size=True)
        json.dump(U, open(f'/tmp/ref/units_{grade}_{sid}.json', 'w'))
        print(errs[:3])
        zs = [u['z'] for u in U]
        print(len(U), 'units; min z', min(zs), 'z<.8:', [(u['pg'], u['z']) for u in U if u['z'] < .8], 'notok', [u['pg'] for u in U if not u['ok']])
        await br.close()
asyncio.run(main())
