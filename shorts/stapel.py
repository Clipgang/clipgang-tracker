"""Rendert alle Aufträge, die noch nicht gerendert wurden.

Jeder Kanal hat einen Ordner unter shorts/auftraege/. Bereits gerenderte
Aufträge stehen in shorts/gerendert.json, damit nichts doppelt läuft.
Fehlerhafte Aufträge werden übersprungen, damit der Rest der Woche trotzdem fertig wird.
"""
import glob
import importlib
import json
import os
import traceback

HIER = os.path.dirname(os.path.abspath(__file__))
LISTE = os.path.join(HIER, "gerendert.json")
ZIEL = os.path.join(HIER, "fertig")


def main():
    erledigt = json.load(open(LISTE)) if os.path.exists(LISTE) else {}
    os.makedirs(ZIEL, exist_ok=True)
    fehler = 0
    for pfad in sorted(glob.glob(os.path.join(HIER, "auftraege", "*", "*.json"))):
        key = os.path.relpath(pfad, HIER)
        if key in erledigt:
            continue
        auftrag = json.load(open(pfad, encoding="utf-8"))
        kanal = auftrag["kanal"]
        name = f"{kanal}_{os.path.splitext(os.path.basename(pfad))[0]}.mp4"
        try:
            modul = importlib.import_module(f"shorts.kanaele.{kanal}")
            modul.render(auftrag, os.path.join(ZIEL, name))
            erledigt[key] = name
            print("fertig:", name)
        except Exception:
            fehler += 1
            print("FEHLER bei", key)
            traceback.print_exc()
    json.dump(erledigt, open(LISTE, "w"), indent=1, ensure_ascii=False)
    print(f"{len(erledigt)} gerendert insgesamt, {fehler} Fehler in diesem Lauf")


if __name__ == "__main__":
    main()
