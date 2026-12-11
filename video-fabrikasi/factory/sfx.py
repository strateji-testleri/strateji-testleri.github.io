"""Ses tasarımı: tüm efektler, ambiyans ve müzik yatağı koddan sentezlenir (hazır örnek dosya yok).

Her fonksiyon 48 kHz mono float32 numpy dizisi döndürür.
"""
from __future__ import annotations

import numpy as np
from scipy import signal

SR = 48000


def _rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def _t(dur: float) -> np.ndarray:
    return np.arange(int(dur * SR)) / SR


def env_adsr(n: int, a=0.01, d=0.1, s=0.7, r=0.2) -> np.ndarray:
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([
        np.linspace(0, 1, a_n, endpoint=False),
        np.linspace(1, s, d_n, endpoint=False),
        np.full(s_n, s),
        np.linspace(s, 0, r_n),
    ])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def lowpass(x, fc, order=2):
    b, a = signal.butter(order, min(fc, SR / 2 - 100) / (SR / 2), 'low')
    return signal.lfilter(b, a, x)


def highpass(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), 'high')
    return signal.lfilter(b, a, x)


def bandpass(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], 'band')
    return signal.lfilter(b, a, x)


def sweep_filter(x: np.ndarray, f_start: float, f_end: float, q: float = 1.2, mode='bp') -> np.ndarray:
    """Zamanla değişen kesim frekanslı filtre (blok bazlı biquad) — whoosh'ların temeli."""
    n = len(x)
    B = 256
    nb = int(np.ceil(n / B))
    fs = np.geomspace(max(f_start, 20), max(f_end, 20), nb)
    out = np.zeros(n)
    zi = np.zeros(2)
    for i in range(nb):
        f = float(np.clip(fs[i], 30, SR * 0.45))
        w0 = 2 * np.pi * f / SR
        al = np.sin(w0) / (2 * q)
        c = np.cos(w0)
        if mode == 'bp':
            b = [al, 0, -al]
        else:  # lp
            b = [(1 - c) / 2, 1 - c, (1 - c) / 2]
        a = [1 + al, -2 * c, 1 - al]
        b = np.array(b) / a[0]; a = np.array(a) / a[0]
        seg = x[i * B:(i + 1) * B]
        y, zi = signal.lfilter(b, a, seg, zi=zi)
        out[i * B:(i + 1) * B] = y
    return out


def reverb(x: np.ndarray, decay: float = 1.6, mix: float = 0.3, seed: int = 0, bright: float = 6000) -> np.ndarray:
    """Üstel sönümlü gürültü darbe yanıtıyla konvolüsyon reverb."""
    r = _rng(seed)
    n = int(decay * SR)
    t = np.arange(n) / SR
    ir_l = r.standard_normal(n) * np.exp(-6.9 * t / decay)
    ir_l = lowpass(ir_l, bright)
    ir_l[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    ir_l /= np.sqrt(np.sum(ir_l ** 2)) + 1e-9
    wet = signal.fftconvolve(x, ir_l)
    dry = np.pad(x, (0, len(wet) - len(x)))
    return dry * (1 - mix) + wet * mix


def norm(x: np.ndarray, peak: float = 0.9) -> np.ndarray:
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak


# ----------------------------------------------------------------- efektler

def whoosh(dur=0.7, seed=1, up=True, bright=1.0) -> np.ndarray:
    r = _rng(seed)
    n = int(dur * SR)
    noise = r.standard_normal(n)
    f0, f1 = (300 * bright, 5000 * bright) if up else (5000 * bright, 300 * bright)
    x = sweep_filter(noise, f0, f1, q=1.6)
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t ** 0.7) ** 2
    x = x * env
    # hafif stereo olmayan "hava" katmanı
    air = highpass(r.standard_normal(n), 6000) * env * 0.08
    return norm(reverb(x + air, 0.8, 0.25, seed), 0.8)


def transition(seed=2) -> np.ndarray:
    a = whoosh(0.45, seed, True, 1.2)
    sub = _t(0.5)
    boom = np.sin(2 * np.pi * (70 * sub - 30 * sub ** 2)) * np.exp(-sub * 9) * 0.5
    out = np.zeros(max(len(a), len(boom)) + int(0.2 * SR))
    out[: len(a)] += a
    off = int(0.2 * SR)
    out[off: off + len(boom)] += boom
    return norm(out, 0.8)


def impact(seed=3, big=False) -> np.ndarray:
    r = _rng(seed)
    dur = 1.8 if big else 1.1
    t = _t(dur)
    f = 62 * np.exp(-t * 3) + 34
    phase = 2 * np.pi * np.cumsum(f) / SR
    sub = np.sin(phase) * np.exp(-t * (2.2 if big else 3.5))
    click = r.standard_normal(len(t)) * np.exp(-t * 60)
    body = lowpass(r.standard_normal(len(t)), 900) * np.exp(-t * 14) * 1.4
    crack = bandpass(r.standard_normal(len(t)), 1500, 7000) * np.exp(-t * 40) * 0.5
    x = sub * 1.2 + click * 0.35 + body + crack
    x = np.tanh(x * 1.6)
    return norm(reverb(x, 2.2 if big else 1.4, 0.3, seed + 1), 0.95)


def riser(dur=1.2, seed=4) -> np.ndarray:
    r = _rng(seed)
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    noise = sweep_filter(r.standard_normal(n), 400, 9000, q=2.5)
    f = 180 * 2 ** (t * 2.5)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    env = t ** 2.2
    x = (noise * 0.8 + tone * 0.25) * env
    x[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return norm(x, 0.7)


def pop(pitch=1.0, seed=5) -> np.ndarray:
    t = _t(0.18)
    f = 520 * pitch * (1 + 1.2 * np.exp(-t * 60))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)
    x += 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)
    return norm(reverb(x, 0.6, 0.18, seed), 0.7)


def tick(seed=6) -> np.ndarray:
    r = _rng(seed)
    t = _t(0.05)
    x = bandpass(r.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 160) + np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 120) * 0.5
    return norm(x, 0.5)


def blip(seed=7) -> np.ndarray:
    out = []
    for f in (880, 1320):
        t = _t(0.09)
        out.append(np.sin(2 * np.pi * f * t) * env_adsr(len(t), 0.003, 0.03, 0.6, 0.04))
    return norm(reverb(np.concatenate(out), 0.6, 0.2, seed), 0.55)


def ding(seed=8, base=1046.5) -> np.ndarray:
    t = _t(2.2)
    partials = [(1, 1.0, 2.2), (2.0, 0.5, 3.0), (2.76, 0.35, 4.0), (5.4, 0.18, 6.5), (8.93, 0.08, 9)]
    x = sum(a * np.sin(2 * np.pi * base * p * t) * np.exp(-t * d) for p, a, d in partials)
    x *= np.minimum(1, t / 0.002)
    return norm(reverb(x, 2.0, 0.35, seed), 0.6)


def wind(dur=6.0, seed=9) -> np.ndarray:
    r = _rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * t) * np.sin(2 * np.pi * 0.13 * t + 1)
    x = sweep_filter(r.standard_normal(n), 300, 300, q=0.8, mode='lp') * (0.4 + 0.6 * lfo)
    whistle = bandpass(r.standard_normal(n), 700, 1400, order=2) * lfo ** 2 * 0.4
    fade = np.minimum(1, np.minimum(t / 0.8, (dur - t) / 0.8))
    return norm((x + whistle) * fade, 0.6)


# ----------------------------------------------------------------- ambiyanslar

def rain_ambience(dur: float, seed=10) -> np.ndarray:
    """Yağmur: pembe gürültü yatağı + rastgele damla çıtırtıları + uzak gök gürültüsü."""
    r = _rng(seed)
    n = int(dur * SR)
    white = r.standard_normal(n)
    # pembe gürültü yaklaşımı
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    pink = signal.lfilter(b, a, white)
    bed = bandpass(pink, 400, 9000) * 2.0
    # damlalar
    drops = np.zeros(n)
    count = int(dur * 140)
    pos = r.integers(0, n - 2000, count)
    for p in pos:
        L = int(r.uniform(0.004, 0.012) * SR)
        f = r.uniform(2500, 7000)
        tt = np.arange(L) / SR
        drops[p: p + L] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * r.uniform(300, 700)) * r.uniform(0.1, 0.5)
    x = bed * 0.5 + drops * 0.6
    # gök gürültüsü (bir kez, ortalarda)
    if dur > 20:
        tp = int(dur * 0.42 * SR)
        L = int(3.5 * SR)
        tt = np.arange(L) / SR
        thunder = lowpass(r.standard_normal(L), 180, 4) * np.exp(-tt * 1.2) * (1 - np.exp(-tt * 6)) * 6
        x[tp: tp + L] += thunder[: max(0, min(L, n - tp))]
    fade = np.minimum(1, np.minimum(np.arange(n) / SR / 1.0, (dur - np.arange(n) / SR) / 1.5))
    return norm(x * fade, 0.5)


def air_ambience(dur: float, seed=11) -> np.ndarray:
    """Genel atmosfer: düşük drone + havalı gürültü."""
    r = _rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    drone = sum(np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * a for f, a in [(55, 0.5), (82.4, 0.3), (110.3, 0.2), (164.8, 0.08)])
    drone *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * t)
    air = lowpass(r.standard_normal(n), 1200) * 0.15
    fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 1.5))
    return norm((drone + air) * fade, 0.4)


# ----------------------------------------------------------------- müzik yatağı

def _ks_pluck(freq: float, dur: float, seed: int, bright=0.5) -> np.ndarray:
    """Karplus-Strong telli çalgı (IIR biçimi: y[n] = x[n] + g/2 (y[n-N] + y[n-N-1]))."""
    r = _rng(seed)
    n = int(dur * SR)
    N = max(2, int(SR / freq))
    exc = lowpass(r.uniform(-1, 1, N), 2000 + 6000 * bright)
    x = np.zeros(n); x[:N] = exc
    a = np.zeros(N + 2); a[0] = 1; a[N] = -0.498; a[N + 1] = -0.498
    out = signal.lfilter([1.0], a, x)
    return out * np.exp(-np.arange(n) / SR * 2.5)


def _pad(freqs, dur, seed):
    r = _rng(seed)
    t = _t(dur)
    x = np.zeros(len(t))
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            ph = r.uniform(0, 1)
            ff = f * 2 ** (det / 12)
            saw = 2 * ((ff * t + ph) % 1) - 1
            x += saw
    x = lowpass(x, 1400, 2)
    return x * env_adsr(len(t), 0.6, 0.4, 0.8, 0.8)


def music_bed(dur: float, bpm: float = 96, seed=12, mood='curious') -> np.ndarray:
    """Merak uyandıran, minimal elektronik yatak: pad + pluck arpej + yumuşak davul, sidechain pompası."""
    beat = 60 / bpm
    bar = beat * 4
    n = int(dur * SR) + SR * 3
    out = np.zeros(n)
    midi = lambda m: 440 * 2 ** ((m - 69) / 12)
    # Dm - Bb - F - C (merak/ilerleme hissi)
    prog_ = [[50, 53, 57, 62], [46, 50, 53, 58], [41, 45, 48, 53], [48, 52, 55, 60]]
    if mood == 'epic':
        prog_ = [[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59], [40, 47, 52, 56]]
    nbars = int(np.ceil(dur / bar)) + 1
    for b in range(nbars):
        chord = prog_[b % 4]
        start = int(b * bar * SR)
        pad = _pad([midi(m) for m in chord], bar + 0.8, seed + b) * 0.07
        out[start: start + len(pad)] += pad[: max(0, min(len(pad), n - start))]
        # bas
        tb = _t(bar)
        bass = np.sin(2 * np.pi * midi(chord[0] - 12) * tb) * env_adsr(len(tb), 0.01, 0.3, 0.6, 0.3) * 0.22
        out[start: start + len(bass)] += bass[: max(0, min(len(bass), n - start))]
        # arpej (8'lik)
        notes = chord[1:] + [chord[0] + 12, chord[2] + 12]
        for s in range(8):
            if b == 0 and s < 4:
                continue
            m = notes[(s * 3 + b) % len(notes)] + 12
            pl = _ks_pluck(midi(m), beat * 1.2, seed * 100 + b * 8 + s, 0.4) * 0.12
            st = start + int(s * beat / 2 * SR)
            out[st: st + len(pl)] += pl[: max(0, min(len(pl), n - st))]
    out = reverb(out, 2.2, 0.35, seed)[:n]
    # davul (ilk 2 ölçüden sonra)
    drums = np.zeros(n)
    tk = _t(0.35)
    kick = np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-tk * 30)) / SR) * np.exp(-tk * 9)
    r = _rng(seed + 5)
    th = _t(0.06)
    hat = highpass(r.standard_normal(len(th)), 7000) * np.exp(-th * 70)
    pump = np.ones(n)
    nbeats = int(dur / beat) + 1
    for i in range(nbeats):
        st = int(i * beat * SR)
        if i >= 8:
            drums[st: st + len(kick)] += kick[: max(0, min(len(kick), n - st))] * 0.5
            # sidechain pompası
            L = int(beat * SR)
            seg = 1 - 0.55 * np.exp(-np.arange(L) / SR * 9)
            pump[st: st + L] = seg[: max(0, min(L, n - st))]
        hs = st + int(beat / 2 * SR)
        if i >= 4:
            drums[hs: hs + len(hat)] += hat[: max(0, min(len(hat), n - hs))] * 0.12
    out = out * pump + drums
    out = out[: int(dur * SR)]
    t = np.arange(len(out)) / SR
    out *= np.minimum(1, np.minimum(t / 1.0, (dur - t) / 1.8))
    return norm(out, 0.7)


EFFECTS = {
    'whoosh': lambda c, s: whoosh(0.7, s),
    'transition': lambda c, s: transition(s),
    'impact': lambda c, s: impact(s, c.get('big', False)),
    'riser': lambda c, s: riser(c.get('dur', 1.2), s),
    'pop': lambda c, s: pop(c.get('pitch', 1.0), s),
    'tick': lambda c, s: tick(s),
    'blip': lambda c, s: blip(s),
    'ding': lambda c, s: ding(s),
    'wind': lambda c, s: wind(c.get('dur', 6), s),
}
# ipucu zamanına göre efektin hizalanma ofseti (sn): riser'lar ipucunda BİTMEZ, başlar; transition ortalanır
ALIGN = {'transition': -0.2}
GAIN_DB = {'whoosh': -10, 'transition': -9, 'impact': -7, 'riser': -14, 'pop': -14, 'tick': -20, 'blip': -16, 'ding': -15, 'wind': -16}
