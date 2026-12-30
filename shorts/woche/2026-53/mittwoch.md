# Mittwochs-Check KW 53 (Mi 30.12.2026, 10:13)

Grundlage: `shorts/statistik/<kanal>.json` und `auswertung.md` (Stand 30.12. 06:45 UTC). Videos dieser Woche sind 13–48 h alt,
Werte also Tendenzen. Geändert wurden nur Videos ab Donnerstag, die nicht in `shorts/hochgeladen/<kanal>.json` stehen.
Uploads pro Tag unverändert (Ersatz im selben Slot, S1 bleibt bei 6/Tag, Sa 1 Short + 1 langes Video je Kanal).

## Zahlen und Entscheidung je Kanal

| Kanal | Median (> 48 h) | Auffällig | Entscheidung |
|---|---|---|---|
| Professor Clever | 147 | **Darts Teil 4: 169 nach 85 h** (unter der Schwelle 300 aus regie.md). Feuerwerk 234 (19 h), Hauptstädte 35 (43 h), Harry Potter Teil 3 nur 5 (37 h) | Darts Teil 5 ersetzt durch "Was ist älter? Teil 2" |
| Du hast RECHT | 531 | **drei_dinge Silvester 961 nach 19 h** (2. Folge, 1. Folge 911), Feuerwerk aus Polen 1.025 (37 h), Neu ab Januar Teil 1 597 (13 h); Gutschein (Kaufen) 183 (43 h) | Fitnessstudio (Kaufen) ins Gewinner-Format drei_dinge umgebaut |
| FITWISE | 189 | Liegestütz-Fehler 940 (72 h), Challenge Tag 8 631 (44 h); 66 Tage 73 (20 h) | Keine Änderung: Gym-Basics läuft heute und Do schon, Sa ist voll (Kontingent), Mach mit muss 2× bleiben (Bre-Regel). Hinweis an Regie |
| Lohn LOGIK | 402 | Schätz mal Arbeitsleben 1.012 (62 h); diese Woche Schätz Mitte 545 (44 h), Friseur 129 (38 h), Mindestlohn-News 166 (47 h) | Keine Änderung: Schätz mal ist mit 4 weiteren Folgen schon stark eingeplant; beruf_raten erst n = 2 |
| Kochen für LAU | – | noch nicht verbunden | nichts |

Flop-Regel (n ≥ 3 und weit unter Median): kein Format erfüllt sie bei noch nicht hochgeladenen Videos (FITWISE `zahl` 106, n = 3, ist nicht eingeplant;
Lohn `brutto_netto` n = 2).

## Änderungen (2 Aufträge, freigabe.json aktualisiert, alte Einträge unter "entfernt", regie.md-Tabelle angepasst)

1. **quizgang Sa 02.01. 18:30:** `2026-53_12_darts_wm_teil5` → `2026-53_12b_was_ist_aelter_teil2`
   ("Was ist älter? Teil 2: Stufe 5 glaubt dir keiner 📠"). Spielart "Was ist älter?" lief 930 (Top 3). Themenwelt Geschichte damit 2× in der Woche
   (Mi + Sa, nicht hintereinander). Paare neu (keins aus KW 51 oder heute): Lego/Mondlandung, Buchdruck/Brille, Oreo/Titanic, Samurai-Ende/Revolver,
   Telefon/Fax. Richtige Karte wechselt die Seite (beim Probebild stand sie sonst immer links). Loops: Chip "Stufe 5 glaubt dir keiner", Re-Hook
   "Jetzt wird es schwer" vor Stufe 4, Auflösung Stufe 5 "Das Fax, über dreißig Jahre vor dem Telefon" + Balken 184 vs. 151 Jahre, Ende
   Punktzahl-Challenge (Regel 6). Test laenge A wie vorher. Kein anderes Video hatte Darts Teil 5 angekündigt.
2. **jura So 03.01. 12:30:** `2026-53_12_fitnessstudio_kuendigen` → `2026-53_12b_fitnessstudio_3_dinge`
   ("3 Dinge, die dein Fitnessstudio nicht darf 💪"). Gleiches Saison-Thema, jetzt im Gewinner-Format drei_dinge: E-Mail reicht (§ 309 Nr. 13),
   Kündigungsbutton (§ 312k), Nummer drei: nach der Erstlaufzeit 1 Monat Frist (§ 309 Nr. 9). Loops: "Nummer drei kennt fast keiner" →
   Re-Hook "Das Wichtigste kommt zum Schluss" → Auflösung Punkt 3 → nahtloser letzter Satz (Regel 6). Test laenge A wie vorher, ca. 115 Wörter.

Beide neu (kein Eintrag in `gerendert/`), "Shorts rendern" baut sie nach dem Push. Sprechtexte mit `sprechtext_probleme` geprüft: 0 Probleme.
Probebild der Quiz-Karten und des Balkens angesehen (Einheit auf "Jahre" gekürzt, "Jahre her" lief aus dem Bild).

## Faktenprüfung (Quellen auch in den Beschreibungen)
- Lego-Stein patentiert 28.01.1958: LEGO (lego.com, Stud-and-tube principle). Mondlandung 1969.
- Erste Brillen um 1290 in Italien, vermutlich Pisa: Museum of the History of Science Oxford (cabinet.ox.ac.uk). Gutenberg-Buchdruck um 1450.
- Erster Oreo verkauft 06.03.1912 (Wikipedia Oreo), Titanic gesunken 15.04.1912.
- Colt-Revolver US-Patent 1836: MIT Lemelson. Samurai-Schwertverbot (Haitōrei) 1876: thecollector.com. Formulierung im Video daher "Ende der Samurai"/
  "trugen ihre Schwerter bis 1876", nicht "Stand abgeschafft 1871" (Quelle nennt das Jahr nicht).
- Bain-Patent 27.05.1843 (Wikipedia Alexander Bain), Bell-Telefon 1876.
- § 309 Nr. 13 BGB (seit 01.10.2016 keine strengere Form als Textform in AGB, Fitnessstudio per E-Mail kündbar): Haufe ZAP Gesetzgebungsreport.
  § 309 Nr. 9 und § 312k aus dem bereits von Agent 4 geprüften Auftrag übernommen (gesetze-im-internet.de, Verbraucherzentrale).
  Offen: Wortlaut § 309 auf gesetze-im-internet.de konnte heute nicht abgerufen werden → Agent 4 bitte gegenlesen.

## Für die Regie am Sonntag
- FITWISE: Gym-Basics "so nicht" ist Gewinner (940). In KW 1 mehr Gym-Basics; dafür neue falsch-Animationen bestellen (z. B. Kreuzheben/Rudern rund).
- Lohn LOGIK: beruf_raten mit n ≥ 3 bewerten (Friseur 129, Kraftfahrer 333, Maurer ab heute). Versprochen: "Was verdient eigentlich ein Polizist?" (KW 1).
- Professor Clever: Harry Potter Teil 3 (5 Aufrufe) in YouTube Studio auf Einschränkung prüfen lassen. Darts-Reihe nach dem Finale beenden.
- jura: drei_dinge-Fitnessstudio auswerten; bei ≥ 531 als Regel.
