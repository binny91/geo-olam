import asyncio, subprocess
from playwright.async_api import async_playwright
APPS = [('roni', '/workspace/roni-gifted-app/app', 18801, 'a.rgeo', None), ('yael', '/workspace/yael-app/site', 18802, '#geo-link', None)]
VPS = [(1180, 820), (820, 1180), (390, 844)]
async def main():
    procs = [subprocess.Popen(['python3', '-m', 'http.server', str(pt)], cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for _, d, pt, _, _ in APPS]
    await asyncio.sleep(1)
    try:
        async with async_playwright() as p:
            for eng in ('chromium', 'webkit'):
                b = await getattr(p, eng).launch()
                for name, d, pt, sel, _ in APPS:
                    for vw, vh in VPS:
                        pg = await b.new_page(viewport={'width': vw, 'height': vh}); errs = []
                        pg.on('pageerror', lambda e: errs.append(str(e)))
                        await pg.goto(f'http://localhost:{pt}/'); await pg.wait_for_timeout(900)
                        # yael: get past splash if any
                        if name == 'yael' and not await pg.locator(sel).count():
                            for s in ['[data-a=start]', 'button']:
                                if await pg.locator(s).count(): await pg.locator(s).first.click(force=True); break
                            await pg.wait_for_timeout(700)
                        n = await pg.locator(sel).count(); href = await pg.locator(sel).first.get_attribute('href') if n else None
                        vis = await pg.locator(sel).first.is_visible() if n else False
                        if name == 'roni' and n: await pg.locator(sel).first.scroll_into_view_if_needed()
                        tiles = await pg.locator('.rcard').count() if name == 'roni' else -1
                        await pg.screenshot(path=f'/workspace/geo-app/shots/home_{name}_{eng}_{vw}.png')
                        print(eng, name, vw, 'found', n, 'visible', vis, 'tiles', tiles, href, 'errors', errs[:2])
                        await pg.close()
                await b.close()
    finally:
        for pr in procs: pr.terminate()
asyncio.run(main())
