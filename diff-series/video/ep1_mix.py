# Balances the episode score: music gain automation (dB) + sfx, then writes audio/ep1_premix.wav
import numpy as np, wave
from sfxlib import SR, write_wav
def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768
m, s = rd('audio/ep1_music.wav'), rd('audio/ep1_sfx.wav')
P = [(0,0),(21,0),(23,5),(41,5),(43,0),(44,-3),(59.5,-3),(60.5,0),(80,0),(82,3),(85,6),(111.6,6),(112.4,0),(115,2),(119,0),(128,0),(130,5),(138,5)]
t = np.arange(len(m)) / SR
g = 10 ** (np.interp(t, [p[0] for p in P], [p[1] for p in P]) / 20)
out = m * 0.8 * g[:, None] + s
write_wav('audio/ep1_premix.wav', out / np.abs(out).max() * 0.89)
