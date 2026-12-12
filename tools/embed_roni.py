# embed the geography zone into Roni's app (idempotent)
import json, os, re, shutil, time
G = '/workspace/geo-app/'; A = '/workspace/roni-gifted-app/app/'
os.makedirs(A + 'geo', exist_ok=True); os.makedirs(A + 'audio/geo', exist_ok=True)
shutil.copy(G + 'embed/geo-zone.js', A + 'geo/geo-zone.js'); shutil.copy(G + 'data/world.json', A + 'geo/world.json'); shutil.copy(G + 'embed/content-roni.json', A + 'geo/content-roni.json')
need = json.load(open(G + 'embed/audio-roni.json'))
for f in os.listdir(A + 'audio/geo'):
    if f[:-4] not in need: os.remove(A + 'audio/geo/' + f)
for i in need:
    if not os.path.exists(A + 'audio/geo/' + i + '.mp3'): shutil.copy(G + 'audio/' + i + '.mp3', A + 'audio/geo/' + i + '.mp3')
p = A + 'index.html'; s = open(p, encoding='utf8').read()
s = re.sub(r'<a class="card rcard rgeo"[^>]*>.*?</a>', '<button class="card rcard rgeo" data-a="geozone"><div class="ric">🌍</div><div class="rt">גיאוגרפיה</div><div class="ren">עולם המפות</div><div class="muted">מפות, יבשות וכל המדינות</div><div class="rstat">🗺️ DOLLAR{geoStat()}/194 מדינות</div></button>'.replace('DOLLAR', '$'), s, flags=re.S)
assert 'data-a="geozone"' in s and 'geo-olam' not in s
if 'function geoView' not in s:
    s = s.replace('space: spaceMap, slesson}[V.name]', 'space: spaceMap, slesson, geo: geoView}[V.name]', 1)
    assert 'geo: geoView}' in s
    s = s.replace('function after(){', 'function after(){ geoAfter();', 1)
    s = s.replace("if (h.indexOf('#space') === 0 || /(^|[?&])space(=|&|$)/.test(q)){ V = {name: 'space'}; }", "if (h.indexOf('#space') === 0 || /(^|[?&])space(=|&|$)/.test(q)){ V = {name: 'space'}; }\n  if (h.indexOf('#geo') === 0 || /(^|[?&])geo(=|&|$)/.test(q)){ V = {name: 'geo'}; }", 1)
    assert "V = {name: 'geo'}" in s
    code = open('/workspace/geo-app/tools/roni_geo_hook.js').read()
    i = s.rindex("addEventListener('hashchange'")
    i = s.rindex('\n', 0, i)
    s = s[:i] + '\n' + code + s[i:]
v = str(int(time.time()))
s = re.sub(r"geo/geo-zone\.js\?v=[0-9_A-Z]+", 'geo/geo-zone.js?v=' + v, s)
if '.rgeo{cursor' not in s: s = s.replace('.rgeo{', '.rgeo{cursor:pointer;', 1)
open(p, 'w', encoding='utf8').write(s)
w = open(A + 'sw.js').read(); m = re.search(r'const AUDIO = (\[.*?\]);', w, re.S); aud = [x for x in json.loads(m.group(1)) if not x.startswith('audio/geo/') and not x.startswith('geo/')]
aud += ['geo/geo-zone.js?v=' + v, 'geo/world.json', 'geo/content-roni.json'] + sorted('audio/geo/' + i + '.mp3' for i in need)
w = w.replace(m.group(1), json.dumps(aud)); old = re.search(r"const C = '([^']+)'", w).group(1); w = w.replace(old, 'roni-v3-' + v, 1)
open(A + 'sw.js', 'w').write(w); print('roni sw', old, '->', 'roni-v3-' + v, len(need), 'geo clips')
