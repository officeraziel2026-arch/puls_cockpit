import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
async def main():
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p);pg=await c.new_page();await pg.goto(URL);await pg.wait_for_timeout(1500)
        print('errs',e);print(await pg.evaluate("({ob:!document.getElementById('ob').hidden,st:document.getElementById('stat').textContent,scr:location.hash,h:document.getElementById('obS').innerText.slice(0,200)})"))
        await pg.screenshot(path=OUT+'first.png');await b.close()
asyncio.run(main())
