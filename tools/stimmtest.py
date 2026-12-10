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
    jetzt = stimme._qwen(t, kanal)
    fluessig = stimme._qwen(t, kanal, base_groesse="1.7B", am_stueck=True)
    for name, x in (("A_wie_jetzt", jetzt), ("B_fluessiger", fluessig), ("C_fluessiger_mit_Raum", stimme.raum(fluessig))):
        wav = f"/tmp/{kanal}_{name}.wav"
        sf.write(wav, x, stimme.SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-16",
                        "-b:a", "160k", f"stimmtest/{kanal}_{name}.mp3"], check=True)
        print("fertig", kanal, name, round(len(x) / stimme.SR, 1), "s")
