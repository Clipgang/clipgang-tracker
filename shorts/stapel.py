"""Rendert alle Aufträge, die noch nicht gerendert wurden.

Jeder Kanal hat einen Ordner unter shorts/auftraege/. Mit der Umgebungsvariable KANAL wird nur ein Kanal
gerendert (der Workflow startet die 5 Kanäle parallel). Bereits gerenderte Aufträge stehen in
shorts/gerendert/<kanal>.json, damit nichts doppelt läuft. Fehlerhafte Aufträge werden übersprungen.

Stimme: "stimme": true im Auftrag = freigegebene Stimme aus shorts/einstellungen.json,
"stimme": "<variante>" = genau diese, fehlt das Feld = ohne Stimme (Kochen: immer mit Stimme).
"""
import glob
import importlib
import json
import os
import traceback

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HIER, "fertig")


def main():
    kanal_filter = os.environ.get("KANAL")
    einstellungen = json.load(open(os.path.join(HIER, "einstellungen.json")))
    os.makedirs(ZIEL, exist_ok=True)
    os.makedirs(os.path.join(HIER, "gerendert"), exist_ok=True)
    kanaele = [kanal_filter] if kanal_filter else sorted(os.listdir(os.path.join(HIER, "auftraege")))
    for kanal in kanaele:
        liste = os.path.join(HIER, "gerendert", f"{kanal}.json")
        erledigt = json.load(open(liste)) if os.path.exists(liste) else {}
        fehler = 0
        for pfad in sorted(glob.glob(os.path.join(HIER, "auftraege", kanal, "*.json"))):
            key = os.path.relpath(pfad, HIER)
            if key in erledigt:
                continue
            auftrag = json.load(open(pfad, encoding="utf-8"))
            stimme = auftrag.get("stimme", True if kanal == "kochen" else None)
            variante = einstellungen["stimme"] if stimme is True else (stimme or "keine")
            name = f"{kanal}_{os.path.splitext(os.path.basename(pfad))[0]}.mp4"
            try:
                modul = importlib.import_module(f"shorts.kanaele.{auftrag['kanal']}")
                modul.render(auftrag, os.path.join(ZIEL, name), variante)
                erledigt[key] = name
                print("fertig:", name, "| Stimme:", variante, flush=True)
            except Exception:
                fehler += 1
                print("FEHLER bei", key)
                traceback.print_exc()
            json.dump(erledigt, open(liste, "w"), indent=1, ensure_ascii=False)
        print(f"{kanal}: {len(erledigt)} gerendert insgesamt, {fehler} Fehler in diesem Lauf")


if __name__ == "__main__":
    main()
