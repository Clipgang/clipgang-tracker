"""Rendert alle Aufträge, die noch nicht gerendert wurden.

Jeder Kanal hat einen Ordner unter shorts/auftraege/. Mit der Umgebungsvariable KANAL wird nur ein Kanal
gerendert (der Workflow startet die 5 Kanäle parallel). Bereits gerenderte Aufträge stehen in
shorts/gerendert/<kanal>.json, damit nichts doppelt läuft. Fehlerhafte Aufträge werden übersprungen.

Stimme: "stimme": true im Auftrag = freigegebene Stimme aus shorts/einstellungen.json,
"stimme": "<variante>" = genau diese, fehlt das Feld = ohne Stimme (Kochen und Rate MAL: immer mit Stimme).
Neu rendern: Auftrags-Pfade (z. B. auftraege/quizgang/2026-51_09_serien_emoji.json) zeilenweise in
shorts/gerendert/<kanal>.neu.txt eintragen; der nächste Lauf rendert sie einmal neu und leert die Datei.
"""
import glob
import importlib
import json
import os
import traceback

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HIER, "fertig")


def sprechtext_probleme(auftrag):
    """Mit Stimme nur rendern, wenn es einen sauberen, ausformulierten Sprechtext gibt."""
    from shorts.engine.stimme import sprechtext_pruefen
    if auftrag.get("format") == "lang":                # lange Videos: alle Absätze aller Kapitel
        texte = [t for ka in auftrag["kapitel"] for t in ka.get("sprechen", [])]
        if not texte:
            return ["Kapitel ohne 'sprechen'"]
    elif auftrag["kanal"] == "kochen":
        texte = [s.get("sprechen", "") for s in auftrag["szenen"]]
    elif auftrag["kanal"] == "quizgang":
        from shorts.kanaele.quizgang import sprechtexte
        sp = sprechtexte(auftrag)
        texte = [sp["hook"], sp["ende"]] + sp["ansagen"] + sp["antworten"]
    elif auftrag["kanal"] == "gehaltscheck":     # "sprechen" je Szene, sonst aus den Szenen gebildet
        from shorts.kanaele.gehaltscheck import sprechtexte
        texte = sprechtexte(auftrag)
    else:
        sp = auftrag.get("sprechen")
        if not sp:
            return ["Feld 'sprechen' fehlt"]
        texte = [v for v in sp.values() if isinstance(v, str)] + list(sp.get("punkte", []))
    out = []
    for t in texte:
        for p in sprechtext_pruefen(t):
            out.append(f"{p}: '{t[:40]}...'")
    return out


def main():
    kanal_filter = os.environ.get("KANAL")
    einstellungen = json.load(open(os.path.join(HIER, "einstellungen.json")))
    os.makedirs(ZIEL, exist_ok=True)
    os.makedirs(os.path.join(HIER, "gerendert"), exist_ok=True)
    kanaele = [kanal_filter] if kanal_filter else sorted(os.listdir(os.path.join(HIER, "auftraege")))
    for kanal in kanaele:
        liste = os.path.join(HIER, "gerendert", f"{kanal}.json")
        erledigt = json.load(open(liste)) if os.path.exists(liste) else {}
        # Einmal neu rendern (z. B. nach neuem Baustein): Zeilen in gerendert/<kanal>.neu.txt
        neu_datei = os.path.join(HIER, "gerendert", f"{kanal}.neu.txt")
        neu = [z.strip() for z in open(neu_datei, encoding="utf-8")] if os.path.exists(neu_datei) else []
        neu = [z for z in neu if z and not z.startswith("#")]
        alt = {}                          # Neu-Render: altes Video bleibt im Lager, bis das neue die QA besteht
        for key in neu:
            if key in erledigt:
                alt[key] = erledigt.pop(key)
        if neu:
            print(f"{kanal}: {len(neu)} Aufträge werden neu gerendert")
            open(neu_datei, "w", encoding="utf-8").write("")
        fehler = 0
        for pfad in sorted(glob.glob(os.path.join(HIER, "auftraege", kanal, "*.json"))):
            key = os.path.relpath(pfad, HIER)
            if key in erledigt:
                continue
            auftrag = json.load(open(pfad, encoding="utf-8"))
            # Lohn LOGIK spricht ab 14.12.2026 immer mit fester Stimme (gehaltscheck.wav, Variante A)
            stimme = auftrag.get("stimme", True if kanal in ("kochen", "quizgang", "gehaltscheck") else None)
            variante = einstellungen["stimme"] if stimme is True else (stimme or "keine")
            name = f"{kanal}_{os.path.splitext(os.path.basename(pfad))[0]}.mp4"
            if variante != "keine":
                probleme = sprechtext_probleme(auftrag)
                if probleme:
                    fehler += 1
                    print(f"NICHT GERENDERT {key}: Sprechtext unsauber -> {probleme}")
                    continue
            import time
            t_start = time.time()
            try:
                modul = importlib.import_module(f"shorts.kanaele.{auftrag['kanal']}")
                modul.render(auftrag, os.path.join(ZIEL, name), variante)
                vorschaubild(os.path.join(ZIEL, name), auftrag)
                alt_probleme = _qa_alt(kanal, key)             # vorher schon bekannte Warnungen zählen nicht als Rückschritt
                probleme = qa_pruefen(os.path.join(ZIEL, name), auftrag, key)
                if key in alt and len(probleme) > len(alt_probleme):
                    raise RuntimeError(f"Neu-Render besteht QA nicht ({probleme}), altes Video bleibt")
                erledigt[key] = name
                print(f"fertig: {name} | Stimme: {variante} | Renderzeit {time.time() - t_start:.0f} s", flush=True)
            except Exception:
                fehler += 1
                print("FEHLER bei", key)
                traceback.print_exc()
                if key in alt:                # Sicherheitsregel: halbfertiges/fehlerhaftes neues Video verwerfen
                    for f in glob.glob(os.path.join(ZIEL, os.path.splitext(name)[0] + ".mp4*")):
                        os.remove(f)
                    erledigt[key] = alt[key]
                    print(f"{key}: altes Video bleibt im Lager")
            json.dump(erledigt, open(liste, "w"), indent=1, ensure_ascii=False)
        print(f"{kanal}: {len(erledigt)} gerendert insgesamt, {fehler} Fehler in diesem Lauf")


def _qa_alt(kanal, key):
    pfad = os.path.join(HIER, "gerendert", f"{kanal}.qa.json")
    try:
        return json.load(open(pfad)).get(key, {}).get("probleme", [])
    except Exception:
        return []


MAX_DAUER = {"quizgang": 50, "jura": 60, "gymfakten": 60, "gehaltscheck": 60, "kochen": 60}


def qa_pruefen(video, auftrag, key):
    """Automatische Prüfung ohne Claude: Länge und Lautheit. Ergebnis in shorts/gerendert/<kanal>.qa.json."""
    import subprocess
    kanal = auftrag["kanal"]
    dauer = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  video], capture_output=True, text=True).stdout.strip() or 0)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = [l for l in r.splitlines() if l.strip().startswith("I:")]
    lufs = float(m[-1].split()[1]) if m else None
    probleme = []
    if auftrag.get("format") != "lang" and dauer > MAX_DAUER.get(kanal, 60):
        probleme.append(f"zu lang ({dauer:.0f} s, Ziel max. {MAX_DAUER.get(kanal, 60)} s)")
    if lufs is not None and not -17.5 <= lufs <= -12.5:
        probleme.append(f"Lautheit {lufs:.1f} LUFS (Ziel -14)")
    pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gerendert", f"{kanal}.qa.json")
    qa = json.load(open(pfad)) if os.path.exists(pfad) else {}
    qa[key] = {"dauer_s": round(dauer, 1), "lufs": lufs, "probleme": probleme}
    json.dump(qa, open(pfad, "w"), indent=1, ensure_ascii=False)
    for p in probleme:
        print(f"QA-WARNUNG {key}: {p}")
    return probleme


def vorschaubild(video, auftrag):
    """Thumbnail aus dem Video: Standbild beim Hook (Zeitpunkt per auftrag["thumbnail_sekunde"] änderbar)."""
    import subprocess
    if auftrag.get("format") == "lang" and os.path.exists(video + ".thumb.jpg"):
        return                                          # eigenes Thumbnail 1280x720 vom Lang-Renderer
    sek = str(auftrag.get("thumbnail_sekunde", 1.6))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", sek, "-i", video, "-frames:v", "1",
                    "-q:v", "3", video + ".thumb.jpg"], check=False)


if __name__ == "__main__":
    main()
