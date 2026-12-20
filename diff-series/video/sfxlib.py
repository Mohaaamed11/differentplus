# different+ sound library: synthesis helpers and sound designs shared by the reel scripts.
# Everything is synthesised here (no samples, no copyrighted audio).
import numpy as np, wave
SR = 44100
rng = np.random.default_rng(2026)

# ---------------------------------------------------------------- helpers
def T(d): return np.arange(int(d * SR)) / SR
def norm(x, p=1.0): return x / (np.abs(x).max() + 1e-12) * p
def st(x, w=0.0):
    """mono -> stereo with optional width via tiny delay."""
    if x.ndim == 2: return x
    dl = int(w * 0.012 * SR)
    r = np.concatenate([np.zeros(dl), x])[:len(x)] if dl else x
    return np.stack([x, r], 1)

def add(buf, sig, t, g=1.0, pan=0.0):
    """Mix mono/stereo sig into stereo buffer buf at time t (seconds)."""
    sig = st(sig) * g; N = len(buf)
    i = int(round(t * SR))
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig))
    if j <= i: return
    s = sig[:j - i].copy()
    s[:, 0] *= min(1, 1 - pan); s[:, 1] *= min(1, 1 + pan)
    buf[i:j] += s

def write_wav(name, buf):
    with wave.open(name, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype('<i2').tobytes())

def svf(x, fc, Q=0.7, mode='bp'):
    """Zavalishin TPT state-variable filter; fc can be an array (sweeps)."""
    fc = np.clip(np.broadcast_to(np.asarray(fc, float), x.shape), 20, 0.45 * SR)
    g = np.tan(np.pi * fc / SR); k = 1.0 / Q
    a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2
    y = np.empty_like(x); ic1 = ic2 = 0.0
    m = {'bp': 0, 'lp': 1, 'hp': 2}[mode]
    for n in range(len(x)):
        v3 = x[n] - ic2
        v1 = a1[n] * ic1 + a2[n] * v3
        v2 = ic2 + a2[n] * ic1 + a3[n] * v3
        ic1 = 2 * v1 - ic1; ic2 = 2 * v2 - ic2
        y[n] = v1 if m == 0 else (v2 if m == 1 else x[n] - k * v1 - v2)
    return y

def fftconv(a, b):
    n = len(a) + len(b) - 1; L = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(a, L) * np.fft.rfft(b, L), L)[:n]

_ir_cache = {}
def hall_ir(dur=2.6, bright=1.0):
    """Stereo hall impulse response: early reflections + 3-band exponentially decaying noise."""
    key = (dur, bright)
    if key in _ir_cache: return _ir_cache[key]
    t = T(dur); chans = []
    for ch in range(2):
        nz = rng.standard_normal(len(t))
        low = svf(nz, 400, 0.7, 'lp'); high = svf(nz, 3500 * bright, 0.7, 'hp'); mid = nz - low - high
        ir = (low * np.exp(-t * 6.9 / dur) + mid * np.exp(-t * 6.9 / (dur * 0.8)) +
              high * 0.7 * np.exp(-t * 6.9 / (dur * 0.35)))
        ir[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
        for k in range(10):                                   # early reflections
            d = int(rng.uniform(0.006, 0.07) * SR); ir[d] += rng.uniform(-1, 1) * 3
        chans.append(ir / np.sqrt((ir ** 2).sum()))
    _ir_cache[key] = chans
    return chans

def verb(x, wet=0.3, dur=2.6, bright=1.0, pre=0.015):
    x = x if x.ndim == 1 else x.mean(1)
    irs = hall_ir(dur, bright); p = int(pre * SR); outs = []
    for ir in irs:
        w = fftconv(x, ir); w = np.concatenate([np.zeros(p), w])
        dry = np.pad(x, (0, len(w) - len(x)))
        outs.append(dry * (1 - wet) + w * wet * 2.2)
    return np.stack(outs, 1)

def sat(x, drive=2.0): return np.tanh(drive * x) / np.tanh(drive)

# ---------------------------------------------------------------- designs
def trailer_hit(size=1.0, sub=True, crack=True):
    """Layered cinematic hit: sub drop + punch + taiko body + crack + anvil tail, in a hall."""
    d = 3.0; t = T(d)
    layers = np.zeros(len(t))
    if sub:
        f = 34 + 56 * np.exp(-t * 5)
        layers += 1.0 * sat(np.sin(2 * np.pi * np.cumsum(f) / SR), 1.6) * np.exp(-t * 1.4)
    f = 48 + 190 * np.exp(-t * 38)
    layers += 0.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)            # punch
    body = svf(rng.standard_normal(len(t)), 140, 2.0, 'bp') * np.exp(-t * 7) * 2.5
    layers += 0.6 * body + 0.35 * np.sin(2 * np.pi * 92 * t) * np.exp(-t * 8)          # taiko body
    if crack:
        cr = svf(rng.standard_normal(len(t)), 2600, 0.8, 'hp') * np.exp(-t * 45)
        layers += 0.45 * size * cr
    # anvil / metallic tail (inharmonic FM)
    I = 3.2 * np.exp(-t * 2.5)
    anvil = np.sin(2 * np.pi * 311 * t + I * np.sin(2 * np.pi * 311 * 1.414 * t)) * np.exp(-t * 2.2)
    layers += 0.16 * size * anvil
    layers = sat(norm(layers), 1.3)
    tail = verb(layers, wet=0.28 + 0.12 * size, dur=2.8, bright=0.8)
    sublayer = np.zeros_like(tail)
    return norm(tail, 1.0)

def reverse_of(sig, d=0.9):
    """'Suck-back': the hit's own reverb tail reversed, ending exactly where the hit starts."""
    m = sig if sig.ndim == 1 else sig.mean(1)
    seg = m[int(0.05 * SR):int((0.05 + d) * SR)][::-1].copy()
    seg *= np.linspace(0, 1, len(seg)) ** 2
    return st(norm(seg), 0.6)

def braam(root=55.0, d=2.4):
    """Brassy trailer 'braam': detuned saw cluster through an opening/closing low-pass."""
    t = T(d); y = np.zeros(len(t))
    for f0, g in [(root, 1), (root * 2, 0.8), (root * 1.4983, 0.6), (root * 3, 0.35)]:
        for det in (-9, 0, 9):
            f = f0 * 2 ** (det / 1200); ph = 2 * np.pi * f * t + rng.uniform(0, 6)
            nh = int(7000 / f)
            y += g * sum(np.sin(h * ph) / h for h in range(1, nh + 1, 1 if nh < 60 else 1)) / 3
    env = np.minimum(1, t / 0.04) * np.exp(-t * 1.1)
    fc = 180 + 2600 * np.exp(-t * 2.2) * np.minimum(1, t / 0.12)
    y = svf(norm(y) * env, fc, 1.1, 'lp')
    return norm(verb(sat(norm(y), 1.8), 0.35, 3.0, 0.7), 1.0)

def whoosh(d=0.6, pk=0.62, f0=300, f1=6000, Q=2.2):
    """Resonant noise sweep + air, bell-shaped, panning across; peak at pk*d."""
    t = T(d); p = t / d
    env = np.where(p < pk, (p / pk) ** 2.4, np.exp(-((p - pk) / (1 - pk)) * 4.5))
    fc = f0 * (f1 / f0) ** np.where(p < pk, p / pk, 1 - 0.35 * (p - pk) / (1 - pk))
    nz = rng.standard_normal(len(t))
    y = svf(nz, fc, Q, 'bp') * 1.6 + svf(nz, fc * 1.8, 0.7, 'hp') * 0.25
    y = norm(y * env)
    pan = np.clip((p - 0.5) * 1.6, -1, 1)
    out = np.stack([y * np.sqrt((1 - pan) / 2), y * np.sqrt((1 + pan) / 2)], 1) * 1.4
    return out

def riser(d=1.4, f0=110, f1=880):
    """Shepard-ish tonal riser + resonant noise sweep + accelerating pulse."""
    t = T(d); p = t / d; y = np.zeros(len(t))
    for oc in range(4):
        f = f0 * 2 ** oc * (f1 / f0) ** (p ** 1.5)
        w = np.exp(-((np.log2(f) - np.log2(440)) ** 2) / 2.0)           # loudest around 440
        ph = 2 * np.pi * np.cumsum(f) / SR
        y += w * (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph))
    nz = svf(rng.standard_normal(len(t)), 500 * (16 ** p), 3.0, 'bp')
    pulse = 0.65 + 0.35 * np.sin(2 * np.pi * np.cumsum(5 + 30 * p ** 2) / SR)
    y = (norm(y) * 0.7 + norm(nz) * 0.5) * p ** 2.6 * pulse
    return norm(verb(y, 0.25, 1.5, 1.2), 1.0)

def fm_bell(f, d=2.2, ratio=1.4, I0=4.0, dec=1.8):
    t = T(d); I = I0 * np.exp(-t * dec * 1.5)
    y = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * ratio * t)) * np.exp(-t * dec)
    return y * np.minimum(1, t / 0.002)

def gold_chord(freqs, d=2.6, dec=1.6, strum=0.035, wet=0.45):
    y = np.zeros(int((d + strum * len(freqs)) * SR))
    for k, f in enumerate(freqs):
        b = fm_bell(f, d, 3.5, 2.2, dec) * 0.6 + fm_bell(f * 2, d, 1.4, 1.5, dec * 1.6) * 0.25
        i = int(k * strum * SR); y[i:i + len(b)] += b
    return norm(verb(norm(y), wet, 2.6, 1.3), 1.0)

def sparkle(d=1.6, n=24, lo=2500, hi=7500):
    y = np.zeros(int(d * SR)); out = np.zeros((len(y), 2))
    for k in range(n):
        s0 = rng.uniform(0, d * 0.55); f = rng.uniform(lo, hi)
        g = fm_bell(f, 0.35, 2.0, 1.2, 14) * (1 - s0 / d) ** 1.5
        i = int(s0 * SR); pan = rng.uniform(-0.9, 0.9); L = min(len(g), len(y) - i)
        out[i:i + L, 0] += g[:L] * (1 - max(0, pan)); out[i:i + L, 1] += g[:L] * (1 + min(0, pan))
    w = verb(out.mean(1), 0.55, 2.0, 1.4)[:len(out)]
    return norm(out * 0.6 + w * 0.7, 1.0)

def tick(f=2600):
    """Metallic counter tick: click + short inharmonic ping."""
    t = T(0.06)
    ping = sum(a * np.sin(2 * np.pi * f * m * t) for m, a in [(1, 1), (2.32, .45), (4.25, .2)]) * np.exp(-t * 90)
    clk = svf(rng.standard_normal(len(t)), 4500, 1.5, 'bp') * np.exp(-t * 600) * 2
    return norm(ping + clk)

def bloop(f0=420, f1=1150):
    """Rounded UI pop: fast upward pitch glide, soft body."""
    t = T(0.16); f = f1 - (f1 - f0) * np.exp(-t * 70)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) * np.minimum(1, t / 0.003)
    return norm(verb(y, 0.18, 0.9, 1.2), 1.0)

def notif():
    """Message notification: two soft FM notes."""
    a = fm_bell(1046.5, 0.25, 2.0, 0.8, 18); b = fm_bell(1568, 0.6, 2.0, 0.8, 9)
    y = np.zeros(len(a) // 2 + len(b)); y[:len(a)] += a; y[len(a) // 2:] += b
    return norm(verb(y, 0.25, 1.2, 1.2), 1.0)

def photo_slap():
    t = T(0.2)
    y = svf(rng.standard_normal(len(t)), 1800, 0.9, 'bp') * np.exp(-t * 55) * 1.3 + \
        np.sin(2 * np.pi * np.cumsum(70 + 120 * np.exp(-t * 60)) / SR) * np.exp(-t * 25)
    return norm(verb(y, 0.15, 0.8, 1.0), 1.0)

def warm_swell(freqs=(220, 277.2, 329.6, 440), d=2.2):
    """Soft pad swell for the support scene (no hard hits)."""
    t = T(d); y = np.zeros(len(t))
    for f in freqs:
        for det in (-6, 6):
            y += np.sin(2 * np.pi * f * 2 ** (det / 1200) * t) + 0.25 * np.sin(4 * np.pi * f * t)
    env = np.sin(np.pi * np.minimum(1, t / d)) ** 1.6
    return norm(verb(norm(y) * env, 0.5, 2.6, 0.9), 1.0)

def glide_up(d=1.7, f0=330, f1=990):
    t = T(d); p = t / d; f = f0 * (f1 / f0) ** (p ** 1.3)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(np.pi * p) ** 1.2) * (0.6 + 0.4 * p)
    return norm(verb(y, 0.45, 2.0, 1.2), 1.0)

def swish(d=0.3): return whoosh(d, 0.4, 1500, 9000, 1.2)

