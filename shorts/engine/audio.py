"""Selbst erzeugte Musik und Soundeffekte (keine Lizenzfragen, kein Download).

Alles wird mit numpy synthetisiert und als WAV geschrieben. Lautheit wird
am Ende per ffmpeg loudnorm auf -14 LUFS gebracht (YouTube-Standard).
"""
import wave

import numpy as np

SR = 44100


def _env(n, a=0.005, r=0.08):
    a_n, r_n = max(1, int(a * SR)), max(1, int(r * SR))
    e = np.ones(n)
    e[:a_n] = np.linspace(0, 1, a_n)
    if r_n < n:
        e[-r_n:] *= np.linspace(1, 0, r_n)
    return e


def _note(freq, dur, kind="sine"):
    t = np.arange(int(dur * SR)) / SR
    if kind == "saw":
        sig = 2 * (t * freq % 1) - 1
        sig = np.convolve(sig, np.ones(8) / 8, mode="same")  # weicher machen
    else:
        sig = np.sin(2 * np.pi * freq * t)
    return sig


def tick():
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    return 0.6 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90)


def ding():
    t = np.arange(int(0.9 * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t) * w for f, w in [(1318.5, 1), (1975.5, 0.5), (2637, 0.25)])
    return 0.5 * s * np.exp(-t * 5)


def kaching():
    """Kassen-Sound: zwei schnelle helle Töne."""
    t = np.arange(int(0.6 * SR)) / SR
    a = np.sin(2 * np.pi * 2093 * t) * np.exp(-t * 9)
    b = np.zeros_like(a)
    o = int(0.07 * SR)
    b[o:] = (np.sin(2 * np.pi * 2637 * t) * np.exp(-t * 7))[: len(b) - o]
    return 0.4 * (a + b)


def zaehlen(dauer, start_f=500, ende_f=1500, rate=14):
    """Schnelles Rattern beim Hochzählen einer Zahl, Tonhöhe steigt."""
    n = int(dauer * SR)
    out = np.zeros(n)
    k = int(dauer * rate)
    for i in range(k):
        f = start_f + (ende_f - start_f) * i / max(1, k - 1)
        tt = np.arange(int(0.03 * SR)) / SR
        c = 0.25 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 120)
        s = int(i / rate * SR)
        e = min(n, s + len(c))
        if s < n:
            out[s:e] += c[: e - s]
    return out


def whoosh(dur=0.35):
    n = int(dur * SR)
    noise = np.random.default_rng(7).standard_normal(n)
    # Bandpass-Sweep grob über gleitenden Mittelwert mit wachsender Fensterbreite
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    smooth = np.convolve(noise, np.ones(12) / 12, mode="same")
    return 0.35 * smooth * env


def pop():
    t = np.arange(int(0.12 * SR)) / SR
    f = 600 * np.exp(-t * 18) + 200
    return 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)


def musik(dauer, bpm=118, seed=0):
    """Lockerer Quiz-Beat: Kick, Hi-Hat, Akkord-Pad, Bass. Endlos-Loop-tauglich."""
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    n = int(dauer * SR)
    out = np.zeros(n)
    progressions = [
        [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)],
        [(293.7, 349.2, 440.0), (233.1, 293.7, 349.2), (261.6, 329.6, 392.0), (220.0, 277.2, 329.6)],
    ]
    prog = progressions[seed % len(progressions)]
    t_bar = beat * 4
    i = 0
    pos = 0.0
    while pos < dauer:
        chord = prog[i % len(prog)]
        seg = sum(_note(f, t_bar, "saw") for f in chord) / 3
        seg *= _env(len(seg), 0.05, 0.3) * 0.12
        bass = _note(chord[0] / 2, t_bar) * _env(int(t_bar * SR), 0.01, 0.2) * 0.25
        s, e = int(pos * SR), min(n, int(pos * SR) + len(seg))
        out[s:e] += (seg + bass)[: e - s]
        pos += t_bar
        i += 1
    # Drums
    k_t = np.arange(int(0.25 * SR)) / SR
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-k_t * 30)) * k_t) * np.exp(-k_t * 12) * 0.7
    hat = rng.standard_normal(int(0.04 * SR)) * np.exp(-np.arange(int(0.04 * SR)) / SR * 120) * 0.08
    b = 0.0
    step = 0
    while b < dauer:
        s = int(b * SR)
        if step % 2 == 0:
            e = min(n, s + len(kick))
            out[s:e] += kick[: e - s]
        hs = int((b + beat / 2) * SR)
        e = min(n, hs + len(hat))
        if hs < n:
            out[hs:e] += hat[: e - hs]
        b += beat
        step += 1
    return out * 0.6


class Spur:
    """Einfacher Mixer: Klänge an Zeitpunkten platzieren, Musik drunter, Ducking."""

    def __init__(self, dauer):
        self.n = int(dauer * SR)
        self.fx = np.zeros(self.n)
        self.voice = np.zeros(self.n)
        self.dauer = dauer

    def setze(self, zeit, klang, gain=1.0):
        s = int(zeit * SR)
        if s >= self.n:
            return
        e = min(self.n, s + len(klang))
        self.fx[s:e] += klang[: e - s] * gain

    def stimme(self, zeit, samples):
        s = int(zeit * SR)
        e = min(self.n, s + len(samples))
        self.voice[s:e] += samples[: e - s]

    def schreibe(self, pfad, musik_seed=0, musik_gain=0.35, bpm=118):
        m = musik(self.dauer, bpm=bpm, seed=musik_seed)[: self.n] * musik_gain
        # Ducking: Musik -10 dB, wo Stimme läuft
        if np.any(self.voice):
            env = np.convolve(np.abs(self.voice), np.ones(4410) / 4410, mode="same")
            duck = 1 - 0.68 * np.clip(env * 20, 0, 1)
            m = m * duck
        mix = m + self.fx + self.voice
        # Fade-out der letzten 0,3 s für sauberen Loop
        f = int(0.3 * SR)
        mix[-f:] *= np.linspace(1, 0, f)
        mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.9
        pcm = (mix * 32767).astype(np.int16)
        stereo = np.repeat(pcm[:, None], 2, axis=1)
        with wave.open(pfad, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(stereo.tobytes())
