import asyncio, json, sys
from playwright.async_api import async_playwright
BASE = 'http://localhost:18791/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1180, 'height': 820})
        errs = []; pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(BASE); await pg.wait_for_timeout(1200); await pg.screenshot(path='/workspace/geo-app/shots/picker.png')
        await pg.click('.prof.r'); await pg.wait_for_timeout(800); await pg.screenshot(path='/workspace/geo-app/shots/home_roni.png')
        await pg.evaluate("()=>{S.p.roni.unlockAll=true;save()}")
        for lid in ['R1','R3','R5','R6','R7','R11','R12','R13','R14','R40']:
            await pg.goto(BASE + '#lesson/' + lid); await pg.reload(); await pg.wait_for_timeout(700)
            await pg.screenshot(path=f'/workspace/geo-app/shots/{lid}_0.png')
        print('errors', errs[:10])
        await b.close()
asyncio.run(main())
