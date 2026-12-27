# Bau KW 53 (28.12.2026–03.01.2027)

Erstellt von Agent 3 am So 27.12.2026. Commit „Bau KW 53“ (c467f42). Hinweis: `mcp__claude-code-remote__add_repo` gab es in dieser Sitzung nicht, das Repo war schon geklont und Push ging direkt.

## Gebaut (Abschnitt „Für den Bau“)

| # | Baustein | Stand |
|---|---|---|
| 1 | FITWISE `ausfallschritt_falsch` | fertig: neue Animation (32 Frames, rotes Shirt, Frontalansicht, vorderes Knie knickt nach innen, Fuß bleibt). Quelle `branding/fitwise3d/fw_coach.html`, Frames `assets/fitwise/coach/ausfallschritt_falsch/`, in `meta.json` und `ZYKLUS` eingetragen. Auftrag 06 braucht keine Umstellung auf `kniebeuge_falsch`. Das Knie-nach-innen ist in der Frontalansicht erkennbar, aber nicht sehr stark; falls Agent 4 es zu schwach findet, Winkel in `fw_coach.html` erhöhen |
| 2 | jura 7 neue Szenen | fertig: `balkon_rakete`, `grenze_feuerwerk`, `silvesterparty`, `auto_rakete`, `boellerreste`, `fitnessstudio`, `katze_wohnung` (in `kanaele/jura.py`) |
| 3 | `kurz: true` | geprüft, nur Markierung. **Quiz-B-Ziel ≤ 38 s nicht erreicht:** B-Videos im Testrender 37,5–45,6 s (ohne Stimme geschätzt), mit Stimme gerendert 38,5–49,2 s, alle unter der 50-s-Grenze, keine QA-Warnung. Kürzere Texte in der Regie, wenn B wirklich kürzer sein soll |
| 4 | quizgang `entweder_oder` | geprüft (Standbilder Quiz 05): Karten „Eiffelturm“, „Pyramide“, „Mammuts“ passen, nichts abgeschnitten |
| 5 | gehaltscheck `einheit`/`nachkomma` | geprüft (Auftrag 06 mit „%“ und „€“): sauber |
| 6 | Kommentartexte in der Statistik | nicht gebaut (Statistik-Workflow), bleibt offen |

## Angepasste Aufträge / Korrekturen
- Keine Fakten geändert. Beim Test fielen zwei Szenenfehler auf und wurden im Renderer behoben (nicht im Auftrag): Kisten und Auto in `grenze_feuerwerk` schwebten, Uhr in `silvesterparty` ragte aus dem Bild, `auto_rakete` hatte eine schwarze Lücke in der Häuserreihe.
- Neu-Render eingetragen (`gerendert/<kanal>.neu.txt`), weil sie aus dem Regie-Lauf mit Ersatzbild kamen: jura 02, 05, 06, 07, 09, 11, 12 und gymfakten 06. Der Push löst „Shorts rendern“ nicht aus (Pfadfilter nur `auftraege/**`), deshalb Lauf per Hand gestartet (Lauf 52105459045).

## Testrender lokal (ohne Stimme, alle 73 Kurzvideos)
Alle 73 Shorts ohne Fehler gerendert, Standbilder aller neuen Szenen angesehen (jura 02, 05, 06, 07, 09, 11, 12; gymfakten 06; quizgang 05; gehaltscheck 06). Nichts abgeschnitten, Schrift überdeckt sich nicht, Inhalt in der Safe Zone. Lokal sind Wikimedia und Pexels gesperrt, die Foto-Auswahl (Quiz, Kochen, FITWISE-Fotos) ist nur in GitHub Actions prüfbar. Renderzeit lokal bei 5 Kanälen parallel auf 2 Kernen: ca. 25 s je jura-Video, ca. 1 Min. je anderes Video. Lange Videos nicht lokal gerendert (laufen nur auf GitHub).

## Läufe „Shorts rendern“
| Lauf | Ergebnis |
|---|---|
| 08:56 UTC (Regie-Push) | alle Kanäle durchgelaufen (success), jura/gymfakten mit Ersatzbild bei den neuen Szenen |
| 12:01 UTC (per Hand nach Bau) | quizgang 14, gehaltscheck 21, kochen 14, jura 14 (inkl. langes Video 6,6 Min.): **0 Fehler, 0 QA-Probleme**, Lautheit −14,0 bis −14,7 LUFS, Kurzvideos 27,8–51,9 s. gymfakten: 13 Shorts ohne Fehler, aber das lange Video scheiterte nach ca. 1 Std. (siehe unten) |
| 13:15 UTC (nach Fix in `lang.py`) | gymfakten langes Video „Neustart nach den Feiertagen“ gerendert: **9,9 Min.**, −15,0 LUFS, 0 QA-Probleme, 0 Fehler. Renderzeit des Jobs ca. 66 Min. (Sprachsynthese + 18.000 Frames) |

## Fehler beim langen FITWISE-Video (behoben)
`lang.py` stürzte in der Statistik-Karte ab (`AttributeError: 'list' object has no attribute 'get'`): der Auftrag liefert `statistik.werte` als Listen `[Label, Wert, Einheit]`, der Renderer erwartete Dicts. `lang.py` nimmt jetzt beide Formen. Beim Standbildtest (`SHORTS_LANG_STILLS=…`, lokal ohne Stimme, 21 Bilder) zusätzlich gefunden und behoben: Der Timer-Ring überdeckte die zweite Titelzeile („Gehen auf der Stelle“, „Kniebeuge zum Stuhl“); er sitzt jetzt unter dem Titel (Ring etwas kleiner). Tipp für Agent 2: `werte` bitte künftig als Dicts `{"label", "wert", "einheit"}` schreiben (wie in den Kurzvideos).

## Für Agent 4 (Qualität)
1. FITWISE 06 „Ausfallschritt“: Falsch-Phase ansehen (Knie nach innen, rotes Shirt) und prüfen, dass die Animation zum Text „Knie knickt nach innen“ passt.
2. jura 05 (51,2 s) und 12 (50,9 s) sind lang, aber unter 60 s. Szene 02 „Grenze/Polen“ und 07 „Auto/Rakete“ prüfen: bei 02 steht „Nur 3 Kisten!“ in der Sprechblase, das ist Spielhandlung, keine Rechtsaussage.
3. Fotos in Quiz, Kochen und FITWISE nur auf GitHub sichtbar: Stichproben aus dem Lager ansehen.
4. Lange Videos: jura 6,6 Min., FITWISE 9,9 Min. (Ziel erreicht); Kochen 5,8 Min. und Lohn LOGIK 7,4 Min. (Kochen unter 6 Min., im Mittwochs-Check melden). FITWISE-Timer: „Noch dreißig Sekunden“ soll bei 30 s Rest kommen.

## Offene Punkte
- Kommentartexte in `shorts/statistik/<kanal>.json`.
- Quiz-B-Texte kürzen, falls das Ziel ≤ 38 s gelten soll (Regie).
