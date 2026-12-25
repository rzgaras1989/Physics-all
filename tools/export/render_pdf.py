import sys, asyncio, json
from playwright.async_api import async_playwright
sec, grade, out = sys.argv[1], sys.argv[2], sys.argv[3]
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 760, 'height': 1000})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto(f'http://localhost:8765/export/print.html?sec={sec}&grade={grade}')
        await pg.wait_for_function('window.READY===1', timeout=120000)
        await pg.pdf(path=out, format='A4', print_background=True, prefer_css_page_size=True)
        print('errs', errs[:5])
        await br.close()
asyncio.run(main())
