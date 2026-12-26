"""quick page-count measure: python3 measure.py <grade> [extra.css]  -- renders every part's content pdf (parallel) with extra css injected"""
import sys, asyncio, os
from playwright.async_api import async_playwright
from pypdf import PdfReader
HERE = os.path.dirname(os.path.abspath(__file__))
grade = sys.argv[1]; css = open(sys.argv[2]).read() if len(sys.argv) > 2 else ''
secs = [f'k{i}' for i in range(1, 9)] if grade == '11' else [f's{i}' for i in range(1, 8)]
async def one(br, sid, sem):
    async with sem:
        pg = await br.new_page(viewport={'width': 760, 'height': 1000})
        await pg.goto(f'http://localhost:8765/export/print.html?sec={sid}&grade={grade}')
        await pg.wait_for_function('window.READY===1', timeout=240000)
        if css: await pg.add_style_tag(content=css)
        await pg.wait_for_timeout(300)
        f = f'{HERE}/out/_m_{grade}_{sid}.pdf'
        await pg.pdf(path=f, format='A4', print_background=True, prefer_css_page_size=True)
        await pg.close()
        return sid, len(PdfReader(f).pages)
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        sem = asyncio.Semaphore(3)
        res = await asyncio.gather(*[one(br, s, sem) for s in secs])
        print(' '.join(f'{s}:{n}' for s, n in res), 'TOTAL', sum(n for _, n in res))
        await br.close()
asyncio.run(main())
