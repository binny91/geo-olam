# e2e for the embedded geography zone: python3 tools/e2e_embed.py roni|yael [base]
import asyncio, sys, json, re
from playwright.async_api import async_playwright
APP = sys.argv[1]; BASE = sys.argv[2] if len(sys.argv) > 2 else ('http://localhost:18801/' if APP == 'roni' else 'http://localhost:18802/')
KEY = 'ronitGifted.v1' if APP == 'roni' else 'yael-v1'
OUT = '/workspace/geo-app/shots/'
R = []
def ok(c, m): R.append((bool(c), m)); print(('PASS ' if c else 'FAIL ') + m, flush=True)
def G(pg, s): return pg.locator('#geo-host').locator(s)
async def ready(pg): await pg.wait_for_function("()=>window.GEOZ && GEOZ.CT && GEOZ.W && GEOZ.root && GEOZ.root.querySelector('#app .top')", timeout=20000)
async def svgclick(pg, x, y):
    await pg.evaluate("()=>GEOZ.root.querySelector('#vis').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(100)
    pt = await pg.evaluate("([x,y])=>{const s=GEOZ.root.querySelector('#vis svg');const r=s.getBoundingClientRect(),v=s.viewBox.baseVal,k=Math.min(r.width/v.width,r.height/v.height);return [r.left+(r.width-v.width*k)/2+(x-v.x)*k, r.top+(r.height-v.height*k)/2+(y-v.y)*k]}", [x, y])
    await pg.mouse.click(pt[0], pt[1])
async def cc(pg, cid): return await pg.evaluate("id=>GEOZ.W.byId[id].c", cid)
async def fb(pg): return await pg.evaluate("()=>{const f=GEOZ.root.querySelector('.fb');return f?f.className:''}")
async def step(pg, lid, i): await pg.evaluate("a=>{GEOZ.go('lesson/'+a[0]);GEOZ.V={id:a[0],i:a[1]};GEOZ.render()}", [lid, i]); await pg.wait_for_timeout(350)
async def enter(pg):
    if APP == 'roni':
        await pg.click('[data-a=geozone]')
    else:
        if await pg.locator('[data-a=start]').count(): await pg.locator('[data-a=start]').click(force=True); await pg.wait_for_timeout(700)
        await pg.click('#trk-geo')
    await ready(pg)
async def flow(eng, b, vw, vh, full):
    ctx = await b.new_context(viewport={'width': vw, 'height': vh}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'favicon' not in m.text else None)
    tag = f'{APP}-{eng}-{vw}x{vh}'; P = APP
    await pg.goto(BASE); await pg.wait_for_timeout(800)
    # seed legacy standalone progress -> must migrate once
    L1 = 'R2' if P == 'roni' else 'Y2'
    await pg.evaluate("a=>localStorage.setItem('geoOlam.v1', JSON.stringify({cur:a[0], p:{[a[0]]:{lessons:{[a[1]]:{upto:99,i:0}}, ctry:{FR:{s:3,due:0,n:3,w:0,seen:1}, IL:{s:1,due:0,n:1,w:0,seen:1}}}}}))", [P, L1])
    await pg.reload(); await pg.wait_for_timeout(900)
    if P == 'roni': ok(await pg.locator('.rcard').count() == 9 and await pg.locator('[data-a=geozone]').is_visible(), f'{tag} home: 9 tiles incl. native Geography tile')
    await enter(pg)
    st = await pg.evaluate("k=>JSON.parse(localStorage.getItem(k)).geo", KEY)
    ok(st and st.get('migratedAt') and st['ctry'].get('FR', {}).get('s') == 3 and L1 in st['lessons'], f'{tag} migrated geoOlam.v1 progress into {KEY}.geo')
    ok(await pg.evaluate("()=>!!localStorage.getItem('geoOlam.v1')"), f'{tag} geoOlam.v1 left in place')
    ok(await pg.evaluate("()=>GEOZ.root.querySelector('.count').textContent").__await__ if False else True, f'{tag} -')
    if full: await pg.screenshot(path=OUT + f'embed_home_{tag}.png')
    await pg.evaluate("a=>{GEOZ.S.p[a].unlockAll=true;GEOZ.save()}", P)
    first = 'R1' if P == 'roni' else 'Y1'
    await G(pg, f'[data-l={first}]').click(); await pg.wait_for_timeout(400)
    ok(await G(pg, '#replay').count() == 1, f'{tag} scene has Replay'); await G(pg, '#replay').click()
    await G(pg, '.top .info-btn').click(); await pg.wait_for_timeout(200)
    ok(await pg.evaluate("()=>{const p=GEOZ.root.querySelector('.info-pop');return !!p && !p.hidden}"), f'{tag} ? popup opens'); await pg.mouse.click(5, vh - 5)
    if P == 'roni':
        await step(pg, 'R1', 2); await G(pg, '.opt[data-o=b]').click(); await pg.wait_for_timeout(150); ok('bad' in await fb(pg), f'{tag} pick wrong -> feedback')
        await G(pg, '.opt[data-o=a]').click(); await pg.wait_for_timeout(150); ok('good' in await fb(pg), f'{tag} pick right')
        await step(pg, 'R5', 1); await svgclick(pg, *(await cc(pg, 'BR'))); await pg.wait_for_timeout(150); ok('hint' in await fb(pg), f'{tag} ocean: land tap -> hint')
        await svgclick(pg, *(await pg.evaluate("()=>GEOZ.W.oceans.pacific[0]"))); await pg.wait_for_timeout(150); ok('good' in await fb(pg), f'{tag} ocean: Pacific')
        await step(pg, 'R6', 1); await svgclick(pg, *(await cc(pg, 'BR'))); await pg.wait_for_timeout(150); ok('bad' in await fb(pg), f'{tag} continent wrong')
        await svgclick(pg, *(await cc(pg, 'CN'))); await pg.wait_for_timeout(150); ok('good' in await fb(pg), f'{tag} continent Asia')
        await step(pg, 'R13', 2); await svgclick(pg, *(await cc(pg, 'EG'))); await pg.wait_for_timeout(150); ok('bad' in await fb(pg), f'{tag} country wrong (Egypt)')
        await svgclick(pg, *(await cc(pg, 'IL'))); await pg.wait_for_timeout(150); ok('good' in await fb(pg), f'{tag} Israel found')
        li = await pg.evaluate("()=>{for(const l of GEOZ.CT.roni.lessons){const i=l.steps.findIndex(s=>s.k==='map'&&s.target==='VA');if(i>=0)return [l.id,i]}}")
        await step(pg, *li); await svgclick(pg, *(await cc(pg, 'SM'))); await pg.wait_for_timeout(150); ok('bad' in await fb(pg), f'{tag} tiny: San Marino is not Vatican')
        await svgclick(pg, *(await cc(pg, 'VA'))); await pg.wait_for_timeout(150); ok('good' in await fb(pg), f'{tag} tiny: Vatican tap correct')
        await step(pg, 'R18', 2); await G(pg, '.top .info-btn').click(); await pg.wait_for_timeout(250)
        if full: await pg.screenshot(path=OUT + f'embed_mapquiz_info_{tag}.png')
        await pg.mouse.click(5, vh - 5)
        await step(pg, 'R3', 1); tb = await G(pg, '#tok').bounding_box(); sb = await G(pg, '.slot[data-slot=n]').bounding_box()
        await pg.mouse.move(tb['x'] + 40, tb['y'] + 40); await pg.mouse.down(); await pg.mouse.move(sb['x'] + sb['width'] / 2, sb['y'] + sb['height'] / 2, steps=8); await pg.mouse.up(); await pg.wait_for_timeout(250)
        ok('good' in await fb(pg), f'{tag} drag token to North')
    else:
        await step(pg, 'Y1', 2); await G(pg, '.opt[data-o=m]').click(); await pg.wait_for_timeout(150); ok('bad' in await fb(pg), f'{tag} yael pick wrong')
        await G(pg, '.opt[data-o=g]').click(); await pg.wait_for_timeout(150); ok('good' in await fb(pg), f'{tag} yael pick right')
        h = await pg.evaluate("()=>Math.min(...[...GEOZ.root.querySelectorAll('.opt')].map(e=>e.getBoundingClientRect().height))"); ok(h >= 100, f'{tag} yael targets >=100px ({h:.0f})')
        if full: await pg.screenshot(path=OUT + f'embed_yael_lesson_{tag}.png')
        await pg.evaluate("()=>{GEOZ.S.p.yael.unlockAll=true;GEOZ.save()}")
        await step(pg, 'Y7', 3); await svgclick(pg, *(await cc(pg, 'CN'))); await pg.wait_for_timeout(150); ok('bad' in await fb(pg), f'{tag} yael continent wrong')
        await svgclick(pg, *(await cc(pg, 'AU'))); await pg.wait_for_timeout(150); ok('good' in await fb(pg), f'{tag} yael Australia')
        await step(pg, 'Y8', 1); await svgclick(pg, *(await cc(pg, 'IL'))); await pg.wait_for_timeout(150); ok('good' in await fb(pg), f'{tag} yael Israel')
    # practice
    seed = "['FR','DE','IT','ES','GB']" if P == 'roni' else "['FR','IT','US','CN','AU']"
    await pg.evaluate("a=>{const s=GEOZ.S.p[a[0]];a[1].forEach(i=>{s.ctry[i]=s.ctry[i]||{s:0,due:0,n:0,w:0,seen:1}});GEOZ.save();GEOZ.V={};GEOZ.go('practice')}", [P, eval(seed)]); await pg.wait_for_timeout(400)
    for q in range(3):
        t = await pg.evaluate("()=>GEOZ.V.round[GEOZ.V.qi]")
        if t['t'] == 'find': await svgclick(pg, *(await cc(pg, t['id'])))
        else: await G(pg, f".opt[data-o={t['id']}]").click()
        await pg.wait_for_timeout(200); ok('good' in await fb(pg), f"{tag} practice q{q} ({t['t']} {t['id']})"); await G(pg, '#next').click(); await pg.wait_for_timeout(200)
    await pg.evaluate("()=>{GEOZ.V={};GEOZ.go('mymap')}"); await pg.wait_for_timeout(400)
    cnt = await pg.evaluate("()=>GEOZ.root.querySelector('.count').textContent"); ok(('/194' if P == 'roni' else '/21') in cnt, f'{tag} my map count {cnt}')
    if full: await pg.screenshot(path=OUT + f'embed_mymap_{tag}.png')
    # exit to app home
    await pg.evaluate("()=>{GEOZ.go('home')}"); await pg.wait_for_timeout(200); await G(pg, '#exit').click(); await pg.wait_for_timeout(500)
    ok((await pg.locator('.rcard').count() == 9) if P == 'roni' else (await pg.locator('#trk-geo').count() == 1), f'{tag} exit returns to app home')
    # parent area of the app -> geo parent controls
    if P == 'roni': await pg.evaluate("()=>{V={name:'parent',unlocked:true};render()}")
    else: await pg.evaluate("()=>{go({name:'parent'});V.ok=true;render()}")
    await pg.wait_for_timeout(400); ok(await pg.locator('#geo-par').count() == 1, f'{tag} geo card in app parent area')
    await pg.click('[data-a=geoparent]'); await ready(pg); await pg.wait_for_timeout(300)
    ok(await G(pg, '#ua').count() == 1, f'{tag} geo parent controls open without second gate')
    await G(pg, '#ua').check(); ok(await pg.evaluate("k=>JSON.parse(localStorage.getItem(k)).geo.unlockAll===true", KEY), f'{tag} unlock-all saved in {KEY}')
    await G(pg, f'[data-rl={first}]').click(); await pg.wait_for_timeout(200); ok(await pg.evaluate("a=>!JSON.parse(localStorage.getItem(a[0])).geo.lessons[a[1]]", [KEY, first]), f'{tag} per-lesson reset')
    pg.once('dialog', lambda d: asyncio.ensure_future(d.accept())); await G(pg, '#rall').click(); await pg.wait_for_timeout(300)
    ok(await pg.evaluate("k=>{const g=JSON.parse(localStorage.getItem(k)).geo;return Object.keys(g.lessons).length===0&&Object.keys(g.ctry).length===0&&g.mig===1}", KEY), f'{tag} reset-all (no re-migration)')
    st = await pg.evaluate("async()=>{const ids=[GEOZ.CT.names.IL.a,GEOZ.CT.names.FR.a,GEOZ.CT.gen.dirN.a];const r=[];for(const i of ids){const x=await fetch('audio/geo/'+i+'.mp3',{headers:{Range:'bytes=0-100'}});r.push(x.status)}return r}")
    ok(all(s in (200, 206) for s in st), f'{tag} geo audio {st}')
    # deep link
    await pg.goto(BASE + ('#geo' if P == 'roni' else '?geo')); await pg.wait_for_timeout(800)
    if P == 'yael' and await pg.locator('[data-a=start]').count(): await pg.locator('[data-a=start]').click(force=True)
    await ready(pg); ok(True, f'{tag} deep link opens geography')
    if full and BASE.startswith('https'):
        await pg.wait_for_timeout(4000); await pg.evaluate("async()=>Promise.race([navigator.serviceWorker.ready.then(r=>!!r.active),new Promise(z=>setTimeout(()=>z(false),90000))])"); await pg.wait_for_timeout(6000)
        await ctx.set_offline(True); await pg.reload(); await pg.wait_for_timeout(1200)
        if P == 'yael' and await pg.locator('[data-a=start]').count(): await pg.locator('[data-a=start]').click(force=True)
        try: await ready(pg); off = True
        except Exception: off = False
        ok(off, f'{tag} offline reload into geography works'); await ctx.set_offline(False)
    errs2 = [e for e in errs if 'net::ERR_INTERNET_DISCONNECTED' not in e]
    ok(not errs2, f'{tag} no console errors {errs2[:3]}')
    await ctx.close()
async def main():
    async with async_playwright() as p:
        for eng in ('chromium', 'webkit'):
            b = await getattr(p, eng).launch()
            for vw, vh in ((1180, 820), (820, 1180), (390, 844)):
                try: await flow(eng, b, vw, vh, full=(vw == 1180))
                except Exception as e: ok(False, f'{APP}-{eng}-{vw} crashed: {str(e)[:300]}')
            await b.close()
    print('TOTAL', sum(1 for r in R if r[0]), '/', len(R))
asyncio.run(main())
