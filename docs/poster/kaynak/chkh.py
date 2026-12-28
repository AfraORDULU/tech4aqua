import asyncio, sys
from playwright.async_api import async_playwright
async def main(n):
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); await pg.emulate_media(media='print')
        await pg.goto(f'file:///tmp/pv/{n}.html'); await pg.wait_for_timeout(600)
        r=await pg.evaluate('''()=>[...document.querySelectorAll('.card,.sec')].map(c=>{const cb=c.getBoundingClientRect();
          const mb=Math.max(...[...c.children].map(k=>k.getBoundingClientRect().bottom));
          return [c.querySelector('h2').textContent, Math.round(cb.bottom*.75), Math.round((cb.bottom-mb)*.75)]})''')
        print(n, r)
        await b.close()
asyncio.run(main(sys.argv[1]))
