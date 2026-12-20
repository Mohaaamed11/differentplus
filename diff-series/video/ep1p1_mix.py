# Mix for "Diff — Episode 1 · Part 1": voices (audio/ep1p1/m01–m13) placed on the film's timeline,
# the football clip's own ambience, music ducked under speech, sfx. Writes audio/ep1p1_mix.wav
import numpy as np, wave, subprocess
from sfxlib import SR, write_wav
D = 131.0; N = int(SR * D)
def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768
def dec(p):  # any file -> stereo float at SR
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, '<i2').reshape(-1, 2) / 32768
def put(buf, x, t, g=1.0):
    i = int(t * SR); x = x[:max(0, len(buf) - i)]; buf[i:i + len(x)] += x * g

voc = np.zeros((N, 2)); amb = np.zeros((N, 2))
m01 = dec('audio/ep1p1/m01.mp3')
put(voc, m01[:int(5.0 * SR)], 0.2)                         # narrator
put(voc, m01[int(5.55 * SR):int(7.3 * SR)], 7.0)            # Diff: «قوووول!»
for k, t0 in {2: 12.8, 3: 30.0, 4: 39.9, 5: 47.2, 6: 52.2, 7: 58.2, 8: 76.8, 9: 81.8,
              10: 90.6, 11: 95.0, 12: 110.5, 13: 117.0}.items():
    put(voc, dec(f'audio/ep1p1/m{k:02d}.mp3'), t0)
a = dec('clips/m01_football_hf.mp4')[:int(10.2 * SR)]
f = np.ones(len(a)); n = int(0.6 * SR); f[-n:] = np.linspace(1, 0, n); put(amb, a * f[:, None], 0.0, 0.5)

mus, sfx = rd('audio/ep1p1_music.wav'), rd('audio/ep1p1_sfx.wav')
# sidechain: music dips ~9 dB while anyone speaks (attack 60 ms, release 450 ms)
env = np.abs(voc).max(1); hop = int(0.01 * SR)
fr = np.array([env[i:i + hop].max() for i in range(0, N, hop)])
on = (fr > 0.02).astype(float); g = np.zeros_like(on); s = 0.0
for i, v in enumerate(on):
    s += (v - s) * (0.17 if v > s else 0.022); g[i] = s
duck = 10 ** (-9 * np.repeat(g, hop)[:N] / 20)
out = mus * 0.85 * duck[:, None] + sfx * 0.9 + amb + voc * 1.25
write_wav('audio/ep1p1_mix.wav', out / np.abs(out).max() * 0.95)
print('mix ok', round(len(out) / SR, 2))
