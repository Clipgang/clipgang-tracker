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


def wumms():
    """Tiefer Schlag für Stempel/Einschläge."""
    t = np.arange(int(0.5 * SR)) / SR
    tief = np.sin(2 * np.pi * (45 + 120 * np.exp(-t * 25)) * t) * np.exp(-t * 7)
    knall = np.random.default_rng(3).standard_normal(len(t)) * np.exp(-t * 60) * 0.4
    return 0.8 * tief + knall


def pop():
    t = np.arange(int(0.12 * SR)) / SR
    f = 600 * np.exp(-t * 18) + 200
    return 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)


STILE = ["pop", "house", "trap", "lofi", "minimal"]
_BPM = {"pop": 118, "house": 122, "trap": 140, "lofi": 82, "minimal": 100}
# Akkordfolgen als Halbtöne über dem Grundton (Dreiklänge/Vierklänge)
_FOLGEN = [
    [(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)],        # I-vi-IV-V
    [(0, 3, 7), (-4, 0, 3), (-7, -4, 0), (-2, 2, 5)],         # i-VI-iv-VII (moll)
    [(0, 4, 7, 11), (2, 5, 9, 12), (-3, 0, 4, 7), (-7, -3, 0, 4)],  # Maj7-Farben
    [(0, 3, 7), (-2, 2, 5), (-4, 0, 3), (-5, -1, 2)],         # moll, treibend
    [(-7, -3, 0), (0, 4, 7), (-5, -1, 2), (-3, 0, 4)],        # IV-I-V-vi
    [(0, 3, 7, 10), (-2, 2, 5, 9), (-4, 0, 3, 7), (-4, 0, 3, 7)],   # lofi moll7
]


def _hz(halbton, grund=261.63):
    return grund * 2 ** (halbton / 12)


def _leg(out, zeit, sig):
    s = int(zeit * SR)
    if s >= len(out):
        return
    e = min(len(out), s + len(sig))
    out[s:e] += sig[: e - s]


def _tiefpass(sig, k):
    return np.convolve(sig, np.ones(k) / k, mode="same")


# ---------- Professor-Sounds (Rate MAL) ----------
def marimba(freq, dur=0.6, laut=0.5):
    t = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t * 7) + 0.35 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t * 30)
    return laut * s * _env(len(t), 0.002, 0.05)


def kreide(dur=0.5, seed=1):
    """Kreide auf der Tafel: kurze, kratzige Striche."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    hell = noise - np.convolve(noise, np.ones(6) / 6, mode="same")
    huelle = np.zeros(n)
    pos = 0
    while pos < n:
        lang = int(rng.uniform(0.05, 0.14) * SR)
        e = min(n, pos + lang)
        huelle[pos:e] = np.sin(np.linspace(0, np.pi, e - pos)) * rng.uniform(0.5, 1)
        pos = e + int(rng.uniform(0.01, 0.05) * SR)
    rau = 1 + 0.5 * np.sin(2 * np.pi * rng.uniform(25, 45) * np.arange(n) / SR)
    return 0.22 * hell * huelle * rau


def klopf():
    """Holz-Klopfen für den Countdown."""
    t = np.arange(int(0.12 * SR)) / SR
    return 0.55 * (np.sin(2 * np.pi * 880 * t) + 0.5 * np.sin(2 * np.pi * 1760 * t)) * np.exp(-t * 55)


def jingle():
    """Erkennungsmelodie von Professor Clever (immer gleich)."""
    out = np.zeros(int(1.3 * SR))
    for i, (f, z) in enumerate([(523.25, 0), (659.25, 0.12), (783.99, 0.24), (1046.5, 0.36)]):
        _leg(out, z, marimba(f, 0.5, 0.45))
    for f in (523.25, 659.25, 783.99, 1046.5):
        _leg(out, 0.55, marimba(f, 0.75, 0.22))
    return out


def richtig():
    out = np.zeros(int(0.8 * SR))
    for z, f in [(0, 783.99), (0.07, 987.77), (0.14, 1174.66), (0.21, 1567.98)]:
        _leg(out, z, marimba(f, 0.5, 0.4))
    return out


def glocke():
    t = np.arange(int(0.9 * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t) * w for f, w in [(1760, 1), (2637, 0.5), (3520, 0.3)])
    return 0.35 * s * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * t)) * np.exp(-t * 3.5)


def _professor_musik(dauer, seed):
    """Verspielte Marimba-Musik mit Zupfbass. Tempo, Tonart und Muster wechseln mit dem seed."""
    rng = np.random.default_rng(seed + 11)
    bpm = int(rng.integers(100, 118))
    beat = 60 / bpm
    n = int(dauer * SR)
    out = np.zeros(n)
    folge = [_FOLGEN[0], _FOLGEN[4], _FOLGEN[2]][seed % 3]
    transp = int(rng.integers(-3, 4))
    muster = [[0, 1, 2, 1, 0, 2, 1, 2], [0, 2, 1, 2, 0, 1, 2, 3], [0, 1, 2, 3, 2, 1, 0, 2]][seed % 3]
    pos, i = 0.0, 0
    while pos < dauer:
        akk = [_hz(h + transp) for h in folge[i % len(folge)]]
        for k, idx in enumerate(muster):
            if rng.random() < 0.12:
                continue
            f = akk[idx % len(akk)] * (2 if idx >= len(akk) else 1)
            _leg(out, pos + k * beat / 2, marimba(f * 2, 0.35, 0.14))
        for b in (0, 2):
            tb = np.arange(int(beat * 0.9 * SR)) / SR
            f = akk[0] / 2 if b == 0 else akk[-1 if len(akk) == 3 else 2] / 2
            _leg(out, pos + b * beat, 0.3 * np.sin(2 * np.pi * f * tb) * np.exp(-tb * 5))
        pos += beat * 4
        i += 1
    k_t = np.arange(int(0.2 * SR)) / SR
    kick = np.sin(2 * np.pi * (55 + 70 * np.exp(-k_t * 30)) * k_t) * np.exp(-k_t * 14) * 0.45
    snap_t = np.arange(int(0.08 * SR)) / SR
    snap = rng.standard_normal(len(snap_t)) * np.exp(-snap_t * 70) * 0.18
    hat = rng.standard_normal(int(0.03 * SR)) * np.exp(-np.arange(int(0.03 * SR)) / SR * 150) * 0.05
    b, step = 0.0, 0
    while b < dauer:
        if step % 4 == 0:
            _leg(out, b, kick)
        if step % 2 == 1:
            _leg(out, b, snap)
        _leg(out, b + beat / 2, hat)
        b += beat
        step += 1
    return out * 0.6


def musik(dauer, bpm=None, seed=0, stil=None):
    """Erzeugt einen Beat im gewählten Stil. Ohne stil wird er aus dem seed gewählt,
    Tonart und Akkordfolge wechseln ebenfalls mit dem seed -> jedes Video klingt anders."""
    if stil == "professor":
        return _professor_musik(dauer, seed)
    rng = np.random.default_rng(seed)
    stil = stil or STILE[seed % len(STILE)]
    bpm = _BPM[stil] if bpm is None or stil != "pop" else bpm
    beat = 60 / bpm
    n = int(dauer * SR)
    out = np.zeros(n)
    folge = _FOLGEN[(seed * 7 + 3) % len(_FOLGEN)] if stil != "lofi" else _FOLGEN[5]
    transp = int(rng.integers(-4, 4))
    t_bar = beat * 4

    # --- Harmonie ---
    pos, i = 0.0, 0
    while pos < dauer:
        akk = [_hz(h + transp) for h in folge[i % len(folge)]]
        if stil == "house":           # Akkord-Stabs auf den Offbeats
            for b in range(4):
                st = sum(_note(f, beat * 0.3, "saw") for f in akk) / len(akk)
                _leg(out, pos + b * beat + beat / 2, st * _env(len(st), 0.003, 0.15) * 0.16)
        elif stil == "minimal":       # gezupftes Arpeggio
            for k in range(8):
                f = akk[k % len(akk)] * (2 if k >= 4 else 1)
                tt = np.arange(int(beat * 0.5 * SR)) / SR
                _leg(out, pos + k * beat / 2, 0.13 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9))
        elif stil == "lofi":          # weiche Sinus-Akkorde, leicht verstimmt
            seg = sum(_note(f * (1 + 0.003 * rng.standard_normal()), t_bar) for f in akk) / len(akk)
            _leg(out, pos, seg * _env(len(seg), 0.2, 0.5) * 0.18)
        else:                         # pop, trap: Pad
            seg = sum(_note(f, t_bar, "saw") for f in akk) / len(akk)
            seg = _tiefpass(seg, 24 if stil == "trap" else 8)
            _leg(out, pos, seg * _env(len(seg), 0.05, 0.3) * (0.10 if stil == "trap" else 0.12))
        # Bass
        tb = np.arange(int(t_bar * SR)) / SR
        if stil == "trap":            # 808 mit Abfall
            bass = np.sin(2 * np.pi * akk[0] / 4 * tb) * np.exp(-tb * 1.2) * 0.45
        else:
            bass = _note(akk[0] / 2, t_bar) * _env(len(tb), 0.01, 0.2) * 0.22
        _leg(out, pos, bass)
        pos += t_bar
        i += 1

    # --- Drums ---
    k_t = np.arange(int(0.25 * SR)) / SR
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-k_t * 30)) * k_t) * np.exp(-k_t * 12) * 0.7
    hat = rng.standard_normal(int(0.04 * SR)) * np.exp(-np.arange(int(0.04 * SR)) / SR * 120) * 0.08
    clap_t = np.arange(int(0.18 * SR)) / SR
    clap = rng.standard_normal(len(clap_t)) * np.exp(-clap_t * 25) * 0.25
    clap = _tiefpass(clap, 3)
    b, step = 0.0, 0
    while b < dauer:
        takt = step % 4
        if stil == "house":
            _leg(out, b, kick)
            _leg(out, b + beat / 2, hat * 1.4)
            if takt in (1, 3):
                _leg(out, b, clap * 0.8)
        elif stil == "trap":
            if takt == 0 or (takt == 2 and step % 8 >= 4):
                _leg(out, b, kick)
            if takt == 2:
                _leg(out, b, clap)
            teile = 4 if rng.random() < 0.2 else 2
            for h in range(teile):
                _leg(out, b + h * beat / teile, hat)
        elif stil == "lofi":
            if takt in (0, 2):
                _leg(out, b + (0.5 * beat if takt == 2 else 0), _tiefpass(kick, 6) * 0.8)
            if takt in (1, 3):
                _leg(out, b, _tiefpass(clap, 12) * 0.6)
            _leg(out, b + beat * 0.58, hat * 0.6)     # Swing
        elif stil == "minimal":
            if takt == 0:
                _leg(out, b, kick * 0.8)
            _leg(out, b + beat / 2, hat * 0.7)
        else:  # pop
            if step % 2 == 0:
                _leg(out, b, kick)
            _leg(out, b + beat / 2, hat)
        b += beat
        step += 1
    if stil == "lofi":   # Vinyl-Knistern
        knister = (rng.random(n) < 0.0004) * rng.standard_normal(n) * 0.15
        out += knister + rng.standard_normal(n) * 0.004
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

    def schreibe(self, pfad, musik_seed=0, musik_gain=0.35, bpm=None, stil=None):
        m = musik(self.dauer, bpm=bpm, seed=musik_seed, stil=stil)[: self.n] * musik_gain
        # Ducking: Musik etwa -6 dB, wo Stimme läuft (bleibt hörbar und macht die Stimme weniger "nackt")
        if np.any(self.voice):
            env = np.convolve(np.abs(self.voice), np.ones(4410) / 4410, mode="same")
            duck = 1 - 0.5 * np.clip(env * 20, 0, 1)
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
