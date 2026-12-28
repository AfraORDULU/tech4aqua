import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); await pg.emulate_media(media='print')
        for t in (sys.argv[1:] or 'abcde'):
            await pg.goto(f'file:///tmp/pv/poster_{t}.html'); await pg.wait_for_timeout(500)
            r=await pg.evaluate('''()=>{const f=document.querySelector('.foot').getBoundingClientRect().top;
              const out=[];document.querySelectorAll('.card').forEach(c=>{const kids=[...c.children];const cb=c.getBoundingClientRect();const mb=Math.max(...kids.map(k=>k.getBoundingClientRect().bottom));out.push([c.querySelector('h2').textContent,Math.round(cb.bottom),Math.round(mb),Math.round(cb.bottom-mb)])});return {f,out}}''')
            print(t,r)
        await b.close()
asyncio.run(main())
