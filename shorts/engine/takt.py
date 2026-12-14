"""Beat-Sync für alle Kanäle (Werkzeug-Ausbau 14.12.2026).

Die Hintergrundmusik erzeugt engine/audio.py selbst, das Tempo ist also bekannt (kein librosa nötig).
Statt Bild und Effekte zu verschieben, wird die Musik so versetzt, dass ihre Schläge auf den wichtigen
Momenten (Reveals, Schnitte) liegen. Ist librosa installiert, kann `beats_messen` die Schläge zusätzlich
aus einer fertigen Spur bestimmen (nur zur Kontrolle, nicht nötig).
"""
import numpy as np


def bpm_fuer(stil, seed, bpm=None):
    """Tempo der Musik, exakt wie audio.musik() es wählt."""
    from shorts.engine import audio
    if stil == "professor":
        return int(np.random.default_rng(seed + 11).integers(100, 118))
    stil = stil or audio.STILE[seed % len(audio.STILE)]
    return audio._BPM[stil] if bpm is None or stil != "pop" else bpm


def phase_finden(zeiten, gewichte, beat, schritt=0.005):
    """Versatz φ in [0, beat), sodass möglichst viele (gewichtete) Zeitpunkte auf φ + k*beat liegen."""
    if not zeiten:
        return 0.0
    z = np.asarray(zeiten, float)
    g = np.asarray(gewichte, float)
    best, best_phi = None, 0.0
    for phi in np.arange(0, beat, schritt):
        d = np.abs(((z - phi) + beat / 2) % beat - beat / 2)   # Abstand zum nächsten Schlag
        kosten = float(np.sum(g * np.minimum(d, 0.15)))
        if best is None or kosten < best:
            best, best_phi = kosten, phi
    return float(best_phi)


def auf_beat(t, beat, phi, toleranz=0.08):
    """Zeitpunkt auf den nächsten Schlag ziehen, wenn er höchstens `toleranz` entfernt ist."""
    k = round((t - phi) / beat)
    tb = phi + k * beat
    return tb if abs(tb - t) <= toleranz else t


def treffer(zeiten, beat, phi, toleranz=0.08):
    """Anteil der Zeitpunkte, die nach dem Versatz auf einem Schlag liegen (für bau_werkzeuge.md)."""
    if not zeiten:
        return 1.0
    return sum(abs(((t - phi) + beat / 2) % beat - beat / 2) <= toleranz for t in zeiten) / len(zeiten)


def beats_messen(wav_pfad):
    """Optional: Schläge mit librosa messen. Gibt None zurück, wenn librosa fehlt."""
    try:
        import librosa
    except Exception:
        return None
    y, sr = librosa.load(wav_pfad, sr=None, mono=True)
    tempo, frames = librosa.beat.beat_track(y=y, sr=sr)
    return float(np.atleast_1d(tempo)[0]), librosa.frames_to_time(frames, sr=sr).tolist()
