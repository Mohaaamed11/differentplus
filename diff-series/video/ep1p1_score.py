# Original score + sound design for "Diff — Episode 1 · Part 1" (131 s, 13 scenes). Fully synthesised, no samples.
# Writes audio/ep1p1_music.wav and audio/ep1p1_sfx.wav; ep1p1_mix.py adds the voices and ducks the music under them.
import numpy as np
from functools import lru_cache
from sfxlib import (SR, T, st, add, norm, sat, svf, verb, fm_bell, write_wav, rng, trailer_hit, reverse_of,
                    braam, whoosh, riser, gold_chord, sparkle, tick, bloop, notif, photo_slap, warm_swell, swish)

D = 131.0; N = int(SR * D)
mus = np.zeros((N, 2)); sfx = np.zeros((N, 2))
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------------------------------------------------------------- instruments
@lru_cache(None)
def kick(soft=False):
    t = T(0.35); f = 50 + (90 if soft else 140) * np.exp(-t * 35)
    y = sat(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9), 1.5)
    if not soft: y = y + svf(rng.standard_normal(len(t)), 3000, 0.7, 'hp') * np.exp(-t * 300) * 0.25
    return y

@lru_cache(None)
def clap(dark=False):
    t = T(0.3); e = np.zeros(len(t))
    for k in (0, .009, .018, .027): i = int(k * SR); e[i:] += np.exp(-np.arange(len(t) - i) / SR * 32)
    nz = svf(rng.standard_normal(len(t)), 900 if dark else 1300, 1.0, 'bp')
    return verb(norm(nz * e) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.4, 0.25, 1.0, 0.6 if dark else 1.2)

@lru_cache(None)
def hat(op=False):
    t = T(0.22 if op else 0.05)
    return svf(rng.standard_normal(len(t)), 8000, 0.8, 'hp') * np.exp(-t * (14 if op else 80))

@lru_cache(None)
def e808(m, d=0.9):
    t = T(d); f = mtof(m - 24) * (1 + 1.2 * np.exp(-t * 40))
    return sat(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.003) * np.exp(-t * 1.6), 2.2) * 0.9

@lru_cache(None)
def pad(notes, d, cutoff=1400, wobble=0.0):
    t = T(d); y = np.zeros(len(t))
    wow = 1 + wobble * np.sin(2 * np.pi * 0.7 * t)          # lo-fi tape wow
    for m in notes:
        f = mtof(m)
        for det in (-10, 0, 10):
            ph = 2 * np.pi * np.cumsum(np.full(len(t), f * 2 ** (det / 1200)) * wow) / SR + rng.uniform(0, 6)
            y += sum(np.sin(h * ph) / h for h in range(1, 10))
    y = svf(norm(y), cutoff, 0.8, 'lp')
    env = np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.4)
    return norm(y) * env

@lru_cache(None)
def bell(m, d=1.2, soft=False):
    if soft: return fm_bell(mtof(m), d, 1.0, 1.2, 2.2)        # piano-ish, mellow
    return fm_bell(mtof(m), d, 3.5, 1.8, 3.2) * 0.8 + fm_bell(mtof(m + 12), d, 1.4, 1.0, 5) * 0.2

def chords(prog, t0, t1, bar, g=0.14, cutoff=1400, wobble=0.0, wet=0.35):
    tb = t0; b = 0
    while tb < t1 - 0.05:
        d = min(bar, t1 - tb)
        add(mus, verb(pad(tuple(prog[b % len(prog)]), round(d, 3), cutoff, wobble), wet, 2.0, 0.8)[:int((d + 0.8) * SR)], tb, g)
        tb += bar; b += 1

def drums(t0, t1, step=0.125, mode='main', g=1.0):
    n = int(round((t1 - t0) / step))
    for k in range(n):
        t = t0 + k * step; s = k % 16; bar = k // 16
        if mode == 'main':
            if s in (0, 10) or (s == 7 and bar % 2): add(mus, kick(), t, 0.8 * g)
            if s == 8: add(mus, clap(), t, 0.5 * g)
            if s % 2 == 0: add(mus, hat(), t, (0.14 + 0.05 * (s % 4 == 0)) * g, 0.2)
        elif mode == 'light':
            if s == 0: add(mus, kick(True), t, 0.6 * g)
            if s == 8: add(mus, clap(), t, 0.3 * g)
            if s % 4 == 2: add(mus, hat(), t, 0.10 * g, 0.25)
        elif mode == 'lofi':
            if s in (0, 7, 10): add(mus, kick(True), t, 0.55 * g)
            if s in (4, 12): add(mus, clap(True), t, 0.35 * g)
            if s % 2 == 0: add(mus, hat(), t + (0.03 if s % 4 else 0), 0.07 * g, 0.2)
        elif mode == 'build':
            if s % 4 == 0: add(mus, kick(), t, 0.75 * g * (0.6 + 0.4 * k / n))
            if s % 8 == 4 and k > n * 0.3: add(mus, clap(), t, 0.4 * g)
            if k > n * 0.55: add(mus, hat(), t, (0.06 + 0.1 * k / n) * g, 0.2)

def bass(prog_roots, t0, t1, bar=2.0, g=0.55):
    tb = t0; b = 0
    while tb < t1 - 0.05:
        r = prog_roots[b % len(prog_roots)]
        for s, ln in [(0, 0.9), (10, 0.55)]:
            ts = tb + s * bar / 16
            if ts < t1 - 0.1: add(mus, e808(r, ln), ts, g)
        tb += bar; b += 1

def motif(notes, t0, t1, bar=2.0, g=0.15, soft=False, wet=0.35):
    tb = t0
    while tb < t1 - 0.05:
        for s, m in notes:
            ts = tb + s * bar / 16
            if ts < t1 - 0.1: add(mus, verb(bell(m, 1.2, soft), wet, 1.8, 1.1)[:int(1.6 * SR)], ts, g, 0.15 if s % 4 else -0.15)
        tb += bar

# ---------------------------------------------------------------- sfx designs
def thump():
    t = T(0.25); f = 60 + 160 * np.exp(-t * 50)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18) + svf(rng.standard_normal(len(t)), 900, 1, 'bp') * np.exp(-t * 60) * 0.6)

def crowd(d=2.6):
    t = T(d); y = np.zeros(len(t))
    for f, q in [(650, 4), (1100, 4), (2400, 5), (3300, 6)]:
        am = 0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(3, 7) * t + rng.uniform(0, 6))
        y += svf(rng.standard_normal(len(t)), f, q, 'bp') * am
    env = np.minimum(1, t / 0.18) * np.exp(-np.maximum(0, t - 0.6) * 1.3)
    return st(norm(verb(norm(y) * env, 0.4, 2.0, 1.0)), 0.8)

def bleeps(n=10, base=72):
    out = []
    for k in range(n):
        m = base + [0, 4, 7, 12, 7, 4, 0, -5][k % 8]; t = T(0.09)
        out.append(np.sign(np.sin(2 * np.pi * mtof(m) * t)) * np.exp(-t * 20) * 0.5)
    return norm(np.concatenate(out))

def tape_stop(d=0.7):
    t = T(d); p = t / d; f = 220 * (1 - p) ** 2 + 25
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(h * ph) / h for h in range(1, 12)) * (1 - p) ** 0.6
    return norm(svf(norm(y), 2200 * (1 - p) + 120, 0.8, 'lp'))

def heartbeat():
    t = T(0.6); y = np.zeros(len(t))
    for off, g in [(0, 1.0), (0.22, 0.7)]:
        i = int(off * SR); tt = t[:len(t) - i]
        y[i:] += g * np.sin(2 * np.pi * np.cumsum(45 + 40 * np.exp(-tt * 30)) / SR) * np.exp(-tt * 14)
    return norm(sat(y, 1.4))

def sad_wah():
    out = np.zeros(int(2.6 * SR))
    for k, (m, d) in enumerate([(67, .45), (66, .45), (65, .45), (64, 1.1)]):
        t = T(d); vib = 1 + (0.012 * np.sin(2 * np.pi * 6 * t) * (k == 3))
        ph = 2 * np.pi * np.cumsum(mtof(m - 12) * vib) / SR
        y = sum(np.sin(h * ph) / h for h in range(1, 14))
        wah = 500 + 1300 * np.sin(np.pi * np.minimum(1, t / d)) ** 2
        y = svf(y, wah, 2.5, 'lp') * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.06)
        i = int(sum(x[1] for x in [(67, .45), (66, .45), (65, .45)][:k]) * SR); out[i:i + len(y)] += y
    return norm(verb(norm(out), 0.25, 1.4, 0.9))

def clock_tick(hi=True):
    t = T(0.05); f = 2200 if hi else 1700
    return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 150) + svf(rng.standard_normal(len(t)), 5000, 2, 'bp') * np.exp(-t * 500))

def page_flip():
    return whoosh(0.32, 0.35, 900, 7000, 0.9)

def crackle(d):
    y = np.zeros(int(d * SR)); idx = rng.integers(0, len(y), int(d * 40))
    y[idx] = rng.standard_normal(len(idx)) * rng.uniform(.2, 1, len(idx))
    return svf(y, 3000, 0.7, 'bp') * 0.6 + svf(rng.standard_normal(len(y)), 1200, 0.5, 'lp') * 0.02

# ---------------------------------------------------------------- arrangement (music), cue times follow diff/ep1p1.html
C, G, Am, F, Em, Dm = [60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60], [52, 55, 59], [50, 53, 57]
HOOK = [(0, 76), (2, 79), (4, 84), (6, 83), (8, 79), (10, 76), (12, 74), (14, 76)]

# 1 · football (0–10): hopeful build, beat drops on the goal at 6.9
chords([C, G, Am, F], 0.0, 6.9, 2.0, 0.11, 1100)
motif(HOOK, 0.0, 6.6, 2.0, 0.08)
drums(0.4, 6.9, mode='build', g=0.55)
chords([F, G, C], 6.9, 10.0, 1.0, 0.13, 2200)
drums(6.9, 9.9, mode='main', g=0.85)
# title (10–12.8)
chords([Am], 10.0, 12.9, 2.9, 0.12, 800)
# 2 · dinner (12.8–29.6): warm groove, softer once the narrator turns thoughtful
chords([C, F, G, C], 12.8, 21.6, 2.2, 0.12, 1600)
drums(12.8, 21.4, step=0.1375, mode='light', g=0.8); bass([48, 53, 55, 48], 12.8, 21.4, 2.2, 0.35)
chords([Am, F, Dm, Em], 21.6, 29.7, 2.0, 0.13, 800)
# 3 · TikTok shock (29.6–39.5): mysterious bells
chords([Am, [53, 57, 64]], 29.6, 39.6, 2.5, 0.14, 650)
for k, m in enumerate([69, 72, 76, 74, 72, 69, 71, 64, 69, 72]):
    add(mus, verb(bell(m, 1.6, True), 0.5, 2.2, 0.9), 29.8 + k * 0.95, 0.10, (-0.3, 0.3)[k % 2])
# 4 · Diva's support (39.5–46.8): hopeful swell
chords([F, G, Am, C], 39.5, 46.9, 1.85, 0.13, 1300)
add(mus, warm_swell((174.6, 220, 261.6, 349.2), 4.0), 42.4, 0.11)
motif([(0, 72), (4, 76), (8, 79), (12, 84)], 42.6, 46.6, 2.0, 0.07, True)
# 5 · first day (46.8–51.8): full beat
drums(46.8, 51.8); bass([45, 41, 48, 43], 46.8, 51.8); chords([Am, F, C, G], 46.8, 51.9, 1.25, 0.10, 1900)
motif(HOOK, 46.8, 51.6, 2.0, 0.10)
# 6 · tired (51.8–57.8): lazy lo-fi
LOFI = 60 / 85 / 4
chords([[50, 53, 57, 60], [45, 48, 52, 55]], 51.8, 57.9, 16 * LOFI, 0.13, 900, 0.004)
drums(51.8, 57.6, step=LOFI, mode='lofi', g=0.8)
add(mus, crackle(6.0), 51.8, 0.4)
# 7 · corridor (57.8–70): light, then dark drone on "impossible" and the angry vow
chords([C, G], 57.8, 61.4, 1.8, 0.10, 1500); drums(57.8, 61.2, mode='light', g=0.7)
chords([[45, 52, 57]], 61.6, 70.1, 8.5, 0.15, 450)
for k in range(10): add(mus, heartbeat(), 64.9 + k * 0.52, 0.25 + 0.03 * k)
add(mus, riser(2.0, 55, 330), 68.0, 0.22)
# 8 · procrastination montage (70–76.6): lo-fi
chords([[50, 53, 57, 60], [45, 48, 52, 55]], 70.0, 76.7, 16 * LOFI, 0.14, 900, 0.004)
drums(70.0, 76.4, step=LOFI, mode='lofi')
add(mus, crackle(6.6), 70.0, 0.5)
# day… week… month (76.6–81.4)
chords([[45, 52, 60]], 76.6, 81.5, 4.9, 0.11, 700)
# 9 · Diva's advice (81.4–89.8): gentle, then disappointed
chords([F, C, Dm, Am], 81.4, 89.9, 2.1, 0.12, 900)
# 10 · notebook shock (89.8–94.6)
chords([Am, F], 89.8, 94.7, 2.45, 0.14, 700)
for k, m in enumerate([76, 74, 72, 71, 69]):
    add(mus, verb(bell(m, 1.8, True), 0.55, 2.4, 0.8), 90.0 + k * 0.95, 0.10)
# 11 · "you? 100?!" (94.6–107.6): light, then sad
chords([C, G], 94.6, 99.4, 1.6, 0.10, 1500)
chords([Am, Em, F, Em], 99.4, 107.6, 2.05, 0.13, 750)
for k, m in enumerate([76, 74, 72, 71, 69, 72, 71, 69]):
    add(mus, verb(bell(m, 1.8, True), 0.55, 2.4, 0.8), 99.8 + k * 1.0, 0.08)
# silence 107.6–110 (heartbeat in sfx)
# 12–13 · the decision and the first two days (110–124.6): build
chords([Am, F, C, G], 110.0, 124.6, 2.0, 0.12, 1000)
chords([Am, F, C, G], 116.0, 122.6, 2.0, 0.08, 2600)
drums(116.0, 122.4, mode='build'); bass([45, 41, 48, 43], 118.0, 122.4)
motif(HOOK, 118.0, 122.4, 2.0, 0.10)
chords([[45, 52, 57, 64]], 122.6, 124.9, 2.3, 0.13, 600)
# outro (124.6–131)
chords([C, G, Am, F], 124.7, 131.0, 1.6, 0.11, 1400)
motif(HOOK, 125.3, 130.2, 4.0, 0.08, True)

# ---------------------------------------------------------------- sfx
for tt in [10, 17.7, 21.4, 29.6, 39.4, 46.7, 51.9, 57.9, 61.3, 64.8, 70.1, 72.5, 74.5, 81.3, 84.9, 86.9, 89.8, 94.7, 99.6, 107.2, 110.2, 116.3, 124.8]:
    add(sfx, whoosh(0.7, 0.62, 250, 4200, 1.6), tt - 0.45, 0.14)
th = trailer_hit(0.7); add(sfx, th, 6.9, 0.4); add(sfx, crowd(2.6), 6.85, 0.35)
add(sfx, braam(55, 2.6), 10.05, 0.28); add(sfx, gold_chord([440, 554.4, 659.3, 880]), 10.2, 0.2); add(sfx, sparkle(), 10.3, 0.14)
for tt in (30.3, 31.2, 32.3): add(sfx, notif(), tt, 0.28)
add(sfx, photo_slap(), 45.85, 0.45); add(sfx, sparkle(1.2, 16), 45.9, 0.18); add(sfx, gold_chord([523.3, 659.3, 784]), 45.95, 0.12)
for tt, f in ((47.4, 1.0), (47.9, 1.12), (48.4, 1.26)): add(sfx, bloop(420 * f, 1150 * f), tt, 0.3)
add(sfx, photo_slap(), 48.75, 0.35); add(sfx, sparkle(1.0, 10), 48.8, 0.12)
add(sfx, tape_stop(), 61.2, 0.3); h2 = trailer_hit(0.9); add(sfx, reverse_of(h2, 0.5), 61.35, 0.18); add(sfx, h2, 61.85, 0.45)
add(sfx, braam(41.2, 3.2), 64.9, 0.28)
add(sfx, bleeps(12, 72), 70.3, 0.07)
for tt in (72.3, 74.3): add(sfx, swish(0.25), tt, 0.14)
tt = 76.8; k = 0
while tt < 81.2: add(sfx, clock_tick(k % 2 == 0), tt, 0.16); tt += max(0.14, 0.5 - k * 0.02); k += 1
for k in range(7): add(sfx, page_flip(), 77.0 + k * 0.6, 0.12)
add(sfx, trailer_hit(0.4, crack=False), 90.4, 0.28)
for k in range(4): add(sfx, heartbeat(), 90.6 + k * 1.0, 0.22)
add(sfx, sad_wah(), 103.4, 0.08)
for k in range(3): add(sfx, heartbeat(), 107.7 + k * 0.85, 0.38)
add(sfx, photo_slap(), 117.0, 0.42); add(sfx, tick(1900), 117.05, 0.2)
add(sfx, photo_slap(), 118.1, 0.42); add(sfx, tick(2300), 118.15, 0.2)
add(sfx, riser(2.2, 110, 880), 120.4, 0.26)
h3 = trailer_hit(1.0); add(sfx, reverse_of(h3, 0.7), 121.9, 0.22); add(sfx, h3, 122.6, 0.55); add(sfx, braam(55, 2.4), 122.6, 0.26)
add(sfx, gold_chord([440, 554.4, 659.3, 880, 1108.7]), 124.9, 0.22); add(sfx, sparkle(2.0, 30), 125.0, 0.16)

def finish(x, fo=1.6):
    x = sat(x * 0.9, 1.15); n = int(0.2 * SR); x[:n] *= np.linspace(0, 1, n)[:, None]
    m = int(fo * SR); x[-m:] *= np.linspace(1, 0, m)[:, None]; return x - x.mean(0)
write_wav('audio/ep1p1_music.wav', norm(finish(mus), 0.89))
write_wav('audio/ep1p1_sfx.wav', norm(finish(sfx, 0.5), 0.89))
print('ep1p1 score ok')
