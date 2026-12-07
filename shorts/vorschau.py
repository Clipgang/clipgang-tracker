"""Rendert alle Testaufträge aus shorts/test/ mit einer Stimm-Variante (Umgebungsvariable VARIANTE)
und prüft jede Stimme automatisch: Whisper hört das fertige Video ab und vergleicht mit dem Skript.

Ergebnis in vorschau/: Videos, log.txt mit Dauer, Renderzeit und Verständlichkeit (0-100 %).
"""
import difflib
import glob
import importlib
import json
import os
import re
import subprocess
import time
import traceback

VARIANTE = os.environ.get("VARIANTE", "piper")


def _worte(t):
    return re.sub(r"[^a-zäöüß0-9 ]", " ", t.lower()).split()


def verstaendlichkeit(video, skript):
    """Anteil der Skript-Wörter, die Whisper im fertigen Video wiederfindet (Reihenfolge beachtet)."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    wav = video + ".pruef.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-ac", "1", "-ar", "16000", wav], check=True)
    if not hasattr(verstaendlichkeit, "m"):
        verstaendlichkeit.m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = verstaendlichkeit.m.transcribe(wav, language="de")
    gehoert = " ".join(s.text for s in segs)
    os.remove(wav)
    a, b = _worte(skript), _worte(gehoert)
    if not a:
        return None
    m = difflib.SequenceMatcher(None, a, b)
    return round(100 * sum(bl.size for bl in m.get_matching_blocks()) / len(a)), gehoert


def main():
    os.makedirs("vorschau", exist_ok=True)
    log = [f"Stimme: {VARIANTE}"]
    for pfad in sorted(glob.glob(os.environ.get("TESTS", "shorts/test/*.json"))):
        a = json.load(open(pfad, encoding="utf-8"))
        modul = importlib.import_module(f"shorts.kanaele.{a['kanal']}")
        ziel = f"vorschau/{os.path.splitext(os.path.basename(pfad))[0]}_{VARIANTE}.mp4"
        t = time.time()
        try:
            modul.render(a, ziel, VARIANTE)
            dauer = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", ziel], capture_output=True, text=True).stdout)
            zeile = f"OK   {ziel}  Länge {dauer:.1f} s, Renderzeit {time.time() - t:.0f} s"
            skript_pfad = ziel + ".sprechtext.txt"
            if os.path.exists(skript_pfad):
                erg = verstaendlichkeit(ziel, open(skript_pfad, encoding="utf-8").read())
                if erg:
                    zeile += f", Verständlichkeit {erg[0]} %\n     gehört: {erg[1].strip()}"
            log.append(zeile)
        except Exception:
            log.append(f"FEHLER {ziel}\n{traceback.format_exc()}")
        print(log[-1], flush=True)
    import shutil
    for ref in glob.glob("shorts/cache/referenz_*.wav"):   # Stimm-Referenzen zum Festlegen mitliefern
        shutil.copy(ref, "vorschau/")
    with open("vorschau/log.txt", "w") as f:
        f.write("\n".join(log))


if __name__ == "__main__":
    main()
