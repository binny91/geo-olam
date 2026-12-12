import json, subprocess, numpy as np, re
from faster_whisper import WhisperModel
NQ = re.compile('[\u0591-\u05c7]')
C = json.load(open('/workspace/geo-app/data/content.json'))
ids = ['IL','US','FR','CN','JP','BR','EG','GB','DE','IN','AU','KI','CD','TL','SZ','VA','NL','RU']
m = WhisperModel('small', device='cpu', compute_type='int8')
def tr(a):
    raw = subprocess.run(['ffmpeg','-v','quiet','-i',f'/workspace/geo-app/audio/{a}.mp3','-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw,np.int16).astype(np.float32)/32768, language='he')
    return ' '.join(s.text for s in segs).strip()
for i in ids: print(i, '|', C['names'][i]['n'], '|', tr(C['names'][i]['a']), flush=True)
for k in ['helloR','helloY','dirN']: print(k, '|', NQ.sub('', C['gen'][k]['t']), '|', tr(C['gen'][k]['a']), flush=True)
s = C['yael']['lessons'][0]['steps'][0]['t']; print('Y1', '|', NQ.sub('', s['t']), '|', tr(s['a']))
