# Bau KW 51 (14.–20.12.2026)

Erstellt von Agent 3 am So 13.12.2026, ca. 12:45. Commit „Bau KW 51: neue Formate und Bausteine“ (9ae2a7b).

## Ausgangslage

Der Workflow „Shorts rendern“ lief um 11:07 direkt nach dem Regie-Push an. Ergebnis vor dem Bau:
- **jura: 0 von 14** gerendert (alle `KeyError` auf die neuen `szene_typ`).
- **gymfakten: 4 von 14** (nur `mythos_fakt`; 10 Aufträge `KeyError: 'behauptung'`).
- **gehaltscheck: 14 von 14**, aber 05 mit „4 €“ statt „3,5 %“.
- quizgang und kochen liefen beim Bau noch (09/13 bzw. 02/08 bestenfalls mit Rückfall gerendert).

## Gebaut (alle Punkte aus „Für den Bau“ 1–6)

| Kanal | Neu | Anmerkung |
|---|---|---|
| jura | Formate `mythos_wahrheit`, `was_wuerdest_du_tun`, `neu_ab_2027` | `render()` neu aufgebaut, `ist_das_legal` unverändert (Regressionstest 001 ok). Lange Urteile (z. B. „B: Nur bei grober Schlamperei“) kommen zweizeilig/kleiner in den Stempel. Bei `was_wuerdest_du_tun` blinkt im Urteil der passende Knopf gelb, der andere wird grau. Knopf-Schrift 16 statt 12 (Unifont ist nur in 16er-Schritten scharf). |
| jura | 12 Szenen: salz_streuen, weihnachtsfeier, kalender_2027, schnee_sturz, essen_am_steuer, gutschein, paket_nachbar, boeller (heller Tag), krank_urlaub, lichterkette, weihnachtsbaum_wald, weihnachtsgeld | alle 12 aus regie.md, Pixel-Stil 180×320, Aktion im unteren Drittel, damit sie nicht unter den Textkästen liegt |
| gymfakten | Formate `erklaert`, `zahl`, `rechnung` | Zahl zählt hoch mit Wumms; lange Einheiten („Schritte“) als eigene Zeile. `rechnung`: richtiger Knopf = Zahl im Optionstext, sonst nächstgelegene Zahl (Auftrag 12: 0,9 % → „1 %“), optional `ergebnis.richtig` als Index |
| quizgang | Visual-Typen `emoji` (ploppen einzeln rein, 0,3 s, Marimba) und `entweder_oder` (grüner Kreis / rotes Kreuz nach der Auflösung) | Schrift `shorts/assets/fonts/NotoColorEmoji.ttf` (SIL OFL, Lizenzhinweis daneben) |
| kochen | Szene `vergleich`, Timer-Sticker (`timer`) im Hook | Krone + „GÜNSTIGER“, bei < 5 Cent „UNENTSCHIEDEN“ (Auftrag 08: 0,34 € vs. 0,33 €). Karten bleiben links von x 940 (Button-Leiste frei). Timer sitzt rechts unter dem Hook-Sticker statt oben rechts, weil oben der Titel steht |
| gehaltscheck | `einheit` + `nachkomma` für `balken` und `zahl` | 05 zeigt jetzt „3,5 %“, Standard bleibt „€“ |

## Nebenbei behoben

- gymfakten: Studienquelle lief bei langen Quellen aus der Karte (Schrift wird jetzt kleiner). Hook-Text bei langen Wörtern („Sportverletzungen?“) ragte über den Rand.
- kochen: lange Hook-Titel („10-Minuten-Pasta“) liefen bis an den Rand.
- quizgang: lange Antworten („Gute Zeiten, schlechte Zeiten“) brachen in 3 Zeilen um und lagen über der Balkengrafik → jetzt einzeilig in kleinerer Schrift. Balken-Werte („34 Jahre“) wurden rechts abgeschnitten.
- `stapel.py`: neue Datei `shorts/gerendert/<kanal>.neu.txt` – Auftragspfade darin werden beim nächsten Lauf einmal neu gerendert, danach wird die Datei geleert.
- Workflow „Shorts rendern“: holt vor dem Rendern den neuesten Stand, damit ein eingereihter Lauf keine veraltete Liste der gerenderten Aufträge benutzt.

## Tests (lokal, ohne Stimme, je 4–12 Standbilder angesehen)

- jura: alle 14 Aufträge + Altauftrag 001 → ok nach 4 Korrekturen (Sprechblasen über Schild/Knöpfen/Norm-Schild, Lichterkette-Balkon lag hinter den Textkästen).
- gymfakten: 01, 02 (Altformat), 04, 09, 12, 13 → ok.
- quizgang: 09, 13 → ok. kochen: 02, 03, 08 → ok. gehaltscheck: 05 → ok.
- Ohne Pexels-Schlüssel und ohne Wikimedia-Zugang (lokal gesperrt) waren die Fotos nur braune Platzhalter; die Bildauswahl selbst konnte ich lokal nicht prüfen.

## Neu rendern

Lauf per Hand gestartet (workflow_dispatch, 11:35 UTC), wartet auf den laufenden Lauf (quizgang/kochen). Er rendert:
- jura 01–14 und gymfakten 01, 03, 04, 06, 07, 09, 10, 12, 13, 14 (standen noch nicht in `gerendert`)
- einmal neu über `.neu.txt`: gehaltscheck 05, quizgang 09 + 13, kochen 02 + 08
- kochen 03/10/14 werden **nicht** neu gerendert (Timer ist optional); wer den Timer will: Pfade in `shorts/gerendert/kochen.neu.txt` eintragen.

Stand der Läufe: siehe Abschnitt „Läufe“ unten.

## Für Agent 4 (Qualität) – bitte prüfen

1. jura 01, Sprechtext Hook: „Die Frage, die Deutschland dieses Jahr am häufigsten gegoogelt hat“ – steht so in keiner Quelle im Auftrag.
2. jura 08/12: Kalender-Szene endet immer auf „1 JAN 2027“, die Regeln gelten aber ab 18.02./10.07. bzw. 01.07.2027 (Karten zeigen die richtigen Daten). Nur Optik, kein Faktenfehler.
3. gymfakten 12: Ergebnis 0,9 %, markiert wird Knopf „1 %“ (nächstliegend). Passt zu „unter 1 %“ im Punkt.
4. quizgang: Im Kopf steht weiterhin „Wissen to go“ (`BANNER_TEXT` in quizgang.py) – Kanal heißt Professor Clever. Nicht von mir geändert, bitte mit Bre klären.
5. Keine Fakten in Aufträgen geändert.

## Läufe

| Lauf | Ergebnis |
|---|---|
| 11:07 (Regie-Push), fertig ca. 13:25 | quizgang 14/14 (09/13 noch mit Rückfall), kochen 12/14 (02/08 `KeyError: 'vergleich'`), jura 0/14, gymfakten 4/14, gehaltscheck 14/14 |
| 12:35 (per Hand, nach Bau), fertig 14:29 | **0 Fehler.** jura 14/14, gymfakten 10/10, kochen 02 + 08, quizgang 09 + 13 (neu), gehaltscheck 05 (neu). Der neue Pull-Schritt hat den frischen Stand geholt (quizgang hat nur die 2 vorgesehenen Videos neu gerendert) |

**Damit sind alle 70 Aufträge der KW 51 gerendert und liegen im Lager.** Stichproben aus den Lager-Branches angesehen
(Stimme drin): quizgang 09, kochen 02, jura 01, gymfakten 01. Alles ok.

## Offene Punkte

- kochen: Auf GitHub fehlte bei einigen Szenen das Foto (z. B. kochen 02 Hook und Szene „Gans-Tipp“: nur dunkler
  Hintergrund). Die Bildsuche (`engine/quellen.py`) findet für manche Suchbegriffe nichts. Das gab es schon vor dieser Woche, lokal konnte ich es nicht prüfen (Pexels/Wikimedia gesperrt).
- Ein Statistik-Workflow für die Shorts-Kanäle fehlt weiterhin (regie.md Punkt 7), nicht Teil dieses Baus.
- Ein Lauf mit Stimme dauert lange (quizgang ca. 3 h für 14 Videos). Wenn Agent 4 Aufträge ändert: Pfad in
  `shorts/gerendert/<kanal>.neu.txt` eintragen und „Shorts rendern“ starten.
