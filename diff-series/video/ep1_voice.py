# Places the ElevenLabs character files onto the Episode 1 timeline.
# usage: python3 ep1_voice.py DIR   (DIR holds narrator.mp3 diff.mp3 diva.mp3 dana.mp3 father.mp3 friend.mp3 [kids.mp3])
# Each file = that character's lines in script order, separated by pauses. Splits at the N-1 longest pauses.
import sys, os, subprocess, numpy as np
from sfxlib import SR, write_wav

CUES = {  # start time of each line on the video timeline (matches SUB in diff/ep1.html)
    'narrator': [0.7, 10.6, 22.6, 25.8, 44.6, 67.5, 82.6, 92.6, 119.3, 125.0, 131.0, 134.2],
    'diff': [4.7, 18.3, 29.2, 34.5, 49.0, 54.5, 62.0, 72.0, 79.7, 86.0, 97.6, 115.6],
    'diva': [38.0, 76.0, 104.2],
    'dana': [100.3, 108.3],
    'father': [15.5],
    'friend': [57.6],
    'kids': [20.8],
}
D = 138.0

def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, '<i2') / 32768

def split(x, n):
    hop = int(0.01 * SR); fr = len(x) // hop
    rms = np.sqrt((x[:fr * hop].reshape(fr, hop) ** 2).mean(1))
    db = 20 * np.log10(rms + 1e-9); thr = db.max() - 38
    voiced = db > thr
    idx = np.flatnonzero(voiced); a, b = idx[0], idx[-1]
    gaps = []; k = a
    while k <= b:
        if not voiced[k]:
            s = k
            while k <= b and not voiced[k]: k += 1
            gaps.append((k - s, s, k))
        k += 1
    gaps = sorted(sorted(gaps, reverse=True)[:n - 1], key=lambda g: g[1])
    if len(gaps) < n - 1: raise SystemExit(f'only {len(gaps)+1} lines found, expected {n}')
    bounds = [a] + [g for gp in gaps for g in (gp[1], gp[2])] + [b + 1]
    segs = []
    for i in range(n):
        s, e = bounds[2 * i], bounds[2 * i + 1]
        s = max(0, s * hop - int(0.04 * SR)); e = min(len(x), e * hop + int(0.12 * SR))
        seg = x[s:e].copy(); f = int(0.01 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        segs.append(seg)
    return segs

src = sys.argv[1]
vo = np.zeros((int(D * SR), 2)); allcues = sorted(t for v in CUES.values() for t in v)
for who, cues in CUES.items():
    p = next((os.path.join(src, who + e) for e in ('.mp3', '.wav', '.m4a') if os.path.exists(os.path.join(src, who + e))), None)
    if not p: print('missing', who); continue
    segs = split(load(p), len(cues))
    for t, seg in zip(cues, segs):
        nxt = min([c for c in allcues if c > t] + [D])
        L = len(seg) / SR
        flag = '  <-- overlaps next line by %.2fs' % (t + L - nxt) if t + L > nxt + 0.05 else ''
        print(f'{who:9s} {t:6.1f}s  {L:5.2f}s{flag}')
        i = int(t * SR); j = min(len(vo), i + len(seg)); vo[i:j] += seg[:j - i, None]
write_wav('audio/ep1_vo.wav', vo / (np.abs(vo).max() + 1e-9) * 0.89)
print('ok audio/ep1_vo.wav')
