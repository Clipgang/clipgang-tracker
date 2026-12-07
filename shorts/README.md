# Shorts-Netzwerk

Fünf automatisierte YouTube-Shorts-Kanäle nach dem Clipgang-Prinzip, komplett kostenlos.

| Kanal | Ordner | Status |
|---|---|---|
| Quizgang | `kanaele/quizgang.py` | Renderer läuft (Format „5 Stufen“) |
| Gehaltscheck | `kanaele/gehaltscheck.py` | Renderer läuft (Szenen: hook, zahl, balken, text, ende) |
| Ist das legal? | – | folgt |
| Gym Fakten | – | folgt |
| 2-Euro-Küche | – | folgt |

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
