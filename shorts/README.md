# Shorts-Netzwerk

Fünf automatisierte YouTube-Shorts-Kanäle nach dem Clipgang-Prinzip, komplett kostenlos.

| Kanal | Ordner | Status |
|---|---|---|
| Quizgang | `kanaele/quizgang.py` | Renderer läuft (Format „5 Stufen“) |
| Gehaltscheck | `kanaele/gehaltscheck.py` | Renderer läuft (Szenen: hook, zahl, balken, text, ende) |
| Ist das legal? | – | folgt |
| Gym Fakten | `kanaele/gymfakten.py` | Renderer läuft (Mythos oder Fakt) |
| 2-Euro-Küche | `kanaele/kochen.py` | Renderer mit Stimme + automatischer Bildsuche (Test läuft) |

## Ablauf

1. Claude legt pro Woche 14 Aufträge pro Kanal als JSON in `auftraege/<kanal>/` ab.
2. Der Workflow **„Shorts rendern“** startet beim Push automatisch und rendert alles Neue.
3. Fertige Videos liegen beim Lauf unter **Artifacts → shorts-fertig**.
4. Upload pro Kanal folgt, sobald die Kanäle verbunden sind.

## Standards (alle Kanäle)

- 1080×1920, 30 fps, H.264, Ton auf ca. -14 LUFS
- Hook in der ersten Sekunde, Inhalt in der Safe Zone (y 220–1500)
- Musik und Sounds selbst erzeugt (`engine/audio.py`), keine Lizenzprobleme
- Schrift: Inter (SIL Open Font License)

## Musik

`engine/audio.py` erzeugt 5 Stile (pop, house, trap, lofi, minimal). Stil, Tonart und Akkordfolge wechseln automatisch pro Video. Jeder Kanal hat seine eigene Stil-Auswahl, mit `"musik_stil"` im Auftrag lässt sich ein Stil erzwingen.
