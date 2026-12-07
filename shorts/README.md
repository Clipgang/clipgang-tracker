# Shorts-Netzwerk

Fünf automatisierte YouTube-Shorts-Kanäle nach dem Clipgang-Prinzip, komplett kostenlos.

| Kanal | Renderer | Stil | Stimme |
|---|---|---|---|
| Rate MAL (quizgang) | `kanaele/quizgang.py` | flach, kräftige Farben | keine |
| Lohn LOGIK (gehaltscheck) | `kanaele/gehaltscheck.py` | dunkel, Zahlen-Animationen | optional |
| Wir machen dich FIT (gymfakten) | `kanaele/gymfakten.py` | Metro Low Poly, Flat Glow (`engine/lowpoly.py`) | ja |
| Du hast RECHT (jura) | `kanaele/jura.py` | Pixel-Art (`engine/pixel.py`) | ja |
| Kochen für LAU (kochen) | `kanaele/kochen.py` | Fotos + Preis-Sticker, Bilder automatisch (`engine/quellen.py`) | immer |

Stimme: Qwen3-TTS (Apache 2.0), pro Kanal eigene Stimme, Einstellung in `einstellungen.json`.
Die 4 Agenten (Analyse, Regie, Bau, Qualität) stehen in `agenten/` und laufen jeden Sonntag.

## Ablauf

1. Claude legt pro Woche 14 Aufträge pro Kanal als JSON in `auftraege/<kanal>/` ab.
2. Der Workflow **„Shorts rendern“** startet beim Push automatisch und rendert alles Neue.
3. Fertige Videos liegen beim Lauf unter **Artifacts → shorts-<kanal>**. Alle 5 Kanäle rendern parallel.
4. Upload pro Kanal folgt, sobald die Kanäle verbunden sind.

## Standards (alle Kanäle)

- 1080×1920, 30 fps, H.264, Ton auf ca. -14 LUFS
- Hook in der ersten Sekunde, Inhalt in der Safe Zone (y 220–1500)
- Musik und Sounds selbst erzeugt (`engine/audio.py`), keine Lizenzprobleme
- Schrift: Inter (SIL Open Font License)

## Musik

`engine/audio.py` erzeugt 5 Stile (pop, house, trap, lofi, minimal). Stil, Tonart und Akkordfolge wechseln automatisch pro Video. Jeder Kanal hat seine eigene Stil-Auswahl, mit `"musik_stil"` im Auftrag lässt sich ein Stil erzwingen.
