"""Kostenlose deutsche Stimmen, lokal erzeugt (in GitHub Actions).

Varianten:
  chatterbox       Chatterbox Multilingual (MIT-Lizenz), Standardstimme, Sprache de
  chatterbox_klon  Chatterbox, geklont von einer Thorsten-Referenz (Thorsten-Voice ist
                   ausdrücklich für freie Sprachsynthese freigegeben)
  piper            Piper mit der Stimme de_DE-thorsten-high (schnell, etwas glatter)

Ergebnis immer: numpy-Array, mono, 44,1 kHz, Pegel normalisiert.
"""
import os
import subprocess
import tempfile
import urllib.request
import wave

import numpy as np

SR = 44100
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache")
PIPER_BASIS = "https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/thorsten/high/"
_modelle = {}


def _wav_lesen(pfad):
    """Beliebige WAV per ffmpeg auf 44,1 kHz mono bringen und als float laden."""
    ziel = pfad + ".44k.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pfad, "-ac", "1", "-ar", str(SR),
                    "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                           "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                    ziel], check=True)
    with wave.open(ziel) as w:
        roh = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    spitze = max(1e-4, np.max(np.abs(roh)))
    return roh / spitze * 0.85


def _piper_modell():
    if "piper" not in _modelle:
        os.makedirs(CACHE, exist_ok=True)
        for endung in (".onnx", ".onnx.json"):
            ziel = os.path.join(CACHE, "de_DE-thorsten-high" + endung)
            if not os.path.exists(ziel):
                urllib.request.urlretrieve(PIPER_BASIS + "de_DE-thorsten-high" + endung, ziel)
        from piper import PiperVoice
        _modelle["piper"] = PiperVoice.load(os.path.join(CACHE, "de_DE-thorsten-high.onnx"))
    return _modelle["piper"]


def _piper(text, pfad):
    stimme = _piper_modell()
    with wave.open(pfad, "wb") as w:
        if hasattr(stimme, "synthesize_wav"):      # piper-tts >= 1.3
            stimme.synthesize_wav(text, w)
        else:                                      # ältere Versionen
            stimme.synthesize(text, w)


def _chatterbox(text, pfad, referenz=None, emotion=0.5):
    if "cb" not in _modelle:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        _modelle["cb"] = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    import torchaudio
    m = _modelle["cb"]
    kw = {"language_id": "de", "exaggeration": emotion, "cfg_weight": 0.5}
    if referenz:
        kw["audio_prompt_path"] = referenz
    wav = m.generate(text, **kw)
    torchaudio.save(pfad, wav, m.sr)


def thorsten_referenz():
    """10-s-Referenz für das Klonen, mit Piper aus der freien Thorsten-Stimme erzeugt."""
    pfad = os.path.join(CACHE, "referenz_thorsten.wav")
    if not os.path.exists(pfad):
        _piper("Hallo und willkommen in der Küche. Heute kochen wir etwas richtig Leckeres, "
               "und zwar so günstig, dass du kaum glauben wirst, wie wenig es kostet.", pfad)
    return pfad


def sprich(text, variante="chatterbox"):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
        pfad = t.name
    if variante == "piper":
        _piper(text, pfad)
    elif variante == "chatterbox_klon":
        _chatterbox(text, pfad, referenz=thorsten_referenz())
    else:
        _chatterbox(text, pfad)
    return _wav_lesen(pfad)
