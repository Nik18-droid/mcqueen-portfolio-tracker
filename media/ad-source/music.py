"""Original 30s soundtrack for the McQueen ad, synthesized from scratch (no samples, no copyright)."""
import wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
DUR = 30.5
N = int(SR * DUR)
rng = np.random.default_rng(7)
BPM = 120
BEAT = 60 / BPM
L = np.zeros(N)
R = np.zeros(N)
side = np.ones(N)


def tt(d):
    return np.arange(int(SR * d)) / SR


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    L[i:i + len(sig)] += sig * gain * (1 - max(pan, 0))
    R[i:i + len(sig)] += sig * gain * (1 + min(pan, 0))


def filt(x, kind, f):
    sos = butter(2, f, btype=kind, fs=SR, output="sos")
    return sosfilt(sos, x)


def note(n):  # midi to Hz
    return 440 * 2 ** ((n - 69) / 12)


def saw(f, d, detune=0.0):
    t = tt(d)
    ph = (f * (1 + detune)) * t + rng.random()
    return 2 * (ph % 1) - 1


# ---------- instruments
def kick():
    t = tt(0.45)
    f = 45 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7) + 0.3 * rng.standard_normal(len(t)) * np.exp(-t * 300)


def clap():
    t = tt(0.25)
    n = filt(rng.standard_normal(len(t)), "bandpass", [900, 3500])
    env = np.exp(-t * 18) * (1 + 0.6 * np.exp(-((t - 0.012) ** 2) / 1e-5))
    return n * env * 0.9 + 0.25 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)


def hat(open_=False):
    t = tt(0.25 if open_ else 0.06)
    n = filt(rng.standard_normal(len(t)), "highpass", 7000)
    return n * np.exp(-t * (14 if open_ else 70))


def pluck(f, d=0.22):
    t = tt(d)
    x = 0.6 * saw(f, d) + 0.4 * np.sign(np.sin(2 * np.pi * f * t))
    x = filt(x, "lowpass", 3200)
    return x * np.exp(-t * 14)


def bassnote(f, d):
    t = tt(d)
    x = saw(f, d) * 0.7 + np.sin(2 * np.pi * f / 2 * t) * 0.8
    x = filt(x, "lowpass", 420)
    env = np.minimum(1, t / 0.005) * np.exp(-t * 3)
    return x * env


def supersaw(fs, d, cut=2600):
    x = sum(saw(f, d, dt) for f in fs for dt in (-0.012, -0.005, 0, 0.006, 0.013))
    x = filt(x / (len(fs) * 5), "lowpass", cut)
    t = tt(d)
    return x * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)


def pad(fs, d):
    t = tt(d)
    x = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) for f in fs) / len(fs)
    return x * np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.5)


def impact(big=1.0):
    t = tt(2.2)
    boom = np.sin(2 * np.pi * (38 + 60 * np.exp(-t * 6)) * t) * np.exp(-t * 2.2)
    n = filt(rng.standard_normal(len(t)), "lowpass", 5000) * np.exp(-t * 5)
    return (boom * 1.1 + n * 0.45) * big


def whoosh(d=0.5, up=True):
    t = tt(d)
    n = rng.standard_normal(len(t))
    out = np.zeros_like(n)
    seg = 512
    for k in range(0, len(n), seg):
        frac = k / len(n)
        fc = 400 + (5000 if up else 2500) * (frac if up else 1 - frac)
        out[k:k + seg] = filt(n[k:k + seg + 0], "bandpass", [fc * 0.7, fc * 1.3])[: len(out[k:k + seg])]
    env = np.sin(np.pi * t / d) ** 2
    return out * env


def riser(d):
    t = tt(d)
    n = filt(rng.standard_normal(len(t)), "highpass", 1500)
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / d) ** 2) / SR)
    return (n * 0.5 + tone * 0.25) * (t / d) ** 2


def ding():
    t = tt(0.9)
    return (np.sin(2 * np.pi * 1318.5 * t) + 0.5 * np.sin(2 * np.pi * 1975.5 * t)) * np.exp(-t * 6)


def pop():
    t = tt(0.12)
    f = 500 + 900 * (t / 0.12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)


def click():
    t = tt(0.08)
    return (rng.standard_normal(len(t)) * np.exp(-t * 200) + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 80))


# ---------- arrangement
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
roots = [45, 41, 48, 43]
BAR = 4 * BEAT
DROP, END_GROOVE, OUTRO = 8.6, 27.4, 29.4


def chord_at(t):
    return int(((t - DROP) % (4 * BAR)) // BAR) if t >= DROP else int((t % (4 * BAR)) // BAR)


# intro pad + soft plucks 0..8.6
for b in range(5):
    c = chords[b % 4]
    add(pad([note(m) for m in c], BAR + 0.4), b * BAR, 0.34)
for k in range(int(6.0 / (BEAT / 2))):
    t0 = k * BEAT / 2
    c = chords[chord_at(t0)]
    add(pluck(note(c[k % 3] + 12)), t0, 0.22 * (0.7 + 0.3 * (t0 / 6)), pan=0.3 if k % 2 else -0.3)
    if t0 >= 1.0:
        add(hat(), t0 + BEAT / 4, 0.11)
for t0 in (1.5, 2.0):
    add(ding(), t0, 0.4)
for k in range(12):  # soft pulse kick in the intro
    add(kick(), k * BEAT, 0.45)
for t0 in (3.25, 3.85, 4.5, 5.2):
    add(pop(), t0, 0.55)
for t0 in np.arange(0.5, 1.6, 0.22):
    add(click(), t0, 0.08)

# tension 6.0 .. 8.6
add(impact(0.9), 6.0, 0.8)
for k in range(int(2.6 / (BEAT / 2))):
    t0 = 6.0 + k * BEAT / 2
    add(bassnote(note(33), BEAT / 2), t0, 0.5)
    add(kick(), t0, 0.5 if k % 2 == 0 else 0.0)
add(riser(2.6), 6.0, 0.35)
for k in range(16):  # snare roll
    t0 = 7.6 + k * (1.0 / 16)
    add(clap()[: int(SR * 0.08)], t0, 0.12 + 0.3 * k / 16)

# drop groove 8.6 .. 27.4
add(impact(1.2), DROP, 1.0)
t0 = DROP
beat_i = 0
while t0 < END_GROOVE - 1e-6:
    ci = chord_at(t0)
    breakdown = 24.8 <= t0 < 25.8
    if not breakdown:
        add(kick(), t0, 0.95)
        i = int(t0 * SR)
        j = min(N, i + int(0.22 * SR))
        side[i:j] = np.minimum(side[i:j], 1 - 0.55 * np.exp(-np.arange(j - i) / SR / 0.09))
    if beat_i % 2 == 1 and not breakdown:
        add(clap(), t0, 0.45)
    add(hat(), t0 + BEAT / 2, 0.14, pan=0.2)
    add(hat(), t0 + BEAT / 4, 0.06, pan=-0.2)
    add(hat(), t0 + 3 * BEAT / 4, 0.06, pan=-0.2)
    if beat_i % 4 == 3:
        add(hat(True), t0 + BEAT / 2, 0.08)
    for s in (0, 0.5):  # 8th note bass
        add(bassnote(note(roots[ci]), BEAT / 2), t0 + s * BEAT, 0.42)
    for s in range(4):  # 16th arp
        c = chords[ci]
        add(pluck(note(c[(beat_i * 4 + s) % 3] + 24), 0.16), t0 + s * BEAT / 4, 0.07, pan=0.35 if s % 2 else -0.35)
    t0 += BEAT
    beat_i += 1
for b in range(int((END_GROOVE - DROP) / BAR) + 1):
    st = DROP + b * BAR
    if st >= END_GROOVE:
        break
    d = min(BAR, END_GROOVE - st)
    sw = supersaw([note(m) for m in chords[b % 4]] + [note(chords[b % 4][0] + 12)], d)
    i = int(st * SR)
    add(sw * side[i:i + len(sw)] if i + len(sw) <= N else sw, st, 0.32)

# transitions
for t0 in (2.75, 10.55, 14.75, 18.35, 21.75, 24.55):
    add(whoosh(0.5), t0, 0.32)
add(click(), 25.55, 0.5)
add(impact(0.6), 25.6, 0.35)

# outro
add(impact(1.2), END_GROOVE, 1.0)
for k, t0 in enumerate((27.5, 27.85, 28.2)):
    add(kick(), t0, 1.0)
    add(clap(), t0, 0.5)
    add(supersaw([note(m + 12) for m in (57, 64, 69)], 0.3, 3500), t0, 0.35)
add(pad([note(m) for m in (57, 60, 64, 69)], 2.6), 28.4, 0.3)
add(supersaw([note(m) for m in (45, 57, 60, 64)], 2.0, 1800), 28.4, 0.3)
add(ding(), 29.0, 0.25)

# ---------- master
mix = np.stack([L, R])
ir_t = tt(1.2)
ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 4.5)
ir = filt(ir, "lowpass", 6000) * 0.04
wet = np.stack([fftconvolve(mix[0], ir)[:N], fftconvolve(mix[1], ir[::-1].copy())[:N]])
mix = mix + wet * 0.35
fade = np.ones(N)
fs = int(29.3 * SR)
fade[fs:] = np.linspace(1, 0, N - fs) ** 1.5
fade[: int(0.05 * SR)] = np.linspace(0, 1, int(0.05 * SR))
mix *= fade
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.6) / np.tanh(1.6) * 0.89
pcm = (mix.T * 32767).astype(np.int16)
with wave.open("music.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("music.wav written", N / SR, "s")
