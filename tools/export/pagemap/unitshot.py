import sys; sys.path.insert(0, "/home/claude/export")
import json, asyncio
from playwright.async_api import async_playwright
import partpal
grade, sid, pgn = sys.argv[1], sys.argv[2], int(sys.argv[3])
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 760, 'height': 1000})
        P = partpal.part(grade, sid)
        await pg.goto(f'http://localhost:8765/export/print.html?sec={sid}&grade={grade}&z=1.0&pa={P["a"][1:]}&pb={P["b"][1:]}&ps={P["soft"][1:]}')
        await pg.wait_for_function('window.READY===1', timeout=240000)
        idx = await pg.evaluate('(n)=>window.UNITS.findIndex(u=>u.pg===n)', pgn)
        await pg.evaluate('(i)=>{const w=document.querySelectorAll(".pgu")[i]; w.style.zoom=1;}', idx)
        el = (await pg.query_selector_all('.pgu'))[idx]
        await el.screenshot(path=f'/tmp/ref/unit_{grade}_{sid}_{pgn}.png')
        info = await pg.evaluate('''(i)=>{const w=document.querySelectorAll(".pgu")[i]; return [...w.children].map(c=>[c.className.slice(0,40), Math.round(c.getBoundingClientRect().height)])}''', idx)
        print(info)
        await br.close()
asyncio.run(main())
