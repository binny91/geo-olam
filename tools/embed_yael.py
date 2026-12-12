import json, os, re, shutil
G = '/workspace/geo-app/'; SRC = '/workspace/yael-app/src/'; SITE = '/workspace/yael-app/site/'
os.makedirs(SITE + 'geo', exist_ok=True); os.makedirs(SITE + 'audio/geo', exist_ok=True)
shutil.copy(G + 'embed/geo-zone.js', SITE + 'geo/geo-zone.js'); shutil.copy(G + 'data/world.json', SITE + 'geo/world.json'); shutil.copy(G + 'embed/content-yael.json', SITE + 'geo/content-yael.json')
need = json.load(open(G + 'embed/audio-yael.json'))
for f in os.listdir(SITE + 'audio/geo'):
    if f[:-4] not in need: os.remove(SITE + 'audio/geo/' + f)
for i in need:
    if not os.path.exists(SITE + 'audio/geo/' + i + '.mp3'): shutil.copy(G + 'audio/' + i + '.mp3', SITE + 'audio/geo/' + i + '.mp3')
p = SRC + 'app.html'; s = open(p, encoding='utf8').read()
s = re.sub(r'\n    <a class="ibtn geo" id="geo-link"[^\n]*</a>', '', s)
assert 'geo-olam' not in s
if 'function rGeo' not in s:
    old = '<button class="trk DOLLAR{t === QenQ ? QonQ : QQ}" data-a="track" data-t="en" id="trk-en"><span class="tg" dir="ltr">Aa</span><span class="tt">English</span></button>'.replace('DOLLAR', '$').replace('Q', "'")
    assert old in s; s = s.replace(old, old + '\n      <button class="trk" data-a="geozone" id="trk-geo"><span class="tg">🌍</span><span class="tt">עוֹלָם</span></button>', 1)
    old = "  if (V.name === 'parent') return rParent();"
    assert old in s; s = s.replace(old, "  if (V.name === 'geo') return rGeo();\n  if (V.name === 'parent'){ rParent(); geoParentCard(); return; }", 1)
    s = s.replace("function render(){", "function render(){\n  if (V.name !== 'geo' && GEOZ) GEOZ.stop();", 1)
    old = "  if (a === 'start'){ V = {name: 'home', first: 1}; render(); say(['welcome', 'home']); return; }"
    assert old in s; s = s.replace(old, "  if (a === 'start' && GEO_DEEP){ return go({name: 'geo'}); }\n" + old, 1)
    i = s.index('function go(v)'); s = s[:i] + open(G + 'tools/yael_geo_hook.js').read() + s[i:]
open(p, 'w', encoding='utf8').write(s)
b = open(SRC + 'build.py').read()
if 'audio/geo' not in b:
    old = "aud = sorted(f'audio/{v[0]}.mp3' for v in CL.values())"
    assert old in b
    b = b.replace(old, old + "\naud += [f'geo/geo-zone.js?v={ver}', 'geo/world.json', 'geo/content-yael.json'] + sorted('audio/geo/' + f for f in os.listdir(f'{OUT}/audio/geo') if f.endswith('.mp3'))", 1)
    open(SRC + 'build.py', 'w').write(b)
print('yael geo clips', len(need))
