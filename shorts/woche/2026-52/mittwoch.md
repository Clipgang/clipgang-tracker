# Mittwochs-Check KW 52 (Mi 23.12.2026, 10:13)

Grundlage: `shorts/statistik/<kanal>.json` und `auswertung.md` (Stand 23.12. 06:12 UTC). Videos dieser Woche sind
13–48 h alt, Werte also Tendenzen. Geändert wurden nur Videos ab Donnerstag, die nicht in `shorts/hochgeladen/<kanal>.json`
stehen. Uploads pro Tag unverändert (Ersatz im selben Slot, Upload-Grenzen eingehalten).

## Zahlen und Entscheidung je Kanal

| Kanal | Median (> 48 h) | Auffällig diese Woche | Entscheidung |
|---|---|---|---|
| Professor Clever | 107 | **Darts-WM Teil 3: 926** (37 h, 8,7× Median; Teil 1 525, Teil 2 367). Harry Potter Teil 2 247 (13 h), Avengers 26 (19 h), Wintersonnenwende 214 | Darts-Reihe Gewinner → Teil 4, 1 Video ersetzt |
| Du hast RECHT | 606 | drei_dinge "Chef im Urlaub" 829 (36 h, n = 1), Heiligabend arbeiten 598 (18 h); Balkonkraftwerk 87 (42 h) | Kein klares Signal, nichts geändert, Hypothese |
| FITWISE | 225 | Challenge Tag 1 557 (36 h); Tag 2 106 (12 h), Nacken 65 (24 h), Frühstück Teil 4 151 (48 h) | Gewinner-Reihen (Alltags-Hack, Challenge) sind schon eingeplant; kein Flop-Format mehr im Plan → nichts geändert |
| Lohn LOGIK | 147 | **Schätz mal: Mindestlohn im Jahr 787** (14 h, 5,4× Median); Gehaltsgrenzen 595, Pilot 390, Erzieher 345 | Schätz-mal Gewinner → Folge-Video, 1 Video ersetzt, 1 Teaser angepasst |
| Kochen für LAU | – | noch nicht verbunden | nichts |

Flop-Regel (n ≥ 3 und weit unter Median): FITWISE-Format `zahl` (102, n = 3) erfüllt sie, ist aber in KW 52 nicht mehr
eingeplant. Sonst kein Format.

## Änderungen (3 Aufträge, freigabe.json aktualisiert, alte Einträge unter "entfernt")

1. **quizgang Sa 26.12. 18:30:** `2026-52_12_wintersport_2027` → `2026-52_12b_darts_wm_teil4`
   ("Darts-WM Teil 4: Stufe 5 ist eine fiese Falle 🎯"). Wintersport statt Kopfrechnen ersetzt, damit die Themenwelt Sport bei
   2 Videos pro Woche bleibt (Bre-Regel). Loops: Chip "Stufe 5 ist eine fiese Falle", Re-Hook "Jetzt wird es schwer" vor Stufe 4
   (höchstes Finish 170), Auflösung Stufe 5: 169 lässt sich nicht auschecken, Ende "Morgen: Silvester weltweit" (= echtes nächstes
   Video, wie beim ersetzten Auftrag). Test `ende_teaser_vs_kommentar` Variante A wie vorher. Aktueller Bezug: Runde 3 startet am 27.12.,
   Greaves schlägt Clemens, Wright raus. Zahlenstrahl (neuer visual-Typ) und Balken an der Tafel.
2. **gehaltscheck So 27.12. 17:30:** `2026-52_13_master_lohnt` → `2026-52_13b_mindestlohn_arbeitsleben`
   ("Mindestlohn im ganzen Arbeitsleben: Schätz mal! 💶"). Gleiche Mechanik wie der Gewinner: Hook "über oder unter einer Million?",
   Countdown, Jahreszahl 30.368 €, Re-Hook "Jetzt nimm das mal fünfundvierzig", Auflösung 1.366.560 € brutto, Haken (netto weniger),
   Ende nahtlos zum Anfang (Test `loop_teaser_vs_nahtlos` Variante B wie vorher). Master-Video doppelte sich mit "Bank oder
   Programmierer" (23.12.).
3. **gehaltscheck So 27.12. 11:30:** `2026-52_12_urlaub_auszahlen` nur Teaser geändert ("Heute Abend: Millionär mit Mindestlohn?"
   statt "Lohnt sich der Master?"), damit der angekündigte Loop eingelöst wird. Eintrag in `gerendert/gehaltscheck.json` entfernt → wird neu gerendert.

Alle neuen Aufträge haben reihe, titel_muster, hook_art, loops, erster_kommentar. Sprechtexte mit `sprechtext_probleme` geprüft
(0 Probleme), lokal ohne Stimme probegerendert und Standbilder angesehen (Quiz: Zahlenstrahl-Einheit entfernt, weil sie die Skala
überdeckte; Lohn: Balken für 45 Jahre lief aus dem Bild, daher als Zahl-Szene mit Münzturm). "Shorts rendern" baut sie nach dem Push.

## Faktenprüfung (Quellen auch in den Beschreibungen)
- Darts-WM 2027: 128 Spieler, Runde 3 ab 27.12., Finale 03.01.2027: dartn.de (Stand 23.12.), ran.de Spielplan.
- Peter Wright 1:3 gegen Henry Coates, Runde der letzten 128, 18.12.2026: vavel.com. Wright Weltmeister 2020 und 2022.
- Beau Greaves 3:2 gegen Gabriel Clemens nach 0:2 (20.12.), zweite Frau in Runde 3 nach Fallon Sherrock: Reuters/Cyprus Mail (21.12.2026).
- 170 höchstes Finish (T20, T20, Bull); 169 nicht auscheckbar (nach 50 im Bull bleiben 119, mit zwei Pfeilen unmöglich; 161 = T20 T17 Bull,
  167 = T20 T19 Bull): eigene Rechnung nach Double-Out-Regel.
- Mindestlohn 14,60 € ab 01.01.2027 (13,90 € in 2026): MiLoV5 (gesetze-im-internet.de), IHK Hannover (01.12.2026).
- 45 Jahre = Versicherungszeit der Altersrente für besonders langjährig Versicherte: Deutsche Rentenversicherung. Rechnung
  14,60 × 40 × 52 = 30.368 €; × 45 = 1.366.560 € (Annahme ohne Erhöhungen, steht in der Beschreibung).

## Für den Bau
- Quiz-Zahlenstrahl: Die Einheit wird an beide Skalenenden geschrieben und überdeckt bei langen Wörtern ("Punkte") die Zahlen.
  Einheit kürzen oder unter die Skala setzen.
- Lohn-Balken: Bei sehr unterschiedlichen Werten (30.000 gegen 1,4 Mio.) verschwindet der größte Balken aus dem Bild. Münzturm-Höhe deckeln.

## Für die Regie am Sonntag
- Darts-WM Teil 4 auswerten; läuft er, Teil 5 vor dem Finale (03.01.) planen.
- jura: zweite drei_dinge-Folge einplanen (n = 2).
- FITWISE: Frühstück Teil 5 ist versprochen ("Teil 5: dein Frühstück!" am Ende von Teil 4), muss in KW 1 kommen.
