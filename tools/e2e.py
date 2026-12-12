# e2e for עולם: python3 tools/e2e.py [base]
import asyncio, sys, json
from playwright.async_api import async_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:18791/'
OUT = '/workspace/geo-app/shots/'
R = []
def ok(c, m): R.append((bool(c), m)); print(('PASS ' if c else 'FAIL ') + m)
async def svgclick(pg, x, y):
    await pg.evaluate("()=>document.querySelector('#vis').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(100)
    pt = await pg.evaluate("([x,y])=>{const s=document.querySelector('#vis svg');const r=s.getBoundingClientRect(),v=s.viewBox.baseVal,k=Math.min(r.width/v.width,r.height/v.height);return [r.left+(r.width-v.width*k)/2+(x-v.x)*k, r.top+(r.height-v.height*k)/2+(y-v.y)*k]}", [x, y])
    await pg.mouse.click(pt[0], pt[1])
async def ccenter(pg, cid):
    return await pg.evaluate("id=>{const c=W.byId[id];return c.c}", cid)
async def ready(pg): await pg.wait_for_function("()=>{try{return !!CT && !!W.byId}catch(e){return false}}", timeout=15000)
async def fb(pg): return (await pg.locator('.fb').first.get_attribute('class')) if await pg.locator('.fb').count() else ''
async def flow(eng, b, vw, vh, full):
    ctx = await b.new_context(viewport={'width': vw, 'height': vh}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'favicon' not in m.text else None)
    tag = f'{eng}-{vw}x{vh}'
    await pg.goto(BASE); await ready(pg); await pg.wait_for_timeout(1500)
    ok(await pg.locator('.prof').count() == 2, f'{tag} profile picker shows 2 profiles')
    if full: await pg.screenshot(path=OUT + f'picker_{tag}.png')
    await pg.click('.prof.r'); await pg.wait_for_timeout(500)
    ok('שלום רוני' in await pg.inner_text('h1'), f'{tag} roni home')
    await pg.click('[data-l=R1]'); await pg.wait_for_timeout(500)
    ok(await pg.locator('#replay').count() == 1, f'{tag} scene has Replay'); await pg.click('#replay'); await pg.wait_for_timeout(200)
    await pg.click('.info-btn'); await pg.wait_for_timeout(200); ok(await pg.locator('.info-pop:not([hidden])').count() == 1, f'{tag} ? popup opens on tap'); await pg.mouse.click(5, vh - 5)
    await pg.click('#next'); await pg.wait_for_timeout(200); await pg.click('#next'); await pg.wait_for_timeout(300)
    # pick step: wrong then right
    await pg.click('.opt[data-o=b]'); await pg.wait_for_timeout(200); ok('bad' in await fb(pg) and await pg.locator('#next[disabled]').count() == 1, f'{tag} pick wrong -> feedback, next locked')
    await pg.click('.opt[data-o=a]'); await pg.wait_for_timeout(200); ok('good' in await fb(pg) and await pg.locator('#next:not([disabled])').count() == 1, f'{tag} pick right -> next unlocked')
    await pg.click('#next'); await pg.wait_for_timeout(200); await pg.click('#next'); await pg.wait_for_timeout(300)
    ok(await pg.evaluate("()=>S.p.roni.lessons.R1.upto")==4, f'{tag} R1 completed')
    await pg.evaluate("()=>{S.p.roni.unlockAll=true;save()}")
    # ocean map: R5 step 1
    await pg.goto(BASE + '#lesson/R5'); await ready(pg); await pg.evaluate("()=>{history.replaceState(null,'','#lesson/R5');V={id:'R5',i:1};render()}"); await pg.wait_for_timeout(400)
    c = await ccenter(pg, 'BR'); await svgclick(pg, *c); await pg.wait_for_timeout(200); ok('hint' in await fb(pg) or 'bad' in await fb(pg), f'{tag} ocean: tap on land -> hint')
    p = await pg.evaluate("()=>W.oceans.pacific[0]"); await svgclick(pg, *p); await pg.wait_for_timeout(200); ok('good' in await fb(pg), f'{tag} ocean: Pacific tap correct')
    # continent: R6 step 1 asia
    await pg.evaluate("()=>{history.replaceState(null,'','#lesson/R6');V={id:'R6',i:1};render()}"); await pg.wait_for_timeout(300)
    await svgclick(pg, *(await ccenter(pg, 'BR'))); await pg.wait_for_timeout(200); ok('bad' in await fb(pg), f'{tag} continent wrong (S. America)')
    await svgclick(pg, *(await ccenter(pg, 'CN'))); await pg.wait_for_timeout(200); ok('good' in await fb(pg), f'{tag} continent right (Asia via China)')
    # country find: R13 IL step (index 2)
    await pg.evaluate("()=>{history.replaceState(null,'','#lesson/R13');V={id:'R13',i:2};render()}"); await pg.wait_for_timeout(300)
    await svgclick(pg, *(await ccenter(pg, 'EG'))); await pg.wait_for_timeout(200); t = await pg.inner_text('.fb'); ok('מצרים' in t.replace('\u05b0','') or 'bad' in await fb(pg), f'{tag} country wrong -> names tapped country + direction')
    await svgclick(pg, *(await ccenter(pg, 'IL'))); await pg.wait_for_timeout(200); ok('good' in await fb(pg), f'{tag} Israel found')
    if full: await pg.screenshot(path=OUT + f'roni_map_{tag}.png')
    # tiny country: find a lesson step whose target is VA
    li = await pg.evaluate("()=>{for(const l of CT.roni.lessons){const i=l.steps.findIndex(s=>s.k==='map'&&s.target==='VA');if(i>=0)return [l.id,i]}}")
    await pg.evaluate("a=>{history.replaceState(null,'','#lesson/'+a[0]);V={id:a[0],i:a[1]};render()}", li); await pg.wait_for_timeout(400)
    hitid = await pg.evaluate("()=>{const c=document.querySelector('#vis .tinyc[data-c=VA]');const r=c.getBoundingClientRect();return [r.width, document.elementFromPoint(r.left+r.width/2,r.top+r.height/2).dataset.c]}")
    ok(hitid[0] >= 24 and hitid[1] == 'VA', f'{tag} Vatican tiny hit area {hitid[0]:.0f}px -> {hitid[1]}')
    await svgclick(pg, *(await ccenter(pg, 'VA'))); await pg.wait_for_timeout(200); ok('good' in await fb(pg), f'{tag} Vatican tap correct')
    # open ? on map quiz (screenshot)
    await pg.evaluate("()=>{history.replaceState(null,'','#lesson/R18');V={id:'R18',i:2};render()}"); await pg.wait_for_timeout(400); await pg.click('.top .info-btn'); await pg.wait_for_timeout(300)
    if full: await pg.screenshot(path=OUT + f'roni_mapquiz_info_{tag}.png')
    await pg.mouse.click(5, vh - 5)
    # place step: compass R3 step1 via slot tap
    await pg.evaluate("()=>{history.replaceState(null,'','#lesson/R3');V={id:'R3',i:1};render()}"); await pg.wait_for_timeout(300)
    await pg.click('.slot[data-slot=s]', force=True); await pg.wait_for_timeout(200); ok('bad' in await fb(pg), f'{tag} place wrong slot')
    # drag token to north
    tb = await pg.locator('#tok').bounding_box(); sb = await pg.locator('.slot[data-slot=n]').bounding_box()
    await pg.mouse.move(tb['x'] + 40, tb['y'] + 40); await pg.mouse.down(); await pg.mouse.move(sb['x'] + sb['width'] / 2, sb['y'] + sb['height'] / 2, steps=8); await pg.mouse.up(); await pg.wait_for_timeout(300)
    ok('good' in await fb(pg), f'{tag} drag token to North')
    # practice
    await pg.evaluate("()=>{['FR','DE','IT','ES','GB'].forEach(i=>{S.p.roni.ctry[i]=S.p.roni.ctry[i]||{s:0,due:0,n:0,w:0,seen:1}});save();V={};}"); await pg.goto(BASE + '#practice'); await ready(pg); await pg.wait_for_timeout(500)
    ok(await pg.locator('.prog').count() == 1, f'{tag} practice round started')
    for q in range(3):
        t = await pg.evaluate("()=>V.round[V.qi]")
        if t['t'] == 'find': await svgclick(pg, *(await ccenter(pg, t['id'])))
        else: await pg.click(f".opt[data-o={t['id']}]")
        await pg.wait_for_timeout(200); ok('good' in await fb(pg), f"{tag} practice q{q} ({t['t']} {t['id']})"); await pg.click('#next'); await pg.wait_for_timeout(250)
    await pg.goto(BASE + '#mymap'); await ready(pg); await pg.wait_for_timeout(500); cnt = await pg.inner_text('.count'); ok('/194' in cnt, f'{tag} my map count {cnt}')
    if full:
        await pg.evaluate("()=>{['FR','IT','DE','ES','GB','US','CA','BR','CN','IN','JP','AU','EG','IL','JO'].forEach(i=>{S.p.roni.ctry[i]={s:3,due:0,n:3,w:0,seen:1}});['RU','MX','AR','ZA','KE'].forEach(i=>{S.p.roni.ctry[i]={s:1,due:0,n:1,w:0,seen:1}});save();render()}"); await pg.wait_for_timeout(400)
        await pg.screenshot(path=OUT + f'mymap_{tag}.png')
        await pg.evaluate("()=>{['FR','IT','DE','ES','GB','US','CA','BR','CN','IN','JP','AU','EG','IL','JO','RU','MX','AR','ZA','KE'].forEach(i=>delete S.p.roni.ctry[i]);save()}")
    # switch to yael: separate progress
    await pg.goto(BASE + '#home'); await ready(pg); await pg.wait_for_timeout(300); await pg.click('#sw'); await pg.wait_for_timeout(400)
    ok('יָעֵל' in await pg.inner_text('h1') and await pg.evaluate("()=>Object.keys(S.p.yael.lessons).length")==0 and await pg.evaluate("()=>Object.keys(S.p.roni.lessons).length")>0, f'{tag} yael profile has separate progress')
    await pg.click('[data-l=Y1]'); await pg.wait_for_timeout(400); await pg.click('#next'); await pg.wait_for_timeout(200); await pg.click('#next'); await pg.wait_for_timeout(300)
    if full: await pg.screenshot(path=OUT + f'yael_lesson_{tag}.png')
    await pg.click('.opt[data-o=m]'); await pg.wait_for_timeout(200); await pg.click('.opt[data-o=g]'); await pg.wait_for_timeout(200); ok('good' in await fb(pg), f'{tag} yael picture pick')
    big = await pg.evaluate("()=>[...document.querySelectorAll('.opt')].map(e=>e.getBoundingClientRect().height)"); ok(min(big) >= 100, f'{tag} yael tap targets >=100px ({min(big):.0f})')
    # yael continent map
    await pg.evaluate("()=>{S.p.yael.unlockAll=true;save();history.replaceState(null,'','#lesson/Y7');V={id:'Y7',i:3};render()}"); await pg.wait_for_timeout(300)
    await svgclick(pg, *(await ccenter(pg, 'AU'))); await pg.wait_for_timeout(200); ok('good' in await fb(pg), f'{tag} yael tap Australia continent')
    # parent area
    await pg.goto(BASE + '#parent'); await ready(pg); await pg.wait_for_timeout(300)
    q = await pg.inner_text('.card .say'); import re; a, b2 = map(int, re.findall(r'\d+', q)[:2]); await pg.fill('#ans', str(a * b2)); await pg.click('#go'); await pg.wait_for_timeout(300)
    ok(await pg.locator('#ua').count() == 1, f'{tag} parent gate passes'); await pg.locator('[data-rl=Y1]').click(); await pg.wait_for_timeout(200)
    ok(await pg.evaluate("()=>!S.p.yael.lessons.Y1"), f'{tag} per-lesson reset')
    await pg.click('[data-pp=roni]'); await pg.wait_for_timeout(200); ok(await pg.evaluate("()=>S.cur")=='roni', f'{tag} switch profile from parent area')
    # audio
    st = await pg.evaluate("async()=>{const ids=[CT.gen.helloR.a,CT.names.IL.a,CT.names.FR.a,CT.roni.lessons[0].steps[0].t.a];const r=[];for(const i of ids){const x=await fetch('audio/'+i+'.mp3',{headers:{Range:'bytes=0-100'}});r.push(x.status)}return r}")
    ok(all(s in (200, 206) for s in st), f'{tag} audio status {st}')
    # ?p=yael preselect
    await pg.goto(BASE + '?p=yael'); await ready(pg); await pg.wait_for_timeout(800); ok(await pg.evaluate("()=>S.cur")=='yael', f'{tag} ?p=yael preselects Yael')
    # offline
    if full:
        await pg.wait_for_timeout(2500); await pg.evaluate("async()=>{const r=await navigator.serviceWorker.ready;return !!r.active}")
        await pg.reload(); await pg.wait_for_timeout(1500)
        await ctx.set_offline(True); await pg.reload(); await pg.wait_for_timeout(1500)
        ok(await pg.locator('.lc').count() > 5, f'{tag} offline reload works')
        await ctx.set_offline(False)
    ok(not errs, f'{tag} no console errors {errs[:3]}')
    await ctx.close()
async def main():
    async with async_playwright() as p:
        for eng in ('chromium', 'webkit'):
            b = await getattr(p, eng).launch()
            for vw, vh in ((1180, 820), (820, 1180), (390, 844)):
                try: await flow(eng, b, vw, vh, full=(vw == 1180 or eng == 'chromium'))
                except Exception as e: ok(False, f'{eng}-{vw} crashed: {str(e)[:300]}')
            await b.close()
    print('TOTAL', sum(1 for r in R if r[0]), '/', len(R))
asyncio.run(main())
