#!/bin/bash
# tools/ship.sh: stamps version into index.html + sw.js precache list
set -e; cd /workspace/geo-app
V=geo-v1-$(date +%s)
sed "s/__V__/$V/g" index.src.html > index.html
python3 - "$V" <<'PY'
import os, json, sys
V = sys.argv[1]
core = ['./', 'index.html', 'app.js?v=' + V, 'app.css?v=' + V, 'data/world.json', 'data/content.json', 'manifest.webmanifest', 'icon-512.png', 'icon-192.png', 'apple-touch-icon.png']
audio = sorted('audio/' + f for f in os.listdir('audio') if f.endswith('.mp3'))
sw = "const C = '%s';\nconst CORE = %s;\nconst AUDIO = %s;\n" % (V, json.dumps(core), json.dumps(audio)) + open('tools/sw_tail.js').read()
open('sw.js', 'w').write(sw); print(V, len(audio), 'audio')
PY