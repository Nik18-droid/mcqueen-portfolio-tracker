"""Original 30s soundtrack for the McQueen ad, synthesized from scratch (no samples, no copyright).
Act 1 (0 to 8.6s): the problem. Tense, A minor, ticking clock, heartbeat, dissonant strings.
Act 2 (8.6 to 30s): the solution. Bright, jolly C major, ukulele, marimba hook, claps, whistle.
"""
import wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
DUR = 30.5
N = int(SR * DUR)
rng = np.random.default_rng(11)
BEAT = 0.5  # 120 BPM
BAR = 4 * BEAT
L = np.zeros(N)
R = np.zeros(N)
DROP = 8.6


def tt(d):
    return np.arange(int(SR * d)) / SR


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i < 0:
        return
    sig = sig[: N - i]
    L[i:i + len(sig)] += sig * gain * (1 - max(pan, 0))
    R[i:i + len(sig)] += sig * gain * (1 + min(pan, 0))


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, btype=kind, fs=SR, output="sos"), x)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def saw(f, d, detune=0.0):
    ph = (f * (1 + detune)) * tt(d) + rng.random()
    return 2 * (ph % 1) - 1


def env(d, a=0.01, r=0.1):
    t = tt(d)
    return np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (d - t) / r))


# ================= ACT 1 instruments (tense)
def tick(hi=True):
    t = tt(0.05)
    f = 2600 if hi else 1900
    return (np.sin(2 * np.pi * f * t) * 0.7 + filt(rng.standard_normal(len(t)), "highpass", 3000) * 0.4) * np.exp(-t * 120)


def heartbeat():
    t = tt(0.35)
    f = 40 + 50 * np.exp(-t * 20)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def drone(f, d):
    t = tt(d)
    x = saw(f, d, -0.004) + saw(f, d, 0.005) + 0.6 * saw(f * 1.5, d)
    x = filt(x, "lowpass", 380)
    trem = 0.75 + 0.25 * np.sin(2 * np.pi * 4 * t)
    return x * trem * env(d, 0.8, 0.6) * 0.5


def string_note(f, d):
    t = tt(d)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t)
    ph = np.cumsum(f * vib) / SR
    x = sum((2 * ((ph * (1 + dt) + rng.random()) % 1) - 1) for dt in (-0.006, 0, 0.007))
    return filt(x / 3, "lowpass", 1600) * env(d, 0.05, 0.08)


def uhoh():  # minor "notification" two-note
    out = np.zeros(int(SR * 0.6))
    for k, m in enumerate((76, 75)):
        t = tt(0.35)
        s = (np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(2 * np.pi * hz(m) * 3 * t)) * np.exp(-t * 9)
        i = int(k * 0.14 * SR)
        out[i:i + len(s)] += s[: len(out) - i]
    return out


def pop_low():
    t = tt(0.12)
    f = 300 + 500 * (t / 0.12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)


def stab(ms, d=0.5):  # dissonant cluster stab
    t = tt(d)
    x = sum(saw(hz(m), d, dt) for m in ms for dt in (-0.008, 0.008))
    return filt(x / (2 * len(ms)), "lowpass", 2400) * np.exp(-t * 5)


def fall_tone(d=0.45):
    t = tt(d)
    f = 900 * np.exp(-t * 3.2)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.005, 0.15)


def teletype():
    t = tt(0.03)
    return filt(rng.standard_normal(len(t)), "bandpass", [2000, 6000]) * np.exp(-t * 200)


def shimmer_up(d):  # eerie rise for the floating eyes
    out = np.zeros(int(SR * d) + SR)
    notes = [69, 72, 76, 79, 81, 84, 88, 91]
    for k, m in enumerate(notes):
        t = tt(0.5)
        s = np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 7)
        i = int(k * d / len(notes) * SR)
        out[i:i + len(s)] += s
    return out


def reverse_suck(d):
    t = tt(d)
    n = filt(rng.standard_normal(len(t)), "bandpass", [600, 6000])
    return n * (t / d) ** 3


def impact(big=1.0, d=2.0):
    t = tt(d)
    boom = np.sin(2 * np.pi * (36 + 60 * np.exp(-t * 6)) * t) * np.exp(-t * 2.5)
    n = filt(rng.standard_normal(len(t)), "lowpass", 4000) * np.exp(-t * 6)
    return (boom + n * 0.35) * big


# ================= ACT 2 instruments (bright)
def kick():
    t = tt(0.35)
    f = 50 + 100 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def clap():
    t = tt(0.22)
    n = filt(rng.standard_normal(len(t)), "bandpass", [1000, 4000])
    e = np.exp(-t * 20) * (1 + 0.6 * np.exp(-((t - 0.012) ** 2) / 1e-5))
    return n * e


def shaker():
    t = tt(0.07)
    return filt(rng.standard_normal(len(t)), "highpass", 6000) * np.minimum(1, t / 0.01) * np.exp(-t * 60)


_ks = {}


def ks_pluck(f, d=0.6, bright=0.5):  # Karplus-Strong ukulele, cached per pitch
    key = (round(f, 2), d, bright)
    if key in _ks:
        return _ks[key]
    n = int(SR * d)
    p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    if p > 20:
        buf = filt(buf, "lowpass", 2000 + 4000 * bright)
    out = np.zeros(n)
    for i in range(n):
        j = i % p
        out[i] = buf[j]
        buf[j] = 0.5 * (buf[j] + buf[(j + 1) % p]) * 0.996
    _ks[key] = out
    return out


def marimba(f, d=0.7):
    t = tt(d)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 16) \
        + 0.12 * np.sin(2 * np.pi * f * 9.9 * t) * np.exp(-t * 40)
    return x * np.minimum(1, t / 0.002)


def glock(f, d=1.0):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 3.5)


def whistle(f, d):
    t = tt(d)
    vib = 1 + 0.012 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.15)
    x = np.sin(2 * np.pi * np.cumsum(f * vib) / SR)
    breath = filt(rng.standard_normal(len(t)), "bandpass", [f * 0.9, f * 1.1]) * 0.08
    return (x + breath) * env(d, 0.04, 0.06)


def bass(f, d):
    t = tt(d)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * saw(f, d)
    return filt(x, "lowpass", 900) * env(d, 0.005, 0.05) * np.exp(-t * 1.5)


def pad(ms, d):
    t = tt(d)
    x = sum(np.sin(2 * np.pi * hz(m) * t) + 0.25 * np.sin(2 * np.pi * 2 * hz(m) * t + 1) for m in ms) / len(ms)
    return x * env(d, 0.4, 0.4)


def sparkle(d=1.2):
    out = np.zeros(int(SR * d))
    for k in range(10):
        s = glock(hz(84 + int(rng.integers(0, 3)) * 4 + 12 * (k % 2)), 0.6) * 0.5
        i = int(rng.uniform(0, d - 0.6) * SR)
        out[i:i + len(s)] += s
    return out


def whoosh(d=0.5):
    t = tt(d)
    n = rng.standard_normal(len(t))
    out = np.zeros_like(n)
    seg = 512
    for k in range(0, len(n), seg):
        fc = 500 + 4000 * (k / len(n))
        out[k:k + seg] = filt(n[k:k + seg], "bandpass", [fc * 0.7, fc * 1.3])
    return out * np.sin(np.pi * t / d) ** 2


def click():
    t = tt(0.08)
    return rng.standard_normal(len(t)) * np.exp(-t * 200) + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 80)


def boing_up():
    t = tt(0.25)
    f = 300 + 900 * (t / 0.25) ** 0.7
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)


# ================= ACT 1: the problem (0 to 8.6)
add(drone(hz(33), 8.7), 0, 0.55)
for k in range(int(8.2 / BEAT)):
    add(tick(k % 2 == 0), k * BEAT, 0.22, pan=0.25 if k % 2 else -0.25)
for b in range(4):
    add(heartbeat(), b * BAR, 0.8)
    add(heartbeat(), b * BAR + 0.22, 0.55)
add(uhoh(), 1.4, 0.35)
add(uhoh(), 1.95, 0.35)
add(click(), 2.65, 0.45)
add(whoosh(0.45), 2.75, 0.3)
for t0 in (3.05, 3.55, 4.15, 4.7, 5.25):
    add(pop_low(), t0, 0.5)
pat = [45, 45, 46, 45]
for k in range(int(3.0 / (BEAT / 2))):
    add(string_note(hz(pat[k % 4]), BEAT / 2 * 0.9), 3.0 + k * BEAT / 2, 0.28)
add(string_note(hz(64), 3.0) * 0.5 + string_note(hz(65), 3.0) * 0.5, 3.0, 0.12)
add(shimmer_up(0.9), 5.6, 0.22)
add(boing_up(), 5.6, 0.18)
add(impact(0.8), 6.25, 0.6)
add(stab([57, 58, 64]), 6.25, 0.45)
for k in range(33):
    add(teletype(), 6.4 + k * (0.6 / 33), 0.18)
for k in range(int(1.95 / (BEAT / 2))):
    add(bass(hz(33), BEAT / 2 * 0.9), 6.25 + k * BEAT / 2, 0.5)
    if k % 2 == 0:
        add(heartbeat(), 6.25 + k * BEAT / 2, 0.6)
for k in range(3):
    add(fall_tone(), 7.2 + k * 0.12, 0.22, pan=(-0.4, 0, 0.4)[k])
add(stab([57, 60, 63], 0.6), 7.6, 0.35)
add(reverse_suck(0.4), 8.15, 0.45)

# ================= ACT 2: the solution (8.6 to 30)
CH = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]  # C G Am F
ROOT = [36, 43, 45, 41]
JINGLE = [(0.0, 72), (0.12, 76), (0.24, 79), (0.40, 84)]


def jingle(at, g=1.0):
    for dt, m in JINGLE:
        add(marimba(hz(m), 0.9), at + dt, 0.42 * g)
        add(glock(hz(m + 12), 1.2), at + dt, 0.14 * g)
    add(pad([60, 64, 67, 72], 2.0), at + 0.4, 0.25 * g)


add(impact(0.5, 1.2), DROP, 0.35)
jingle(DROP + 0.02)
add(sparkle(1.4), DROP + 0.1, 0.18)

GROOVE_START = DROP + 0.8
GROOVE_END = 27.2
MEL = [
    (0, 76, 1), (1, 79, 0.5), (1.5, 81, 0.5), (2, 79, 1), (3, 76, 1),
    (4, 74, 1), (5, 76, 0.5), (5.5, 74, 0.5), (6, 71, 1.5), (7.5, 67, 0.5),
    (8, 72, 1), (9, 76, 0.5), (9.5, 79, 0.5), (10, 81, 1), (11, 79, 1),
    (12, 77, 0.5), (12.5, 76, 0.5), (13, 74, 1), (14, 72, 2),
]
t0 = GROOVE_START
bi = 0
while t0 < GROOVE_END - 1e-6:
    ci = (bi // 4) % 4
    lock_break = 25.1 <= t0 < 25.6
    if not lock_break:
        if bi % 2 == 0:
            add(kick(), t0, 0.8)
        else:
            add(clap(), t0, 0.32, pan=0.1)
    for s in range(4):
        add(shaker(), t0 + s * BEAT / 4, 0.07 if s % 2 else 0.04, pan=0.3)
    add(bass(hz(ROOT[ci]), BEAT * 0.45), t0, 0.5)
    add(bass(hz(ROOT[ci] + 12), BEAT * 0.4), t0 + BEAT / 2, 0.35)
    for k, m in enumerate(CH[ci] + [CH[ci][0] + 12]):
        add(ks_pluck(hz(m), 0.5, 0.7), t0 + BEAT / 2 + k * 0.012, 0.13, pan=-0.3)
    bi += 1
    t0 += BEAT

phrase_len = 16 * BEAT
for rep in range(int((GROOVE_END - GROOVE_START) / phrase_len) + 1):
    base = GROOVE_START + rep * phrase_len
    for b, m, ln in MEL:
        at = base + b * BEAT
        if at >= GROOVE_END - 0.2:
            break
        if rep % 2 == 0:
            add(marimba(hz(m), max(0.4, ln * BEAT + 0.2)), at, 0.3, pan=0.15)
        if rep >= 1:
            add(whistle(hz(m), ln * BEAT * 0.92), at, 0.17 if rep % 2 else 0.1, pan=-0.1)
for k in range(int((GROOVE_END - GROOVE_START) / BAR) + 1):
    st = GROOVE_START + k * BAR
    if st >= GROOVE_END:
        break
    add(pad(CH[k % 4], min(BAR + 0.3, GROOVE_END - st + 0.3)), st, 0.12)

for t1 in (10.35, 14.55, 18.2, 21.55, 24.4):
    add(whoosh(0.5), t1, 0.22)
add(boing_up(), 10.85, 0.12)
for k in range(4):
    add(marimba(hz(72 + 4 * k), 0.4), 15.3 + k * 0.15, 0.18)
add(stab([62, 63], 0.3), 16.4, 0.12)
for k in range(6):
    add(glock(hz([72, 74, 76, 79, 81, 84][k]), 0.5), 20.27 + k * 0.17, 0.12)
add(click(), 25.45, 0.55)
add(glock(hz(88), 1.2), 25.5, 0.25)
add(impact(0.4, 1.0), 25.5, 0.25)
add(whoosh(0.55), 27.0, 0.3)

jingle(27.35, 1.2)
for k, at in enumerate((27.6, 27.95, 28.3)):
    add(kick(), at, 0.8)
    add(clap(), at, 0.3)
    add(marimba(hz((72, 76, 79)[k]), 0.6), at, 0.3)
for m in (48, 60, 64, 67, 72):
    add(ks_pluck(hz(m), 2.0, 0.6), 28.65 + (m - 48) * 0.004, 0.15)
add(pad([48, 60, 64, 67, 72, 76], 1.9), 28.65, 0.3)
add(bass(hz(36), 1.6), 28.65, 0.5)
add(sparkle(1.2), 28.8, 0.15)
add(glock(hz(96), 1.4), 29.3, 0.18)

# ================= master
mix = np.stack([L, R])
ir_t = tt(1.3)
ir = filt(rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 4), "lowpass", 6000) * 0.04
wet = np.stack([fftconvolve(mix[0], ir)[:N], fftconvolve(mix[1], ir[::-1].copy())[:N]])
mix = mix + wet * 0.4
dark = np.stack([filt(mix[0], "lowpass", 3500), filt(mix[1], "lowpass", 3500)])
blend = np.clip((np.arange(N) / SR - 8.0) / 0.6, 0, 1)
mix = dark * (1 - blend) + mix * blend
a, b = int(8.5 * SR), int(8.6 * SR)
mix[:, a:b] *= np.linspace(1, 0.3, b - a)
fade = np.ones(N)
fs = int(29.6 * SR)
fade[fs:] = np.linspace(1, 0, N - fs) ** 1.5
fade[: int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR))
mix *= fade
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.5) / np.tanh(1.5) * 0.89
pcm = (mix.T * 32767).astype(np.int16)
with wave.open("music.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("music.wav written", N / SR, "s")
