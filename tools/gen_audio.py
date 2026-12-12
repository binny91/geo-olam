import json, os, asyncio, edge_tts
clips = json.load(open('/workspace/geo-app/tools/clips.json')); OUT = '/workspace/geo-app/audio'; os.makedirs(OUT, exist_ok=True)
async def one(i, t, sem):
    p = os.path.join(OUT, i + '.mp3')
    if os.path.exists(p) and os.path.getsize(p) > 1000: return
    async with sem:
        for k in range(6):
            try: await edge_tts.Communicate(t, 'he-IL-HilaNeural', rate='-15%').save(p); return
            except Exception as e: await asyncio.sleep(2 + 2 * k)
        print('FAILED', i, t)
async def main():
    sem = asyncio.Semaphore(8); await asyncio.gather(*[one(i, t, sem) for i, t in clips.items()])
asyncio.run(main())
keep = set(i + '.mp3' for i in clips)
for f in os.listdir(OUT):
    if f not in keep: os.remove(os.path.join(OUT, f))
print(len(os.listdir(OUT)), 'files')
