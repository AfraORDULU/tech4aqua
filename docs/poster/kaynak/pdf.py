import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page()
        await pg.goto('file:///tmp/pv/poster.html'); await pg.wait_for_timeout(800)
        await pg.pdf(path='/tmp/pv/poster.pdf',width='500mm',height='700mm',print_background=True,margin={'top':'0','bottom':'0','left':'0','right':'0'})
        await b.close()
asyncio.run(main())
