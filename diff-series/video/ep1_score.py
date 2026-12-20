# Original score + sound design for "Diff — Episode 1" (138 s). Fully synthesised, no samples.
# Writes audio/ep1_music.wav and audio/ep1_sfx.wav (kept separate so voices can duck the music later).
import numpy as np
from functools import lru_cache
from sfxlib import (SR, T, st, add, norm, sat, svf, verb, fm_bell, write_wav, rng, trailer_hit, reverse_of,
                    braam, whoosh, riser, gold_chord, sparkle, tick, bloop, notif, photo_slap, warm_swell, swish)

D = 138.0; N = int(SR * D)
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

# ---------------------------------------------------------------- arrangement (music)
C, G, Am, F, Em, Dm = [60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60], [52, 55, 59], [50, 53, 57]
HOOK = [(0, 76), (2, 79), (4, 84), (6, 83), (8, 79), (10, 76), (12, 74), (14, 76)]

# A 0–7 football: hopeful build, drums kick in on the goal
chords([C, G, Am, F], 0.0, 4.75, 2.0, 0.14, 1100)
motif(HOOK, 0.0, 4.6, 2.0, 0.10)
drums(0.0, 4.5, mode='build', g=0.7)
chords([F, G], 4.75, 7.2, 1.25, 0.15, 2200)
drums(4.75, 7.0, mode='main')
# Title 7–10.4
chords([Am], 7.1, 10.5, 3.4, 0.12, 800)
# B 10–22 family dinner: warm, light groove
chords([C, F, G, C], 10.2, 22.2, 2.0, 0.13, 1600)
drums(10.2, 22.0, mode='light'); bass([48, 53, 55, 48], 10.2, 22.0, 2.0, 0.4)
motif(HOOK, 14.2, 22.0, 4.0, 0.09)
# C 22–34 phone at night: mysterious
chords([Am, [53, 57, 64]], 22.2, 34.2, 3.0, 0.15, 650)
for k, m in enumerate([69, 72, 76, 74, 72, 69, 71, 64, 69, 72, 76, 79]):
    add(mus, verb(bell(m, 1.6, True), 0.5, 2.2, 0.9), 22.4 + k * 1.0, 0.11, (-0.3, 0.3)[k % 2])
# D 34–44 Diva support: hopeful swell
chords([F, G, Am, C], 34.2, 44.2, 2.5, 0.14, 1300)
add(mus, warm_swell((174.6, 220, 261.6, 349.2), 4.0), 38.2, 0.12)
motif([(0, 72), (4, 76), (8, 79), (12, 84)], 38.0, 42.6, 2.0, 0.08, True)
# E 44–59.5 first day: full beat
drums(44.25, 59.5); bass([45, 41, 48, 43], 44.25, 59.5); chords([Am, F, C, G], 44.25, 59.5, 2.0, 0.11, 1900)
motif(HOOK, 46.25, 59.3, 2.0, 0.12)
# F 59.6–67.4 "impossible" + anger: dark drone + pulses
chords([[45, 52, 57]], 59.7, 67.3, 7.6, 0.16, 450)
for k in range(9): add(mus, heartbeat(), 60.2 + k * 0.8, 0.35 + 0.04 * k)
add(mus, riser(2.2, 55, 330), 64.9, 0.25)
# G 67–82 procrastination: lazy lo-fi (85 BPM)
LOFI = 60 / 85 / 4
chords([[50, 53, 57, 60], [45, 48, 52, 55]], 67.3, 82.0, 16 * LOFI * 1, 0.15, 900, 0.004)
drums(67.3, 81.6, step=LOFI, mode='lofi')
add(mus, crackle(14.8), 67.3, 0.5)
# H 82–85.6 months pass: ticking (sfx) + pad
chords([[45, 52, 60]], 82.0, 85.7, 3.7, 0.12, 700)
# I 85.6–97 the shock / Diva losing trust: sad
chords([Am, F, Dm, Em], 85.6, 97.2, 2.9, 0.15, 800)
for k, m in enumerate([76, 74, 72, 71, 69, 72, 71, 69, 67, 64]):
    add(mus, verb(bell(m, 1.8, True), 0.55, 2.4, 0.8), 86.4 + k * 1.05, 0.11)
# J 97–112.4 sisters laugh: light, then sad
chords([C, G], 97.2, 100.3, 1.55, 0.11, 1500)
chords([Am, Em, F, Em], 104.0, 112.4, 2.1, 0.13, 750)
# K 112.4–115.4 silence + heartbeat (sfx)
# L 115.4–127 decision: build
chords([Am, F, C, G], 115.5, 127.0, 2.0, 0.13, 1000)
chords([Am, F, C, G], 119.5, 127.0, 2.0, 0.08, 2600)
drums(117.5, 124.5, mode='build'); bass([45, 41, 48, 43], 119.5, 124.5)
motif(HOOK, 121.5, 124.5, 2.0, 0.11)
# M 127 hook + N 130.4–138 outro
chords([[45, 52, 57, 64]], 127.0, 130.6, 3.6, 0.13, 600)
chords([C, G, Am, F], 130.4, 138.0, 1.9, 0.12, 1400)
motif(HOOK, 132.3, 137.0, 4.0, 0.09, True)

# ---------------------------------------------------------------- sfx
# transitions: soft whoosh on every shot change
for tt in [10, 22, 34, 44, 54, 62, 67, 72, 75.6, 85, 92, 97, 104, 108.2, 115, 124.2]:
    add(sfx, whoosh(0.7, 0.62, 250, 4200, 1.6), tt - 0.45, 0.16)
add(sfx, thump(), 4.42, 0.7); add(sfx, swish(0.3), 4.55, 0.25)
th = trailer_hit(0.7); add(sfx, th, 4.75, 0.45); add(sfx, crowd(2.6), 4.72, 0.4)
add(sfx, braam(55, 3.0), 7.15, 0.32); add(sfx, gold_chord([440, 554.4, 659.3, 880]), 7.3, 0.22); add(sfx, sparkle(), 7.4, 0.16)
for k in range(14): add(sfx, clap(), 20.8 + k * 0.1 + rng.uniform(0, 0.05), 0.18, rng.uniform(-0.6, 0.6))
add(sfx, crowd(1.6), 20.8, 0.15)
for tt in (29.3, 30.6, 32.0): add(sfx, notif(), tt, 0.3)
add(sfx, photo_slap(), 42.78, 0.5); add(sfx, sparkle(1.2, 16), 42.8, 0.2); add(sfx, gold_chord([523.3, 659.3, 784]), 42.85, 0.14)
for tt, f in ((49.2, 1.0), (50.5, 1.12), (51.7, 1.26)): add(sfx, bloop(420 * f, 1150 * f), tt, 0.35)
add(sfx, photo_slap(), 52.8, 0.4); add(sfx, sparkle(1.0, 10), 52.85, 0.14)
add(sfx, tape_stop(), 59.0, 0.35); h2 = trailer_hit(0.9); add(sfx, reverse_of(h2, 0.6), 59.0, 0.2); add(sfx, h2, 59.6, 0.5)
add(sfx, braam(41.2, 3.2), 62.0, 0.3)
add(sfx, bleeps(12, 72), 67.7, 0.08); add(sfx, bleeps(8, 79), 69.6, 0.07)
for tt in (72.1, 73.1, 74.1): add(sfx, swish(0.25), tt, 0.14)
for k in range(5): add(sfx, clock_tick(k % 2 == 0), 79.6 + k * 0.5, 0.18)
# months: accelerating clock + page flips + riser
tt = 82.2; k = 0
while tt < 85.4: add(sfx, clock_tick(k % 2 == 0), tt, 0.22); tt += max(0.12, 0.42 - k * 0.025); k += 1
for k in range(6): add(sfx, page_flip(), 82.4 + k * 0.45, 0.16)
add(sfx, riser(1.6, 110, 660), 84.0, 0.18)
add(sfx, trailer_hit(0.4, crack=False), 86.0, 0.3)
add(sfx, sad_wah(), 100.6, 0.13)
for k in range(4): add(sfx, heartbeat(), 112.5 + k * 0.85, 0.38)
add(sfx, photo_slap(), 120.9, 0.45); add(sfx, tick(1900), 120.95, 0.2)
add(sfx, photo_slap(), 122.7, 0.45); add(sfx, tick(2300), 122.75, 0.2)
add(sfx, riser(2.4, 110, 880), 124.6, 0.3)
h3 = trailer_hit(1.0); add(sfx, reverse_of(h3, 0.8), 126.2, 0.25); add(sfx, h3, 127.0, 0.6); add(sfx, braam(55, 3.2), 127.0, 0.3)
add(sfx, gold_chord([440, 554.4, 659.3, 880, 1108.7]), 130.5, 0.24); add(sfx, sparkle(2.0, 30), 130.6, 0.18)

def finish(x, fo=1.6):
    x = sat(x * 0.9, 1.15); n = int(0.2 * SR); x[:n] *= np.linspace(0, 1, n)[:, None]
    m = int(fo * SR); x[-m:] *= np.linspace(1, 0, m)[:, None]; return x - x.mean(0)
write_wav('audio/ep1_music.wav', norm(finish(mus), 0.89))
write_wav('audio/ep1_sfx.wav', norm(finish(sfx, 0.5), 0.89))
print('ep1 score ok')
