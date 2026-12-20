# Score + sound design for "Diff — Episode 1" full 9:00 cut, driven by audio/ep1full/timeline.json. Fully synthesised.
import numpy as np
from functools import lru_cache
from sfxlib import (SR, T, st, add, norm, sat, svf, verb, fm_bell, write_wav, rng, trailer_hit, reverse_of,
                    braam, whoosh, riser, gold_chord, sparkle, tick, bloop, notif, photo_slap, warm_swell, swish)

D = 540.0; N = int(SR * D)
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

import json
TLJ = json.load(open('audio/ep1full/timeline.json'))
C, G, Am, F, Em, Dm = [60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60], [52, 55, 59], [50, 53, 57]
HOOK = [(0, 76), (2, 79), (4, 84), (6, 83), (8, 79), (10, 76), (12, 74), (14, 76)]
LOFI = 60 / 85 / 4
SADB = [76, 74, 72, 71, 69, 72, 71, 69, 67, 64]
def bells(t0, t1, notes, step=1.0, g=0.09):
    k = 0; t = t0
    while t < t1 - 1.0: add(mus, verb(bell(notes[k % len(notes)], 1.8, True), 0.55, 2.4, 0.8), t, g, (-0.3, 0.3)[k % 2]); t += step; k += 1
def mood(m, a, b):
    if b - a < 0.5: return
    if m == 'tense':
        chords([[45, 52, 57]], a, b, b - a, 0.14, 450)
    elif m == 'hope':
        chords([C, G, Am, F], a, b, 2.0, 0.11, 1100); motif(HOOK, a, b - 1, 2.0, 0.07); drums(a + 0.4, b - 0.3, mode='build', g=0.5)
    elif m == 'warm':
        chords([C, F, G, C], a, b, 2.2, 0.11, 1500); drums(a, b - 0.4, step=0.1375, mode='light', g=0.7); bass([48, 53, 55, 48], a, b - 0.4, 2.2, 0.3)
    elif m == 'thought':
        chords([Am, F, Dm, Em], a, b, 2.0, 0.12, 800)
    elif m == 'mystery':
        chords([Am, [53, 57, 64]], a, b, 2.5, 0.13, 650); bells(a + 0.3, b, [69, 72, 76, 74, 72, 69, 71, 64], 1.1, 0.08)
    elif m == 'rewind':
        chords([[45, 52, 60]], a, b, b - a, 0.1, 700)
    elif m == 'hopeful':
        chords([F, G, Am, C], a, b, 2.2, 0.12, 1300); motif([(0, 72), (4, 76), (8, 79), (12, 84)], a + 4, b - 1, 2.2, 0.06, True)
    elif m == 'beat':
        drums(a, b); bass([45, 41, 48, 43], a, b); chords([Am, F, C, G], a, b, 2.0, 0.10, 1900); motif(HOOK, a + 2, b - 0.5, 2.0, 0.09)
    elif m == 'lofi':
        chords([[50, 53, 57, 60], [45, 48, 52, 55]], a, b, 16 * LOFI, 0.13, 900, 0.004); drums(a, b - 0.3, step=LOFI, mode='lofi', g=0.75); add(mus, crackle(b - a), a, 0.4)
    elif m == 'school':
        chords([C, G], a, b, 1.8, 0.10, 1500); drums(a, b - 0.3, mode='light', g=0.6)
    elif m == 'dark':
        chords([[45, 52, 57]], a, b, b - a, 0.15, 450)
    elif m == 'sad':
        chords([Am, F, Dm, Em], a, b, 2.6, 0.13, 800); bells(a + 1.0, b, SADB, 1.3, 0.07)
    elif m == 'shock':
        chords([Am, F], a, b, 2.5, 0.13, 700); bells(a + 0.5, b, SADB[:6], 1.2, 0.08)
    elif m == 'light':
        chords([C, G], a, b, 1.6, 0.10, 1500)
    elif m == 'build':
        chords([Am, F, C, G], a, b, 2.0, 0.12, 1000); chords([Am, F, C, G], a + (b - a) * 0.4, b, 2.0, 0.07, 2600)
        drums(a + (b - a) * 0.35, b - 0.3, mode='build'); bass([45, 41, 48, 43], a + (b - a) * 0.5, b - 0.3)
    elif m == 'epic':
        drums(a, b - 0.4); bass([45, 41, 48, 43], a, b - 0.4); chords([Am, F, C, G], a, b, 2.0, 0.12, 2200); motif(HOOK, a, b - 0.6, 2.0, 0.11)
    elif m == 'rise':
        chords([C, G, Am, F], a, b, 2.0, 0.11, 1400); motif(HOOK, a + 2, b - 1, 4.0, 0.08, True); drums(a + 4, b - 0.5, mode='light', g=0.6)
    elif m == 'outro':
        chords([C, G, Am, F], a, b, 1.8, 0.11, 1400); motif(HOOK, a + 1, b - 2, 4.0, 0.08, True)
L = {l['f']: l for l in TLJ['lines']}
le = lambda k: L[k]['t'] + L[k]['d']
for s in TLJ['scenes']:
    a, b, m, i = s['t0'], s['t1'], s['mood'], s['id']
    if i == '1.3': mood('warm', a, L['1.3_10']['t'] - 0.3); mood('thought', L['1.3_10']['t'] - 0.3, b)
    elif i == '3.2': mood('school', a, L['3.2_02']['t']); mood('dark', L['3.2_02']['t'], b)
    elif i == '3.3': mood('lofi', a, L['3.3_06']['t'] - 0.4); chords([[45, 52, 60]], L['3.3_06']['t'] - 0.4, b, b - L['3.3_06']['t'] + 0.4, 0.11, 700)
    elif i == '4.3': mood('light', a, L['4.3_03']['t']); mood('sad', L['4.3_03']['t'], L['4.3_03']['t'] + L['4.3_03']['d']); mood('sad', L['4.3_05']['t'] - 0.5, b)
    elif i == '4.4': mood('build', a, le('4.4_01') + 0.2); mood('epic', le('4.4_01') + 0.2, b)
    elif i == '5.1': mood('rise', a, b)
    else: mood(m, a, b)
# ---------------- sfx
for img, t0 in TLJ['SH']:
    if t0 > 1: add(sfx, whoosh(0.7, 0.62, 250, 4200, 1.6), t0 - 0.45, 0.1)
for t0, t1, ty, tx in TLJ['OV']:
    if ty == 'title': add(sfx, braam(55, 2.6), t0, 0.28); add(sfx, gold_chord([440, 554.4, 659.3, 880]), t0 + 0.15, 0.2); add(sfx, sparkle(), t0 + 0.25, 0.14)
    elif ty == 'goal': add(sfx, trailer_hit(0.7), t0, 0.4); add(sfx, crowd(2.6), t0 - 0.05, 0.35)
    elif ty in ('num',): add(sfx, notif(), t0, 0.26)
    elif ty in ('pill', 'counter'): add(sfx, bloop(), t0, 0.28)
    elif ty in ('comic', 'bubble', 'id', 'caption'): add(sfx, photo_slap(), t0, 0.3); add(sfx, sparkle(1.0, 10), t0 + 0.05, 0.1)
    elif ty == 'never': add(sfx, tape_stop(), t0 - 0.6, 0.28); add(sfx, trailer_hit(0.9), t0, 0.42)
    elif ty == 'ray': add(sfx, photo_slap(), t0, 0.4); add(sfx, sparkle(1.2, 16), t0 + 0.05, 0.16); add(sfx, gold_chord([523.3, 659.3, 784]), t0 + 0.1, 0.12)
    elif ty == 'part': add(sfx, whoosh(0.9, 0.5, 200, 5000, 1.4), t0 - 0.2, 0.25); add(sfx, gold_chord([440, 554.4, 659.3]), t0 + 0.3, 0.14)
    elif ty == 'next': add(sfx, riser(1.6, 110, 660), t0 - 0.4, 0.18); add(sfx, trailer_hit(0.5, crack=False), t0 + 1.2, 0.3)
    elif ty in ('k1', 'k2'): add(sfx, photo_slap(), t0, 0.42); add(sfx, tick(2100), t0 + 0.05, 0.2)
    elif ty == 'hook': h = trailer_hit(1.0); add(sfx, reverse_of(h, 0.7), t0 - 0.7, 0.22); add(sfx, h, t0, 0.5); add(sfx, braam(55, 2.4), t0, 0.24)
    elif ty == 'zzz': add(sfx, swish(0.3), t0, 0.1)
for a, b in TLJ['HEART']:
    t = a + 0.3
    while t < b - 0.5: add(sfx, heartbeat(), t, 0.3); t += 0.9
for t0, t1, words in TLJ['WORDS']:
    t = t0; k = 0
    while t < t1 - 0.3: add(sfx, clock_tick(k % 2 == 0), t, 0.15); t += max(0.16, 0.5 - k * 0.02); k += 1
    for k in range(6): add(sfx, page_flip(), t0 + 0.3 + k * 0.6, 0.1)
add(sfx, gold_chord([440, 554.4, 659.3, 880, 1108.7]), TLJ['OUTRO'] + 0.2, 0.22); add(sfx, sparkle(2.0, 30), TLJ['OUTRO'] + 0.3, 0.16)
def finish(x, fo=2.0):
    x = sat(x * 0.9, 1.15); n = int(0.2 * SR); x[:n] *= np.linspace(0, 1, n)[:, None]
    m = int(fo * SR); x[-m:] *= np.linspace(1, 0, m)[:, None]; return x - x.mean(0)
write_wav('audio/ep1full_music.wav', norm(finish(mus), 0.89))
write_wav('audio/ep1full_sfx.wav', norm(finish(sfx, 0.5), 0.89))
print('ep1full score ok')
