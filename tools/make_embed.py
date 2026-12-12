# tools/make_embed.py: app.js + app.css -> embed/geo-zone.js (Shadow-DOM zone) + per-profile content/audio lists
import json, os, re
G = '/workspace/geo-app/'
js = open(G + 'app.js').read(); css = open(G + 'app.css').read()
def rep(a, b, cnt=1):
    global js
    assert a in js, a[:80]; js = js.replace(a, b) if cnt == 0 else js.replace(a, b, cnt)
# --- css: body -> #app wrapper inside the shadow root
css = css.replace('html,body{margin:0;height:100%}', ':host{display:block}')
css = css.replace('body{font-family:"Varela Round","Arial Hebrew","Rubik",system-ui,-apple-system,Segoe UI,Arial,sans-serif;', '#app{font-family:inherit;')
css = css.replace('body.y{', '#app.y{')
css = css.replace('#app{max-width:1180px;margin:0 auto;padding:12px 16px 40px;min-height:100%}', '#app{max-width:1180px;margin:0 auto;padding:12px 16px 40px;min-height:100vh;border-radius:0}')
css += '.rab svg{width:70px;height:auto;display:block}.btn,.opt,.lc,.tile{font-family:inherit}\n'
# --- js
rep("'use strict';", "'use strict';\nwindow.GeoZone = function(cfg){\nlet HOST, SR, ROUTE = 'home';")
rep("const KEY = 'geoOlam.v1';", "const KEY = 'geoOlam.v1'; // legacy standalone app key: read once for migration, never written")
rep("const $ = s => document.querySelector(s);", "const $ = s => SR.querySelector(s);")
js = js.replace('document.querySelectorAll(', 'SR.querySelectorAll(')
rep("""function load(){ try { S = JSON.parse(localStorage.getItem(KEY)) || {}; } catch(e){ S = {}; } S.p = S.p || {}; ['roni', 'yael'].forEach(k => { const o = S.p[k] = S.p[k] || {}; o.lessons = o.lessons || {}; o.ctry = o.ctry || {}; }); }
function save(){ localStorage.setItem(KEY, JSON.stringify(S)); }""",
"""function load(){ const st = cfg.get(); st.lessons = st.lessons || {}; st.ctry = st.ctry || {}; S = {cur: cfg.profile, p: {[cfg.profile]: st}};
  if (!st.mig){ st.mig = 1; try { const old = JSON.parse(localStorage.getItem(KEY) || 'null'); const o = old && old.p && old.p[cfg.profile];
      if (o && (Object.keys(o.lessons || {}).length || Object.keys(o.ctry || {}).length)){ Object.assign(st.lessons, o.lessons || {}); Object.assign(st.ctry, o.ctry || {}); if (o.unlockAll) st.unlockAll = true; st.migratedAt = Date.now(); } } catch(e){}
    cfg.save(); } }
function save(){ cfg.save(); }""")
rep("function au(){ return $('#au'); }", "let AEL; function au(){ return AEL || (AEL = new Audio()); }")
rep("el.src = 'audio/' + id + '.mp3';", "el.src = cfg.audio + id + '.mp3';")
rep("popEl = document.createElement('div'); popEl.className = 'info-pop'; popEl.hidden = true; document.body.appendChild(popEl);", "popEl = document.createElement('div'); popEl.className = 'info-pop'; popEl.hidden = true; SR.appendChild(popEl);")
rep("let hovT = 0; document.addEventListener('mouseover',", "let hovT = 0; function wireInfo(){ SR.addEventListener('mouseover',")
rep("document.addEventListener('click', e => { const b = e.target.closest('.info-btn');", "SR.addEventListener('click', e => { const b = e.target.closest('.info-btn');")
rep("if (popEl && !popEl.hidden && !e.target.closest('.info-pop')) hideInfo(); else if (e.target.closest('.info-x')) hideInfo(); }, true);", "if (popEl && !popEl.hidden && !e.target.closest('.info-pop')) hideInfo(); else if (e.target.closest('.info-x')) hideInfo(); }, true); }")
rep("const els = document.elementsFromPoint(e.clientX, e.clientY)", "const els = (SR.elementsFromPoint ? SR.elementsFromPoint(e.clientX, e.clientY) : document.elementsFromPoint(e.clientX, e.clientY))")
rep("g = tok.cloneNode(true); g.classList.add('drag'); document.body.appendChild(g);", "g = tok.cloneNode(true); g.classList.add('drag'); SR.appendChild(g);")
# router
rep("function go(h){ location.hash = h; }\nwindow.addEventListener('hashchange', render);", "function go(h){ ROUTE = h; render(); try { HOST.scrollIntoView({block: 'start'}); } catch(e){} }")
rep("function render(){ hideInfo(); const h = location.hash.slice(1) || 'home'; document.body.classList.toggle('y', isY());", "function render(){ hideInfo(); const h = ROUTE || 'home'; $('#app').classList.toggle('y', isY());")
# home: no profile switch / parent buttons; companion + exit
rep("""let h = '<div class="top"><span class="rab">' + (y ? '🐰' : '🌍') + '</span><h1>' + (y ? 'שָׁלוֹם יָעֵל!' : 'שלום רוני!') + ' <small style="font-size:16px;font-weight:500">עולם – גיאוגרפיה</small></h1>' + info(I_PROG) + '<button class="btn sm" id="sw">🔄 ' + (y ? 'רוני' : 'יעל') + '</button><button class="btn sm" id="par">🔒 הורים</button></div>';""",
"""let h = '<div class="top"><button class="btn sm" id="exit" aria-label="בית">🏠</button><span class="rab">' + cfg.companion + '</span><h1>' + (y ? 'עוֹלָם 🌍' : 'גיאוגרפיה 🌍') + ' <small style="font-size:16px;font-weight:500">' + (y ? 'מַפּוֹת וּמְדִינוֹת' : 'מפות, יבשות וכל המדינות') + '</small></h1>' + info(I_PROG) + '</div>';""")
rep("$('#sw').onclick = () => setProfile(y ? 'roni' : 'yael'); $('#par').onclick = () => go('parent');", "$('#exit').onclick = () => { stop(); cfg.exit(); };")
# parent: no gate (the app's parent area already gates), no profile switching
rep("function viewParent(){ if (!V.gate){", "function viewParent(){ if (!V.gate && !cfg.noGate){")
rep("""  h += '<div class="card"><div class="row"><b>פרופיל:</b><button class="btn sm ' + (pr === 'roni' ? 'pri' : '') + '" data-pp="roni">רוני</button><button class="btn sm ' + (pr === 'yael' ? 'pri' : '') + '" data-pp="yael">יעל</button><button class="btn sm" id="topick">מסך בחירה</button></div>' +""", """  h += '<div class="card">' +""")
rep("""  document.querySelectorAll('[data-pp]').forEach(b => b.onclick = () => { S.cur = b.dataset.pp; save(); render(); });
  $('#topick').onclick = () => { S.cur = null; save(); V = {}; go('home'); };""".replace('document.querySelectorAll', 'SR.querySelectorAll'), "")
rep("S.p[pr] = {lessons: {}, ctry: {}}; save(); render();", "const st = P(); Object.keys(st).forEach(k => { if (k !== 'mig') delete st[k]; }); st.lessons = {}; st.ctry = {}; save(); render();")
rep("'localStorage, מפתח geoOlam.v1'", "'בתוך השמירה של האפליקציה'") if "'localStorage, מפתח geoOlam.v1'" in js else None
js = js.replace("ההתקדמות נשמרת במכשיר (localStorage, מפתח geoOlam.v1), בנפרד לכל ילדה.", "ההתקדמות נשמרת במכשיר, בתוך השמירה של האפליקציה הזאת.")
js = js.replace("כל ההגדרות כאן הן <b>לפרופיל הנוכחי בלבד</b>.", "הגדרות הגיאוגרפיה של האפליקציה הזאת.")
rep("function setProfile(p){ S.cur = p; save(); V = {}; if (location.hash !== '#home') go('home'); else render(); }", "function setProfile(p){ V = {}; go('home'); }")
rep("function viewPick(){ document.body.classList.remove('y');", "function viewPick(){ go('home'); return;")
# boot -> mount API
i = js.index('// ---------- boot ----------')
js = js[:i] + r"""// ---------- mount ----------
let BOOTED = null;
function stop(){ AU.tok++; try { au().pause(); } catch(e){} if (window.speechSynthesis) speechSynthesis.cancel(); hideInfo(); }
async function mount(host, sub){
  HOST = host; SR = host.shadowRoot || host.attachShadow({mode: 'open'});
  if (!SR.querySelector('#app')){ SR.innerHTML = '<style>' + CSS + '</style><div id="app"><p style="text-align:center;font-size:24px">טוֹעֵן… 🌍</p></div>'; popEl = null; wireInfo(); }
  if (!BOOTED){ BOOTED = Promise.all([fetch(cfg.base + 'world.json').then(r => r.json()), fetch(cfg.base + 'content-' + cfg.profile + '.json').then(r => r.json())]).then(([w, c]) => {
      W = w; CT = c; W.byId = {}; W.countries.forEach(x => W.byId[x.id] = x); idx(CT); Object.values(CT.names).forEach(n => TXT[n.a] = n.n); }); addEventListener('resize', () => SR && fixMap()); }
  load(); await BOOTED; V = {}; if (sub === 'parent') V.gate = 1; ROUTE = sub || 'home'; render(); }
const CSS = __CSS__;
const api = {mount, stop, get V(){ return V; }, set V(v){ V = v; }, get S(){ return S; }, get W(){ return W; }, get CT(){ return CT; }, render, save, go, get root(){ return SR; }};
return api;
};
"""
js = js.replace('__CSS__', json.dumps(css))
assert 'location.hash' not in js and 'document.body' not in js, [m.start() for m in re.finditer('location.hash|document.body', js)]
os.makedirs(G + 'embed', exist_ok=True); open(G + 'embed/geo-zone.js', 'w').write(js)
# per-profile content + needed audio
C = json.load(open(G + 'data/content.json'))
def ids(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('a', 'ta') and isinstance(v, str) and re.fullmatch(r'[0-9a-f]{10}', v): out.add(v)
            else: ids(v, out)
    elif isinstance(o, list): [ids(x, out) for x in o]
    elif isinstance(o, str) and re.fullmatch(r'[0-9a-f]{10}', o): out.add(o)
for p in ('roni', 'yael'):
    d = {p: C[p], 'gen': C['gen'], 'names': C['names'], 'ycue': C['ycue'], 'unita': C['unita']}
    if p == 'roni': d['facts'] = C['facts']
    else: d['gen'] = {k: v for k, v in C['gen'].items() if not k.startswith('roundR') and k not in ('helloR',)}
    json.dump(d, open(G + f'embed/content-{p}.json', 'w'), ensure_ascii=False)
    s = set(); ids(d, s); json.dump(sorted(s), open(G + f'embed/audio-{p}.json', 'w'))
    print(p, len(s), 'clips', sum(os.path.getsize(G + 'audio/' + i + '.mp3') for i in s) // 1024, 'KB')
print('geo-zone.js', len(js) // 1024, 'KB')
