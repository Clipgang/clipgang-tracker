# Lizenzen der Werkzeuge und Medien (Shorts-Netzwerk)

Regel: nur Lizenzen, die Monetarisierung erlauben (CC0, CC-BY mit Namensnennung, MIT/Apache/ISC/GPL-Werkzeuge).
Kein CC-BY-NC/ND. Jede neue Quelle hier eintragen.

## Sounds
| Quelle | Lizenz | Nutzung | Namensnennung |
|---|---|---|---|
| SFX Kit by Wyzowl, https://github.com/wyzowl/sfx-kit | CC0 1.0 (gemeinfrei, kommerziell erlaubt) | 67 kuratierte Effekte in `shorts/assets/sfx/<kategorie>/`, Einzelnachweis in `shorts/assets/sfx/LIZENZEN.json` | nicht nötig (CC0); daher kein Eintrag in `<video>.nachweise.txt` |
| Eigene Synth-Klänge (`shorts/engine/audio.py`) | eigener Code | Musik, Fallback-Effekte | – |

Geprüft, aber (noch) nicht genutzt:
- Openverse (api.openverse.org): aus der Bau-Umgebung nicht erreichbar (Netz-Allowlist). Wenn später genutzt: nur
  `license=cc0,by`, CC-BY-Sounds mit Urheber in LIZENZEN.json und automatisch in die Nachweise.
- Earshot SFX (itch.io): Lizenztext im Download nicht prüfbar (kein Zugriff) → nicht übernommen.

## Werkzeuge
| Werkzeug | Lizenz | Status |
|---|---|---|
| numpy, Pillow, ffmpeg | BSD / HPND / LGPL-GPL | im Einsatz |
| librosa | ISC | optional (`engine/takt.py: beats_messen`), Beat-Sync nutzt das bekannte Tempo der eigenen Musik |
| pixelfx (https://github.com/patch-gg/pixelfx) | MIT | geplant für jura (Stufe 3, offen) |
| Manim Community Edition | MIT | geplant (Stufe 3, offen) |
| three.js | MIT | Stil-Vorlagen in `shorts/branding/stiltest/` |
| Remotion | eigene Lizenz: kostenlos für Einzelpersonen/Firmen bis 3 Mitarbeiter, beim Einbau prüfen | nicht eingebaut |
| lemo-opuscar | nur Code MIT; Doku und Stil-Prompts CC BY-NC 4.0 → NICHT übernehmen | nicht eingebaut |
| Blender | GPL (Werkzeug, erzeugte Modelle gehören uns) | nicht eingebaut |
