"""Reiner Stimmtest ohne Video: pro Kanal 3 Varianten derselben festen Stimme als MP3.
A = wie jetzt, B = großes Modell + mehrere Sätze am Stück, C = B + leichter Raumklang.
"""
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.getcwd())
from shorts.engine import stimme  # noqa: E402

TEXTE = {
    "quizgang": "Ich bin Professor Clever, und heute mache ich dich auch clever! Heute geht es um Tiere. "
                "Stufe eins: Welches Tier schläft im Stehen? Na, weißt du es? Richtig, das Pferd! "
                "Pferde können ihre Beine so einrasten, dass sie dabei nicht umfallen.",
    "jura": "Du willst nur schnell Brötchen holen und stellst dein Auto dafür kurz auf den Gehweg. Ist das erlaubt? "
            "Was meinst du: legal oder illegal? Die Antwort: Das ist illegal! "
            "Sobald du aussteigst, parkst du, egal wie kurz. Und das kostet dich fünfundfünfzig Euro.",
}
os.makedirs("stimmtest", exist_ok=True)
for kanal, text in TEXTE.items():
    if not os.path.exists(f"shorts/assets/stimmen/{kanal}.wav"):
        continue
    t = stimme.sprechbar(text)
    neu = stimme._qwen(t, kanal)   # neue Standardeinstellung: weich, Raum, Sicherung
    from shorts.engine import audio
    sp = audio.Spur(len(neu) / audio.SR + 1.0)
    sp.stimme(0.4, neu)
    mitmusik = f"/tmp/{kanal}_mix.wav"
    sp.schreibe(mitmusik, musik_seed=7, musik_gain=0.3, stil="professor" if kanal == "quizgang" else None)
    mix, _ = sf.read(mitmusik, dtype="float32")
    for name, x in (("neu_nur_Stimme", neu), ("neu_mit_Musik", mix.mean(axis=1))):
        wav = f"/tmp/{kanal}_{name}.wav"
        sf.write(wav, x, stimme.SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-16",
                        "-b:a", "160k", f"stimmtest/{kanal}_{name}.mp3"], check=True)
        print("fertig", kanal, name, round(len(x) / stimme.SR, 1), "s")
