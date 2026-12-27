# Qualität KW 53 (28.12.2026–03.01.2027)

Erstellt von Agent 4 am So 27.12.2026, ca. 16:30. Geprüft: alle 77 Aufträge (73 Shorts + 4 lange Videos), Fakten je Kanal gegen
Quellen (Web), 73 gerenderte Shorts aus dem Lager mit je 6 Standbildern (0,1 s, 2 s, 25 %, 50 %, 75 %, Ende).
`mcp__claude-code-remote__add_repo` gab es in dieser Sitzung nicht; Repo war geklont, Push direkt.

## Ergebnis

| Kanal | freigegeben | neu gerendert (`neu.txt`) | nur Beschreibung | gestrichen |
|---|---|---|---|---|
| quizgang | 14/14 | 6 (01, 04, 05, 11, 12, 14) | 07, 10 | – |
| jura | 14/14 | 5 (06, 08, 09, 13, L1) | – | – |
| gymfakten | 14/14 | 7 (03, 04, 06, 08, 10, 12, L1) | 01 | – |
| gehaltscheck | 21/21 | 3 (06, 11, L1) | – | – |
| kochen | 14/14 | 9 (02, 03, 04, 06, 07, 10, 11, 13, L1) | alle (Quarkname) | – (Kanal nicht verbunden) |

30 Neu-Renders, der Push startet „Shorts rendern“. „Shorts hochladen“ hängt in derselben Warteschlange (`shorts-lager`) und lädt
erst danach. Freigabe-Liste: `freigabe.json` (77 Videos). Pensum geprüft: S1 = 6 und S2 = 5 Uploads pro Tag (Grenze 6).

## Fakten (Korrekturen)

- **quizgang:** 01 Einwohner Australien auf ABS 2024/25 aktualisiert (Sydney 5,6 / Melbourne 5,4 / Canberra 0,5 Mio.).
  11 „41 % ohne Vorsatz“ widersprüchlich (DAK sagt: 41 % haben einen) → neue Frage: 63 % der 14- bis 29-Jährigen; „fast zwei Drittel“.
  14 GTA 6 erschien am 19.11.2026 → Frage 4 ersetzt (vorher Wiederholung von 51_11). **Wiederholungen aus den letzten 4 Wochen ersetzt:**
  04 (2 Fragen aus 52_12), 05 (3 Paare aus 51_13, neuer Titel „Dose oder Dosenöffner“), 12 (3 Fragen aus 51_02, jetzt Littler,
  Scheibenhöhe, erste WM 1978). 07/10 nur Quellen-Links. 02, 03, 06, 08, 09, 13 ok (Chinesisches Neujahr 06.02.2027 = Ziege bestätigt).
- **jura:** 13 **Kernaussage falsch:** „ab 18.02. müssen Handy-Akkus austauschbar sein“ gilt nicht für Smartphones (Ökodesign-VO 2023/1670)
  → umformuliert; Stromsteuer jetzt „sinkt“ (Bundesrat 18.12.), Führerschein-Frist 19.01.2027 bestätigt. 08 „an jedem Werktag“ →
  „montags bis freitags“ (Samstag ist Werktag). 09 Anlieger muss den Gehweg reinigen, auch wenn andere geböllert haben (Satzung).
  06 Silvester: erweiterte Toleranz, aber keine feste Uhrzeit (Mieterbund). L1 drei Absolutaussagen entschärft (§§ 553, 536c BGB).
  01–05, 07, 10–12 ok, alle Aktenzeichen bestätigt, alle Beschreibungen mit „keine Rechtsberatung“.
- **gymfakten:** 03 „zehn statt acht“ → „statt sechs“ (Tag 4 hatte 6). 04 unbelegter Satz „darum hören viele im Februar auf“ raus.
  06/08 „fast alle“/„macht wertlos“ und Studienkarte „ACSM 2026“ (steht so nicht im Position Stand) ersetzt. 10 „du bist wach“ und
  Reihenfolge der Punkte korrigiert. 12 Tag-14-Test verglich mit einem Test, den es an Tag 1 nicht gab → Vergleich mit Tag-1-Aufgabe.
  **L1:** „Dehnen erspart Muskelkater“ falsch (Cochrane CD004577) → raus. Lally 2010 (66 Tage) und DGE 30 g bestätigt.
- **gehaltscheck:** 11 Bildzeile „zahlst du nicht mehr Krankenkasse“ falsch → „steigt dein Beitrag nicht mehr“. 06 Neujahr und Silvester
  ab 14 Uhr beide 125 % (§ 3b EStG) → Text angepasst, Beispiel „bis zu 25 €“. L1 falsche Überleitung zu Platz 4 und Widerspruch
  Friseur/Erzieher behoben. Alle Differenzen nachgerechnet, Median/Durchschnitt überall richtig benannt.
- **kochen:** Reis 0,14 €/100 g statt 0,10 → 11 jetzt 46 Cent, L1 jetzt **7,63 €** statt 7,51 €. Mehl 0,59 €/kg → 13 jetzt 52 Cent.
  04 Feta zum Preis gibt es nicht → Hirtenkäse, 73 Cent. 02, 03, 07, 10, 13 fehlende Kochschritte ergänzt (Pilze braten, Suppe kochen,
  Quark verwenden). L1: Eier-Rechnung und Reisreste (einfrieren statt 3 Tage Kühlschrank) korrigiert. Aktionspreise Aldi Nord/Netto
  (kaufDA) nicht abrufbar, `preise_geprueft` bleibt false.

Nicht selbst gelesen (Proxy/Freigabe): Verbraucherzentrale-Silvesterseite, Atlas zur deutschen Alltagssprache, Entgeltatlas-Werte
Berufskraftfahrer (Stand KW 52 bestätigt), DGE-FAQ-Seite. Inhalte über Ersatzquellen geprüft.

## Länge und Ton (automatische QA)

0 Warnungen. Shorts 27,8–51,2 s, Quiz 38,5–49,2 s (≤ 50). Lautheit −14,0 bis −15,0 LUFS. Lange Videos: jura 6,6 · Lohn LOGIK 7,4 ·
FITWISE 9,9 · **Kochen 5,8 Min. (unter 6)** → Regie: nächstes langes Kochvideo mit mehr Text. Quiz-B (kurz) nicht ≤ 38 s (Bau),
der Längentest läuft also mit kleinerem Abstand. Whisper-Verständlichkeit nicht gemessen. `sprechtext_probleme` über alle 77: 0.

## Bild (Standbilder)

- **quizgang:** Hook-Text bei 0,1 s weiter nur halb eingeblendet („Hau…“, „Ha… St…“) – Regel 10 verletzt, seit KW 52 offen.
  Kopfschild immer noch „WISSEN TO GO“ statt Professor Clever. 04 Zahlenstrahl Preisgeld: Beschriftungen laufen ineinander.
- **jura:** 01 Norm-Schild „§§ 195, 199 BGB“ überdeckt Stempel „DOCH GÜLTIG“, 05 Norm-Schild rechts abgeschnitten („…der Sta“),
  12 Schild „FIT-CLUB“ scheint durch die Textbox. Lesbar, nicht kritisch. Neue Szenen (Balkon, Party, Böllerreste, Katze) passen.
- **gymfakten:** 01/04 große Titelzeile überlappt den Untertitel bei 25 %, „Morgen: Tag …“-Schild überdeckt „geschafft!“ am Ende.
  06 Ausfallschritt-Animation passt zum Text. Safe Zone ok.
- **gehaltscheck:** sauber, Zahlen lesbar, Quelle unten.
- **kochen:** viele Szenen ohne Foto (dunkler Hintergrund), 03 Foto zeigt Suppe mit Pizzabrot. Kanal nicht verbunden, unkritisch.

## Regeln

Titel ≤ 70 Zeichen, ≤ 6 Hashtags, keiner vorn; Pflichtfelder in allen 73 Shorts; je Kanal ein A/B-Test (`laenge_kurz_vs_normal`);
nie zwei gleiche Formate am Tag (quizgang 14× `5stufen` mit 4 Spielarten, gymfakten 13× `erklaert` mit 4 Reihen – wie KW 52 geduldet).
Keine KI-Kennzeichnung nötig (eigene Animationen). Teaser-Kette Lohn LOGIK intakt.

## Upload-Kontrolle

Läufe seit 20.12.: rendern 4× ok / 1× abgebrochen (ersetzt), hochladen 20× ok / 1× Fehler (23.12., „Set up job“ jura, GitHub-Störung,
nächster Lauf ok), Statistik 17× ok. KW 52: alle freigegebenen Videos von quizgang, jura, gymfakten, gehaltscheck hochgeladen.
`warnungen.md`: keine. Hinweis: erster Kommentar fehlt auf allen 4 Kanälen (Berechtigung).

## Für den Bau (Agent 3)

1. quizgang: Hook-Text ab Bild 1 voll lesbar (Einblendung weg oder < 0,1 s) – seit KW 52 offen. Kopfschild „Professor Clever“.
2. quizgang: Zahlenstrahl mit großen Zahlen (Preisgeld) – Beschriftung kürzen (100k) oder weniger Marken.
3. jura: Norm-Schild auf Bildbreite begrenzen (Schrift schrumpfen), nicht über Stempel/Untertitel legen.
4. gymfakten: Titel max. 3 Zeilen bzw. Untertitel tiefer; Teaser-Schild am Ende nicht über „geschafft!“.
5. quizgang 05 neu: Karten „Dosenöffner“, „Streichholz“, „Stegosaurus“ im Render prüfen (Mittwoch).

## Für Regie / Mittwochs-Check

- quizgang 12 Darts Teil 5 nur, wenn Teil 4 ≥ 300 Aufrufe; quizgang 11: bringt die DAK vor dem 02.01. eine neue Umfrage, Frage 5 anpassen.
- Regie-Tabelle nennt alte Titel bei kochen 04, 11, 13, L1 (Preise jetzt 73 / 46 / 52 Cent, 7,63 €).
- Lohn LOGIK 18: Arbeitnehmer-Pauschbetrag 2027 evtl. 1.430 € (geplant) – Video sagt korrekt 2026.
