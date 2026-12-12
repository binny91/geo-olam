# build.py: geo_src -> data/content.json + tools/clips.json (adds Dicta nikud, audio ids)
import json, hashlib, sys, re, os
sys.path.insert(0, '/workspace/geo-app/tools')
import geo_src as G
CACHE = '/workspace/geo-app/tools/nik_cache.json'
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
HEB = re.compile('[\u05d0-\u05ea]'); _d = None
def nik(t):
    global _d
    if not t or not HEB.search(t): return t
    if t in cache: return cache[t]
    if _d is None:
        from dicta_onnx import Dicta; _d = Dicta('/workspace/roni-gifted-app/mathzone/nik/dicta-1.0.onnx')
    parts = re.split(r'(<[^>]+>)', t)
    out = ''.join(p if p.startswith('<') or not HEB.search(p) else _d.add_diacritics(p) for p in parts)
    out = out.replace('כָּל ', 'כֹּל ')
    cache[t] = out; return out
clips = {}
def ta(t, plain=False):
    if not t: return None
    t = t.strip(); tn = t if plain else nik(t)
    i = hashlib.sha1(('he-IL-HilaNeural|' + tn).encode()).hexdigest()[:10]; clips[i] = tn
    return {'t': tn, 'a': i}
def conv(L):
    steps = []
    for s in L['steps']:
        st = {k: v for k, v in s.items() if k not in ('t', 'q', 'why', 'hint', 'fb', 'info') and v is not None}
        for f in ('t', 'q', 'why', 'hint'):
            if s.get(f): st[f] = ta(s[f])
        if s.get('fb'): st['fb'] = {k: ta(v) for k, v in s['fb'].items()}
        if s.get('opts'): st['opts'] = [dict(o, label=nik(o['label']) if o['label'] and not o['emoji'].startswith('flag:') else o['label']) for o in s['opts']]
        if s.get('info'): st['info'] = s['info']
        steps.append(st)
    d = dict(id=L['id'], ta=ta(L['title'])['a'], unit=L['unit'], emoji=L['emoji'], title=L['title'], sub=L['sub'], info=L['info'], steps=steps)
    if L.get('countries'): d['countries'] = L['countries']
    return d
out = {'roni': {'units': G.UNITS['roni'], 'lessons': [conv(L) for L in G.R]}, 'yael': {'units': G.UNITS['yael'], 'lessons': [conv(L) for L in G.Y], 'set': G.YAEL_SET}}
# yael titles with nikud on screen
for L in out['yael']['lessons']: L['title_n'] = nik(L['title'])
out['unita'] = {k: ta(t)['a'] for k, t, e in G.UNITS['roni'] + G.UNITS['yael']}
out['gen'] = {k: ta(v) for k, v in G.GEN.items()}
out['names'] = {c['id']: dict(n=c['n'], nn=nik(c['n']), a=ta(c['n'], plain=True)['a']) for c in G.W['countries']}
out['facts'] = {k: ta(v) for k, v in G.FACTS.items()}
out['ycue'] = {a: b for a, (b, c) in G.YCUE.items()}
json.dump(cache, open(CACHE, 'w'), ensure_ascii=False, indent=0)
json.dump(out, open('/workspace/geo-app/data/content.json', 'w'), ensure_ascii=False)
json.dump(clips, open('/workspace/geo-app/tools/clips.json', 'w'), ensure_ascii=False, indent=0)
print('roni', len(out['roni']['lessons']), 'lessons', sum(len(l['steps']) for l in out['roni']['lessons']), 'steps; yael', len(out['yael']['lessons']), sum(len(l['steps']) for l in out['yael']['lessons']), 'steps;', len(clips), 'clips')
