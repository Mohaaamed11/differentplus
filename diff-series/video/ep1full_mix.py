# Mix for the 9:00 Episode 1: ElevenLabs line recordings placed by audio/ep1full/timeline.json,
# kids pitched up, the TikTok creator EQ'd like a phone, football clip ambience, music ducked under speech.
import numpy as np, wave, subprocess, json
from sfxlib import SR, write_wav
D = 540.0; N = int(SR * D); TLJ = json.load(open('audio/ep1full/timeline.json'))
def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768
def dec(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-f', 's16le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, '<i2').reshape(-1, 2) / 32768
def put(buf, x, t, g=1.0):
    i = int(t * SR); x = x[:max(0, len(buf) - i)]; buf[i:i + len(x)] += x * g
FX = {'Sultan': 'rubberband=pitch=1.26:formant=preserved', 'Lulu': 'rubberband=pitch=1.32:formant=preserved',
      'Creator': 'highpass=f=320,lowpass=f=3800,acompressor=threshold=-18dB:ratio=4'}
voc = np.zeros((N, 2)); amb = np.zeros((N, 2))
for l in TLJ['lines']:
    put(voc, dec(f"audio/ep1full/{l['f']}.mp3", FX.get(l['sp'])), l['t'], 0.85 if l['sp'] == 'Creator' else 1.0)
for c0, c1, spd in TLJ['CLIP']:
    a = dec('clips/m01_football_hf.mp4', f'atempo={spd}')[:int((c1 - c0 + 0.3) * SR)]
    f = np.ones(len(a)); n = int(0.6 * SR); f[-n:] = np.linspace(1, 0, n); put(amb, a * f[:, None], c0, 0.45)
mus, sfx = rd('audio/ep1full_music.wav'), rd('audio/ep1full_sfx.wav')
env = np.abs(voc).max(1); hop = int(0.01 * SR)
fr = np.array([env[i:i + hop].max() for i in range(0, N, hop)])
on = (fr > 0.02).astype(float); g = np.zeros_like(on); s = 0.0
for i, v in enumerate(on):
    s += (v - s) * (0.17 if v > s else 0.02); g[i] = s
duck = 10 ** (-9 * np.repeat(g, hop)[:N] / 20)
out = mus * 0.8 * duck[:, None] + sfx * 0.85 + amb + voc * 1.3
write_wav('audio/ep1full_mix.wav', out / np.abs(out).max() * 0.95)
print('mix ok')
