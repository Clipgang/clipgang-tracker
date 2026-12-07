"""Rendert Testaufträge aus shorts/test/ in mehreren Stimm-Varianten zum Vergleich.

Ergebnis landet in vorschau/ (wird vom Workflow in den Branch shorts-vorschau gepusht).
"""
import glob
import importlib
import json
import os
import time
import traceback

VARIANTEN = os.environ.get("VARIANTEN", "chatterbox,chatterbox_klon,piper").split(",")


def main():
    os.makedirs("vorschau", exist_ok=True)
    log = []
    for pfad in sorted(glob.glob("shorts/test/*.json")):
        a = json.load(open(pfad, encoding="utf-8"))
        modul = importlib.import_module(f"shorts.kanaele.{a['kanal']}")
        name = os.path.splitext(os.path.basename(pfad))[0]
        for v in VARIANTEN:
            ziel = f"vorschau/{name}_{v}.mp4"
            t = time.time()
            try:
                modul.render(a, ziel, v)
                log.append(f"OK   {ziel}  ({time.time() - t:.0f} s)")
            except Exception:
                log.append(f"FEHLER {ziel}\n{traceback.format_exc()}")
            print(log[-1], flush=True)
    with open("vorschau/log.txt", "w") as f:
        f.write("\n".join(log))


if __name__ == "__main__":
    main()
