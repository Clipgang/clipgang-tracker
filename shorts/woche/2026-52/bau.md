# Bau KW 52 (21.–27.12.2026)

Erstellt von Agent 3 am So 20.12.2026. Commit „Bau KW 52“ (0af0d1f). Hinweis: `mcp__claude-code-remote__add_repo` gab es in dieser Sitzung nicht, das Repo war schon geklont und Push ging direkt.

## Gebaut (alle Punkte 1–8 aus „Für den Bau“)

| # | Baustein | Stand |
|---|---|---|
| 1 | **Renderer für lange Videos** `shorts/kanaele/lang.py` (alle vier Kanäle, 1920×1080, 30 fps) | fertig, Testrender ohne Stimme aller 4 Videos |
| 2 | jura `treppenhaus` | fertig (Türkranz, Lichterkette am Geländer, Nachbar zeigt auf die Deko) |
| 3 | jura `baum_strasse` + `szene_ersatz` | fertig; fehlt ein `szene_typ`, nimmt der Renderer jetzt `szene_ersatz` statt abzubrechen |
| 4 | jura `format: "drei_dinge"` | fertig: 3 verdeckte Karten bei „Rate die drei!“, Stempel „3 DINGE“, Karten klappen nacheinander auf |
| 5 | FITWISE `liegestuetz_falsch` | fertig: neue Low-Poly-Animation (rotes Shirt, Hüfte hängt durch), 32 Frames, Quelle in `branding/fitwise3d/fw_coach.html`. Nebenbei Fehler behoben: `uebung.fehler` als Text wurde Buchstabe für Buchstabe angezeigt |
| 6 | quizgang `zahlenstrahl` | fertig: wandernder „?“-Pfeil, bei der Auflösung gelber Pfeil auf dem Wert aus `antwort` |
| 7 | kochen `summe.vergleich` | fertig: roter durchgestrichener Fertig-Sticker + grüner „Du sparst 1,53 €“ (aus gesamt und Fertigpreis gerechnet) |
| 8 | Variante B ohne Teaser | geprüft (alle Renderer fragen `teaser` mit `.get`), kein Umbau nötig |
| 9 | Kommentartexte in der Statistik | nicht gebaut (Statistik-Workflow, nicht Bau); bleibt offen |

## Lange Videos (`lang.py`)
- **Ablauf:** Stimme je Absatz (FITWISE je Satz), Kapitel-Einblendung 2 s, Fortschrittsleiste mit Kapiteln oben, Satz-Untertitel unten (eine Zeile, y 940–1010, Inhalt darüber), ruhiger Push-in, Musik leise (Gain 0,16), feste Kanal-Stimme.
- **jura:** Pixel-Szene links (3×, scharf), rechts „Fall n von 8“, Titel, LEGAL/ILLEGAL-Knöpfe kurz vor dem Urteil, Stempel mit der ersten Satzhälfte nach „Die Antwort:“ (immer gelb, keine Ja/Nein-Farbe, damit nichts falsch bewertet wird), Hammer/Effekte wie im Short.
- **gymfakten:** Coach rechts, echter Timer mit Ring (30/60 s), Checks, Statistik-Karte. Sätze wie „Noch dreißig Sekunden“, „Fünf, vier, drei, zwei, eins“ und „Jetzt Liegestütze“ werden auf den Timer gelegt (je Satz eigene Stimme).
- **gehaltscheck:** Münzturm wächst, Zahl zählt hoch, Schild; rechts Ranking-Leiste füllt sich von Platz 10 bis 1.
- **kochen:** Foto (Pexels quer, Ken Burns), Gericht groß, Preis-Sticker, Wochenleiste mit Summe. `quellen.bild(..., quer=True)` neu.
- **Thumbnail** 1280×720 je Kanal (`<video>.thumb.jpg`, wird beim Upload mit `thumbnails.set` gesetzt), **Zeitmarken** `<video>.kapitel.txt` aus den echten Kapitelstarts; `hochladen.py` ersetzt damit den Block „Kapitel:“ in der Beschreibung (geschätzte Marken fallen weg). Lange Videos heißen im Log `youtube.com/watch?v=`.
- **Dateigröße:** CRF 27, max. 1,1 Mbit/s, Audio 128 kbit/s: ca. 3 MB je Minute bei Testläufen (jura 5,6 Min. = 16 MB). GitHub-Lager erlaubt höchstens 100 MB.
- **Renderzeit lokal ohne Stimme (Cloud-Container, 4 Videos gleichzeitig):** jura 5,6 Min. Video in 5,5 Min.; FITWISE (9,5 Min.) über 10 Min. Mit Stimme kommt die Sprachsynthese dazu.
- Stapel: `stapel.py` prüft bei `lang` alle Absätze aller Kapitel auf Sprechtext-Probleme, überschreibt das Thumbnail nicht.

## Angepasste Aufträge / Neu-Render
Eingetragen in `shorts/gerendert/<kanal>.neu.txt`, weil sie am Morgen mit Ersatzbild liefen: quizgang 07 und 11 (Zahlenstrahl), jura 02 (drei_dinge), gymfakten 12 (liegestuetz_falsch), kochen 02 (Vergleich). Keine Fakten verändert.

## Für Agent 4 (Qualität)
1. **Lange Videos** nach dem Rendern ansehen (Ton, Timer-Synchronität bei FITWISE: „Noch dreißig Sekunden“ soll bei 30 s Rest kommen; Untertitel; Ranking-Leiste Lohn LOGIK stimmt mit den Zahlen im Auftrag überein, Summe Kochen 4,53 €).
2. jura lang: Stempeltext ist die erste Satzhälfte nach „Die Antwort:“ (z. B. „MEISTENS NICHT“, „NEIN“). Wenn ein Kapitel anders gemeint ist, Auftrag anpassen.
3. Zeitmarken sind jetzt echt (aus dem Render); die „(Zeitmarken …)“-Zeile in der Beschreibung entfällt beim Upload.
4. Kochen-Fotos: lokal waren Pexels und Wikimedia gesperrt, Bildauswahl nur auf GitHub zu prüfen.

## Läufe „Shorts rendern“ (Stimme Qwen)
| Lauf | Ergebnis |
|---|---|
| 08:41 UTC (Regie-Push, alter Stand) | quizgang 14/14; jura 11/14 (treppenhaus, baum_strasse, lang fehlten); gymfakten 13/14, gehaltscheck 13/14, kochen 13/14 (je ohne langes Video) |
| 11:52 UTC (per Hand nach Bau) | **0 Fehler.** Lange Videos: FITWISE 9,3 Min. / 27 MB / Renderzeit 36 Min.; Lohn LOGIK 5,3 Min.; Kochen 5,3 Min.; jura 4,7 Min. Dazu jura 05 + 12 (neue Szenen), Neu-Render jura 02, gymfakten 12, kochen 02. quizgang 07/11 wurden abgelehnt (QA „zu lang“, altes Video blieb) |
| danach (nach Fix in `stapel.py`: bereits bekannte QA-Warnung ist kein Rückschritt) | quizgang 07 + 11 neu mit Zahlenstrahl gerendert; jura lang neu (Urteil-Stempel überdeckte lange Titel) – alles 0 Fehler, Lautheit -14 bis -16,6 LUFS |

Lange Videos sind alle im Lager (Branch `shorts-lager-<kanal>`) mit `.thumb.jpg`, `.kapitel.txt` und `.sprechtext.txt`.
Stichproben aus dem Lager angesehen: FITWISE (Timer, Checks, Untertitel), jura (Stempel, Punkte). Alle 70 Aufträge der KW 52 sind gerendert.

## Auffällig (für Agent 1/2/4)
- **Alle 14 Quiz-Videos der KW 52 sind 52–65 s lang** (Ziel max. 50 s, QA-Warnung). Die Texte sind zu lang für 5 Stufen; Regie sollte `sprechen` kürzen oder 4 statt 5 Stufen planen.
- **Lange Videos unter 6 Min.:** jura 4,6 · Lohn LOGIK 5,3 · Kochen 5,3 (nur FITWISE im Ziel mit 9,3). Für Wiedergabezeit/Werbeeinnahmen mehr Text je Kapitel oder mehr Kapitel planen (Faustregel: 6 Min. ≈ 850 Wörter plus Pausen).
- Untertitel zeigen den gesprochenen Text, Zahlen also ausgeschrieben („zweitausendsechsundzwanzig“). Besser lesbar wäre ein Feld `untertitel` je Absatz mit Ziffern; bei Bedarf einbauen.

## Offene Punkte
- Kommentartexte in `shorts/statistik/<kanal>.json` (Punkt 9) fehlen weiter.
