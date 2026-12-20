# Records every line of the 9-minute Episode 1 script with ElevenLabs v3 (one file per line).
# API key comes from the environment's network secret (proxy-injected), never from this file.
import json, sys, os, urllib.request, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(__file__) + '/../diff')
from ep1full_data import P
VOICE = {'Narrator': 'nPczCjzI2devNBz1zQrb',  # Brian
         'Diff': 'TX3LPaxmHKxFdv7VOQHJ',      # Liam
         'Father': 'pNInz6obpgDQGcFmaJgB',    # Adam
         'Saud': 'N2lVS1w4EtoT3dr4eOWO',      # Callum
         'Diva': 'EXAVITQu4vr4xnSDxMaL',      # Sarah
         'Dana': 'cgSgspJ2msm6clMCkdW9',      # Jessica
         'Mother': 'pFZP5JQG7iQjIQuC4Bku',    # Lily
         'Creator': 'IKne3meq5aSn9XLyUdCD',   # Charlie
         'Sultan': 'bIHbv24MWmeRgasZH58o',    # Will (pitched up in the mix)
         'Lulu': 'FGY2WhTYpPnrIDTdsKH5'}      # Laura (pitched up in the mix)
LOUD = ('laugh', 'shout', 'giggl', 'bursts')
OUT = os.path.dirname(__file__) + '/audio/ep1full/'
jobs = []
for p in P:
    for s in p[6]:
        for i, (sp, tag, txt) in enumerate(s[6]):
            jobs.append((f"{s[0]}_{i+1:02d}", sp, f"[{tag}] {txt}", 0.0 if any(w in tag for w in LOUD) else 0.5))
def rec(j):
    name, sp, text, stab = j; fn = OUT + name + '.mp3'
    if os.path.exists(fn) and os.path.getsize(fn) > 2000: return name, 'cached'
    body = json.dumps({'text': text, 'model_id': 'eleven_v3', 'language_code': 'ar',
                       'voice_settings': {'stability': stab}}).encode()
    rq = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE[sp]}?output_format=mp3_44100_128',
                                data=body, headers={'Content-Type': 'application/json'})
    for k in range(3):
        try: open(fn, 'wb').write(urllib.request.urlopen(rq, timeout=180).read()); return name, 'ok'
        except urllib.error.HTTPError as e:
            err = e.read()[:200]
            if e.code in (400, 401, 402, 403): return name, f'ERR {e.code} {err}'
        except Exception as e: err = str(e)
    return name, f'ERR {err}'
json.dump([j[:2] for j in jobs], open(OUT + 'lines.json', 'w'))
import time
for j in jobs:
    r = rec(j)
    if r[1] != "cached": print(*r, flush=True)
    if "unusual" in r[1]: break
    if r[1] == "ok": time.sleep(2)
if 0:
  with cf.ThreadPoolExecutor(1) as ex:
    for r in ex.map(rec, jobs):
        if r[1] != 'cached': print(*r)
print('lines', len(jobs), 'chars', sum(len(j[2]) for j in jobs))
