# Analyse KW 51 (14.–20.12.2026)

Erstellt von Agent 1 am So 13.12.2026, 09:30. Für Agent 2 (Regie).

## Auf einen Blick

- **Keine Zuschauer-Statistik vorhanden.** `shorts/statistik/` existiert nicht. `posts/statistik.md` ist der GTA-Clip-Kanal, nicht das Shorts-Netzwerk. Views, Wiedergabedauer, Abos und Kommentare der 5 Kanäle sind daher **unbekannt**, nichts davon wurde geschätzt.
  -> Ohne Statistik-Workflow für die Shorts-Kanäle (YouTube Data API, Views/Likes/Kommentare je Video nach `shorts/statistik/<kanal>.json`) bleibt Abschnitt 1 jede Woche leer. Vorschlag für Agent 3: Workflow analog zu `youtube.yml` bauen (kostenlos, nutzt die vorhandene Verbindung).
- Was in Code gezählt wurde (`shorts/hochgeladen/*.json`, Stand 13.12. 09:30):

| Kanal | Uploads geplant | davon live | älter als 72 h | erster Slot |
|---|---|---|---|---|
| quizgang (Professor Clever) | 16 | 14 | 8 | 07.12. 22:30 |
| jura (Du hast RECHT) | 7 | 5 | 0 | 10.12. 18:30 |
| gehaltscheck (Lohn LOGIK) | 0 | 0 | 0 | – |
| gymfakten (FITWISE) | 0 | 0 | 0 | – |
| kochen (Kochen für LAU) | 0 | 0 | 0 | – |

- **Auffällig (für Agent 4):** quizgang hatte am 08.12. **5 Uploads** (07:30, 12:30, 15:30, 2× 18:30), Limit ist 2 pro Tag. jura bringt seit Start nur ein Format (`ist_das_legal`), also 2× dasselbe Format pro Tag – verstößt gegen „nie 2 gleiche Formate am selben Tag“. quizgang-Titel folgen alle dem Muster „<Thema>-Quiz: <Frage>?“ – wirkt wie Template.
- gehaltscheck und gymfakten haben je 1 Auftrag, kochen keinen. S2 (Google-Cloud-Projekt) ist laut `einstellungen.json` noch anzulegen – das ist der Engpass für 3 von 5 Kanälen.
- **Pensum: keine Änderung** (Begründung in Abschnitt „Upload-Pensum“).

## Kalender 14.–20.12.2026

- Mo 14.12.: neue Supermarkt-Prospekte (KW 51), Weihnachtswoche-Angebote
- Di 15.12.: BGH-Verkündung Corona-Masken-Verfahren (~90 Verfahren, 2,3 Mrd. €) [aktiencheck, 03.12.](https://aktiencheck.de/artikel/corona-masken-bgh-entscheidet-am-15-dezember-ueber-23-milliarden-euro-wie-gross); VW-Haustarif Fortsetzung
- Mi 16.12.: Mr. Beast Games S3 (Prime), „Drei Haselnüsse für Aschenbrödel“ (Prime) [KinoCheck, 01.12.](https://kinocheck.de/news/ugv5th/alle-neuheiten-im-streaming-dezember-2026-kinocheck-streaming-guide)
- Do 17.12.: Kinostart **Dune: Part Three** [Filmstarts](https://www.filmstarts.de/filme-vorschau/de/); EZB-Zinsentscheid
- Fr 18.12.: Eisen & Stahl erste Tarifverhandlung [finanz.de, 04.12.](https://www.finanz.de/gehalt/tariferhoehung/)
- So 20.12.: 4. Advent; Panem-Filme bei HBO Max
- Laufend: **Darts-WM** 11.12.–03.01. (Ally Pally, DAZN/SPORT1, Pause 23.–27.12.) [dartstermine.de](https://dartstermine.de/darts-wm/)
- Danach: 21.12. Winteranfang, 24.12. Emily in Paris S6, 25.12. **Harry Potter-Serie S1** (HBO Max), 1.1. neue Gesetze/Mindestlohn
- Saison: Weihnachten, Jahresrückblicke, Neujahrsvorsätze (ab ~26.12. stark)

## Monetarisierung

- YPP-Schwellen (YouTube-Hilfe, nicht neu geprüft): 1.000 Abos + 10 Mio. Shorts-Views in 90 Tagen für Werbeeinnahmen; Vorstufe (Fan-Funding) 500 Abos + 3 Mio. Shorts-Views in 90 Tagen.
- Stand je Kanal: **unbekannt** (keine Abo-/View-Daten). Hochrechnung nicht möglich. Rechenbeispiel: 2 Shorts/Tag = 180 Videos in 90 Tagen; 10 Mio. / 180 = Ø 55.600 Views pro Video, 3 Mio. / 180 = Ø 16.700 Views pro Video. Das heißt: Monetarisierung kommt fast nur über einzelne Ausreißer-Videos, nicht über den Durchschnitt.
- Werbe-CPM (nur relevant für Shorts-Pool, Erfahrungswerte, ohne Quelle): Finanzen/Gehalt und Recht am höchsten, dann Fitness, dann Kochen, Quiz am niedrigsten. Deshalb lohnt es, S2 (gehaltscheck) schnell live zu bringen.
- Affiliate-Chancen (alles kostenlos über Amazon-Partnerprogramm o. Ä., Bre müsste sich anmelden):
  - gymfakten: Kreatin, Hanteln, Widerstandsbänder – Neujahrsvorsätze ab 26.12. = beste Zeit des Jahres.
  - kochen: Monsieur Cuisine compact bei Lidl 199 € statt 249 € (laut Aggregator, unbestätigt), Airfryer, Meal-Prep-Dosen.
  - gehaltscheck: Steuer-Apps/Bücher (Steuererklärung ab Januar), Depot für Altersvorsorgedepot 2027.
  - jura: kaum (Rechtsschutzversicherung = heikel, lieber nicht).

## Upload-Pensum (Regel `pensum_regel`)

- Mind. 3 Tage veröffentlicht: quizgang (seit 07.12.) und jura (seit 10.12., genau 3 Tage).
- Vergleich Median-Views (Videos > 72 h): **nicht möglich**, keine View-Daten; jura hat zudem noch kein Video > 72 h.
- quizgang ist ohnehin ausgenommen (bleibt bei 2, Bres Wunsch 08.12.).
- **Ergebnis: keine Änderung, alle Kanäle bleiben bei `max_pro_tag: 2`.** `einstellungen.json` unverändert. Nächste Woche: jura ist dann Kandidat (S1 hat 2 freie Plätze), wenn Zahlen da sind.

---

## quizgang (Professor Clever)

**Zahlen der Woche:** 14 Shorts live, 8 älter als 72 h. Views/Wiedergabe/Abos/Kommentare: keine Daten.

**Was funktioniert:** nicht messbar. Positiv: konstant 2 Slots (12:30/18:30), Weihnachts-Quiz zeitlich passend.

**Was nicht:** Themen bisher fast nur zeitlos (Kennzeichen, Hauptstädte, Tierbabys, Körper, Weltall) – laut Bres Vorgabe nur Lückenfüller. Titelmuster immer gleich („X-Quiz: …?“). 08.12. mit 5 Uploads überzogen.

**Top-Trends mit Quelle** (Hauptgrundlage laut Bre, 08.12.):

| # | Trend | Datum | Quelle | Quiz-Idee |
|---|---|---|---|---|
| 1 | Google-Jahresrückblick 2026: Top-Suchen Fußball-WM, Wal Ostsee, Irankrieg, Handball-EM, GTA 6, Hantavirus, „67“, Hitze, Claude, Christian Ulmen | 09.12. | [Netzwelt](https://www.netzwelt.de/news/261890-google-jahresrueckblick-2026-haben-deutschen-gesucht.html), [t3n](https://t3n.de/news/google-jahresrueckblick-2026-was-deutschland-am-meisten-gegoogelt-hat-1777817/) | „Was hat Deutschland 2026 am meisten gegoogelt? Rate die Plätze 1–5“ |
| 2 | Warum-Fragen 2026: „Warum ist Diesel teurer als Benzin?“ (Platz 1), „Warum darf man nicht in die Sonnenfinsternis gucken?“ | 09.12. | [OutdoorMonster](https://outdoormonster.de/news/google-suchtrends-2026-jahresrueckblick/) | „Die meistgegoogelten Warum-Fragen – weißt du die Antwort?“ |
| 3 | Jugendsprache: „Was bedeutet 67?“ (Was-Fragen Platz 4), „Was bedeutet FFF?“ (Platz 10) | 09.12. | [Netzwelt](https://www.netzwelt.de/news/261890-google-jahresrueckblick-2026-haben-deutschen-gesucht.html) | „Verstehst du Jugendsprache 2026?“ (Eltern vs. Kids) |
| 4 | Serien 2026: Stranger Things, Off Campus, GZSZ, Babylon Berlin, Heated Rivalry | 09.12. | [Netzwelt](https://www.netzwelt.de/news/261890-google-jahresrueckblick-2026-haben-deutschen-gesucht.html) | „Erkennst du die Serie am Emoji?“ |
| 5 | Sport-Persönlichkeiten 2026: Lindsey Vonn, Haaland, Arda Saatçi, Olise, Neuer, Undav, Kane | 09.12. | [Netzwelt](https://www.netzwelt.de/news/261890-google-jahresrueckblick-2026-haben-deutschen-gesucht.html) | „Sportjahr 2026: Wer ist das?“ (nur Text/Fakten, keine Fotos von Personen) |
| 6 | Darts-WM läuft (11.12.–03.01., Ally Pally) | laufend | [dartstermine.de](https://dartstermine.de/darts-wm/) | „Darts-Quiz: Wie viele Punkte sind maximal mit 3 Pfeilen?“ (180) |
| 7 | Dune: Part Three Kinostart 17.12. | 17.12. | [Filmstarts](https://www.filmstarts.de/filme-vorschau/de/) | „Wüsten-/Sci-Fi-Quiz“ (eigene Grafiken, keine Filmbilder) |
| 8 | Harry Potter-Serie S1 startet 25.12. (HBO Max) | 01.12. | [KinoCheck](https://kinocheck.de/news/ugv5th/alle-neuheiten-im-streaming-dezember-2026-kinocheck-streaming-guide) | „Harry-Potter-Quiz: Nur echte Fans schaffen 5/5“ |
| 9 | Mr. Beast Games S3 (16.12., Prime) | 01.12. | [KinoCheck](https://kinocheck.de/news/ugv5th/alle-neuheiten-im-streaming-dezember-2026-kinocheck-streaming-guide) | „Würdest du die Mr.-Beast-Challenge schaffen?“ (Schätzfragen) |
| 10 | Weihnachtsklassiker im Stream: Drei Haselnüsse für Aschenbrödel (16.12.), Panem (20.12.) | 01.12. | [KinoCheck](https://kinocheck.de/news/ugv5th/alle-neuheiten-im-streaming-dezember-2026-kinocheck-streaming-guide) | „Weihnachtsfilm am Zitat erkennen“ (eigene Formulierung, keine Originalzitate) |
| 11 | GTA 6 Top-5-Suche 2026; „GTA 6 in Real Life“ Dezember-Shorts-Trend | 09.12. / 03.12. | [Netzwelt](https://www.netzwelt.de/news/261890-google-jahresrueckblick-2026-haben-deutschen-gesucht.html), [Anijam](https://www.anijam.ai/blog/youtube-shorts-trends/) | „GTA 6 oder echtes Miami?“ (Fakten zu Florida) |
| 12 | Darf-Fragen 2026: „Darf man Salz streuen?“ (Platz 1) | 09.12. | [Netzwelt](https://www.netzwelt.de/news/261890-google-jahresrueckblick-2026-haben-deutschen-gesucht.html) | auch für jura nutzbar |

**10 Themenvorschläge** (nach erwarteter Wirkung):
1. Google-Jahresrückblick 2026 – Rate Platz 1–5 · Ranking-Quiz · brandaktuell, jeder kennt die Themen, Kommentare („Platz 3 hätte ich nie gedacht“)
2. Jugendsprache 2026 („67“, „FFF“) · Bedeutung erraten · polarisiert Generationen, hohe Kommentarquote
3. Harry Potter-Quiz zum Serienstart · 5 Fragen steigend schwer · riesiger Fandom, Start 25.12.
4. Warum-Fragen 2026 · „Weißt du die Antwort?“ · Neugier-Hook, Diesel/Benzin betrifft alle
5. Darts-WM-Quiz · Schätz-/Rechenfragen · läuft die ganze Woche, Sport1-Publikum
6. Serien-Emoji-Quiz 2026 · Emoji-Rätsel · visuell, schnell, teilbar
7. Sportjahr 2026 · „Wer ist das?“ über Fakten · Jahresrückblick-Stimmung
8. Weihnachtsfilm-Quiz · Handlung in 1 Satz erraten · passt zum 4. Advent
9. Mr. Beast Games · Schätzfragen (Geld, Teilnehmer) · junges Publikum
10. Dune/Wüsten-Quiz · Fakten zu Wüsten & Planeten · Kinostart-Push 17.12.

---

## jura (Du hast RECHT)

**Zahlen der Woche:** 5 Shorts live (seit 10.12.), keines älter als 72 h. Keine View-Daten.

**Was funktioniert:** Themen sind alltagsnah und saisonal (Eiskratzen, Weihnachtsmarkt, Umtausch). Quellen sauber im Auftrag (§-Link + Verbraucherzentrale).

**Was nicht:** nur ein Format (`ist_das_legal`), Titel immer „…: Ist das legal?“ – Format muss rotieren (z. B. „Mythos vs. Wahrheit“, „3 Dinge, die ab 2027 gelten“, „Was würdest du tun?“-Abstimmung).

**Top-Trends mit Quelle:**
- Darf-Fragen 2026 bei Google: 1 „Darf man Salz streuen?“, 4 „Darf man beim Autofahren essen?“, 10 „Darf man 30-Grad-Wäsche bei 40 Grad aufhängen?“ – [Netzwelt, 09.12.](https://www.netzwelt.de/news/261890-google-jahresrueckblick-2026-haben-deutschen-gesucht.html)
- Neue Regeln 2027: Deutschlandticket 66,80 €; Kinderkrankengeld 10 statt 15 Tage; Mehrwegpflicht Gastro ab 12.02.2027; austauschbare Akkus ab 18.02.2027; Bargeld-Obergrenze 10.000 € ab 10.07.2027 – [Verbraucherzentrale, Stand 04.12.](https://www.verbraucherzentrale.de/wissen/vertraege-reklamation/kundenrechte/neue-gesetze-2027-was-aendert-sich-fuer-verbraucherinnen-127791), [VZ NRW](https://www.verbraucherzentrale.nrw/aenderungen2027)
- Fluggastrechte-Reform erst ab 22.10.2027, Entschädigung bleibt 250/400/600 € – [Verbraucherzentrale](https://www.verbraucherzentrale.de/wissen/vertraege-reklamation/kundenrechte/neue-gesetze-2027-was-aendert-sich-fuer-verbraucherinnen-127791)
- BGH 15.12.: Corona-Masken-Milliardenstreit – [aktiencheck, 03.12.](https://aktiencheck.de/artikel/corona-masken-bgh-entscheidet-am-15-dezember-ueber-23-milliarden-euro-wie-gross) (eher News als Alltag)
- BAG-Entscheidungen 2026, alltagsnah: Freistellungsklauseln ohne Voraussetzungen unwirksam (5 AZR 108/25, 25.03.); Kopftuch als Ablehnungsgrund meist Diskriminierung (8 AZR 49/25) – [hensche.de](https://www.hensche.de/arbeitsrecht_aktuell_2026_rechtsprechung.html). Neue BAG-Urteile Nov/Dez nur als Aktenzeichen gelistet, Inhalt nicht geprüft.

**10 Themenvorschläge** (Norm/Quelle muss Agent 2 je Auftrag nachweisen):
1. Salz streuen vor dem Haus: erlaubt? · Ist das legal? · Google-Darf-Frage Platz 1, passt zu Winter
2. Beim Autofahren essen: Bußgeld? · Mythos vs. Wahrheit · Google-Darf-Frage Platz 4
3. Weihnachtsgeschenk nicht gefallen: Gutschein statt Geld? · Abstimmung · Saison (Umtausch-Video lief schon, anderer Winkel)
4. Silvester-Böller vor dem 31.12. zünden · Ist das legal? · Saison, Kaufstart 29.12.
5. Schnee nicht geräumt, Passant stürzt: wer haftet? · Was würdest du tun? · Winter-Alltag
6. Das ändert sich 2027 (Deutschlandticket, Kinderkrankengeld, Mindestlohn) · Liste „3 Regeln ab 1.1.“ · jeder betroffen, Jahreswechsel
7. Weihnachtsfeier: Muss ich hin? Ist das Arbeitszeit? · Ist das legal? · Saison
8. Lichterkette am Balkon: darf der Vermieter verbieten? · Abstimmung · Saison, Mieter-Thema
9. Paket vom Nachbarn angenommen und kaputt · Was würdest du tun? · Weihnachts-Paketflut
10. Krank zwischen den Jahren: Urlaubstag zurück? · Mythos vs. Wahrheit · Urlaub 24.–31.12.

---

## gehaltscheck (Lohn LOGIK)

**Zahlen der Woche:** noch kein Upload (S2 fehlt). 1 Auftrag vorhanden.

**Was funktioniert / was nicht:** keine Daten. Wichtigster Hebel: S2 einrichten, damit der Kanal mit dem vermutlich höchsten CPM startet.

**Top-Trends mit Quelle:**
- Mindestlohn ab 01.01.2027: 14,60 €/h (vorher 13,90). Vollzeit 2.530,67 € brutto; netto StKl 1 ≈ 1.787 €, StKl 3 ≈ 1.980 €, StKl 5 ≈ 1.504 € (+70 € ggü. 2026 in StKl 1) – [gehalts-tipp](https://www.gehalts-tipp.de/ratgeber/gehalt/mindestlohn-erhoehung/)
- Minijob-Grenze 633 €/Monat; Grundfreibetrag 12.564 €; Arbeitnehmer-Pauschbetrag 1.430 €; steuerfreie Sonntags-/Feiertagszuschläge bis 75 €/h – [Verbraucherzentrale](https://www.verbraucherzentrale.de/wissen/vertraege-reklamation/kundenrechte/neue-gesetze-2027-was-aendert-sich-fuer-verbraucherinnen-127791)
- Beitragsbemessungsgrenzen 2027: RV 8.850 €, KV 6.375 €/Monat – [gehaltdeutschland](https://gehaltdeutschland.de/was-aendert-sich-2027/)
- Tarife 2027: Metall +2,0 % ab 05/2027 + Einmalzahlung 150–450 €; Chemie +2,1 %; TV-L +2,0 %; Einzelhandel +2,0 %; Zeitarbeit +3,5 %; GDL +2,5 % – [finanz.de, 04.12.](https://www.finanz.de/gehalt/tariferhoehung/)
- Branchen-Mindestlöhne: Pflegefachkraft 21,58 € (ab 07/2027), Dachdecker 17,10 €, Mindest-Azubivergütung 764 € – [finanz.de](https://www.finanz.de/gehalt/tariferhoehung/)
- Offene Runden: VW-Haustarif 15.12., Eisen & Stahl 18.12. – [finanz.de](https://www.finanz.de/gehalt/tariferhoehung/)

**10 Themenvorschläge:**
1. Mindestlohn 2027: Was bleibt netto? · Zahlen-Animation brutto→netto · betrifft Millionen, ab 1.1.
2. Pflegefachkraft vs. Dachdecker vs. Elektriker: Mindestlohn 2027 · Vergleich/Ranking · „Wer verdient mehr?“-Kommentare
3. Minijob 633 €: Wie viele Stunden darfst du? · Rechenfrage · Schüler/Studenten-Zielgruppe
4. Arbeiten an Weihnachten: Zuschläge bis 75 €/h steuerfrei · Erklärung · Saison
5. Tarifrunde 2027: Wer bekommt wie viel mehr? · Ranking 6 Branchen · aktuelle Zahlen
6. Azubi-Gehalt 2027: 764 € Minimum · Schock-Hook · Ausbildungsstart-Planung
7. Ab wann zahlst du Spitzensteuer? (70.601 €) · „Schätz mal“ · Neugier
8. Gehaltscheck: Zugbegleiter nach GDL-Abschluss · Beruf in den News · aktuell
9. Gutverdiener zahlen 2027 bis ~102 €/Monat mehr Sozialabgaben · Erklärung · überraschende Zahl
10. VW-Haustarif: Nullrunde? · News-Short (nach 15.12., nur mit Quelle) · aktuell, große Firma

---

## gymfakten (FITWISE)

**Zahlen der Woche:** noch kein Upload (S2 fehlt). 1 Auftrag (Muskelkater).

**Was funktioniert / was nicht:** keine Daten.

**Top-Trends mit Quelle:**
- Strava Year in Sport (01.12.): >500 Mio. Kraft-Workouts 2026, Krafttraining +50 % ggü. Vorjahr, drittbeliebteste Aktivität; Gen-Z-Kraftsportler mehr als verdoppelt; HYROX-Aktivitäten mehr als verdoppelt; Montag beliebtester Krafttag – [Strava](https://press.strava.com/articles/fads-out-future-proofing-in-stravas-13th-year-in-sport-trend-report-reveals-strength-training-is-booming-as-gen-z-focuses-on-long-term-health)
- NASM-Umfrage (10.12., 484 Profis): 2027 = „Jahr der Muskeln“; 84 % erwarten mehr Nachfrage nach Krafttraining für Gesundheit; GLP-1-Nutzer brauchen Muskelerhalt (69 %) – [GlobeNewswire](https://www.globenewswire.com/news-release/2026/12/10/3419356/0/en/fitness-pros-say-2027-is-the-year-of-muscle-as-strength-becomes-a-health-strategy.html) (Herausgeber = Zertifizierungsanbieter, Interessenkonflikt)
- Kreatin-Studie „Muskelaufbau auch ohne Training“ (ScienceDaily, 12.12.) – Seite nicht abrufbar, **unbestätigt**; nur verwenden, wenn Agent 2 die Originalstudie findet.
- Saison: Neujahrsvorsätze (Gym-Anmeldungen ab Januar), Weihnachtsessen/Kalorien.

**10 Themenvorschläge:**
1. Krafttraining +50 %: Warum plötzlich alle Gewichte heben · Fakten-Short · Strava-Zahlen, Neujahr
2. Neujahrsvorsatz: Warum 80 % im Februar aufhören (Zahl nur mit Quelle) · Mythos/Fakt · Saison ab 26.12.
3. Abnehmspritze (GLP-1) und Muskelverlust · Erklärung · großes Thema, 69 %-Zahl
4. HYROX: Was ist das und warum verdoppelt? · Erklär-Short · Trendsport
5. Kreatin ohne Training? · Mythos vs. Fakt · nur mit Originalstudie
6. Montag = Krafttag: Warum der Wochentag egal ist · Fakt · Strava-Zahl als Hook
7. Weihnachtsessen: Wie lange joggen für 1 Gänsekeule? · Rechen-Short · Saison (Kalorien mit Quelle, kein Diät-Druck)
8. 2× pro Woche Kraft reicht? · Fakt mit Studie · häufigste Frequenz laut Strava
9. Muskelkater: hilft Dehnen? · Mythos · Auftrag existiert schon
10. Gen-Z-Frauen heben mehr als Männer · Überraschungs-Fakt · Strava-Zahl, teilbar

---

## kochen (Kochen für LAU)

**Zahlen der Woche:** noch kein Upload, kein Auftrag (S2 fehlt).

**Was funktioniert / was nicht:** keine Daten.

**Top-Trends mit Quelle** (Prospekt-Preise von Aggregatoren, vor Verwendung auf lidl.de/aldi-sued.de prüfen):
- Lidl KW 51 (14.–19.12.): Schweinekoteletts 5,49 €/kg (ab Do), Hafermastgans 4,2 kg 37,99 €, Deluxe Wildlachsfilet 700 g 7,99 € – [Prospektwelten, 10.12.](https://www.prospektwelten.com/lidl-prospekt/)
- Lidl KW 51 laut zweitem Aggregator (KI-erstellt, unzuverlässig): Kerrygold 250 g 0,88 € (Lidl Plus), Barilla 1 kg 1,35 € (Lidl Plus) – [prospektderwoche](https://prospektderwoche.de/prospekt/lidl-prospekt-14-12-2026-19-12-2026-3)
- Preise Nov. 2026 (Destatis via tagesschau): Eier +15,6 % zum Vorjahr, Butter −3,4 % zum Vormonat, Gemüse +2,8 % – [lomazoma, 10.12.](https://lomazoma.com/verbraucherpreise-teure-eier-billige-butter/)
- Saisongemüse Dezember: Grünkohl, Rosenkohl, Rotkohl, Wirsing, Pastinake, Lauch, Feldsalat (Saisonkalender, allgemein bekannt; Quelle z. B. BZfE-Saisonkalender im Auftrag nennen).

**10 Themenvorschläge:**
1. Weihnachtsessen für 4 unter 15 € · Preis-Sticker-Rezept · Saison, Spar-Hook
2. Gans 37,99 € vs. Schweinebraten: Was ist günstiger pro Portion? · Vergleich · Lidl-Angebot
3. Eier 15 % teurer: 3 Rezepte ohne Ei · Spar-Short · aktuelle Preiszahl
4. Grünkohl-Pfanne in 15 Min. · Saisonrezept · günstig, satt
5. Reste vom Weihnachtsessen: 3 Ideen · Rezept · 26.12.-Bedarf (für Folgewoche vormerken)
6. Rosenkohl, den sogar Kinder essen · Rezept · Polarisierung, Kommentare
7. Pasta-Vorrat: 1 kg für 1,35 € = 8 Portionen · Preis pro Portion · Angebot (nach Prüfung)
8. Schweinekotelett 5,49 €/kg: Ofen-Blech-Gericht · Angebot · ab Do
9. Plätzchen mit 5 Zutaten · Backen · Advent
10. Rotkohl selbst vs. Glas: Preisvergleich · Vergleich · Weihnachtsklassiker

---

## Format-Hinweise (alle Kanäle)

- Dezember-Shorts-Trends: „GTA 6 in Real Life“, Lip-Sync „He Wanna Pay Full Price“; Hook in den ersten 2–3 s, Untertitel (viele schauen ohne Ton), Erklär-Shorts 45–60 s – [Anijam, aktualisiert 03.12.](https://www.anijam.ai/blog/youtube-shorts-trends/) (Anbieterseite, Zahlen ohne Quelle)
- Serienformate und „Beleg zeigen“ funktionieren – [mean.ceo, 09.12.](https://blog.mean.ceo/youtube-shorts-trends-december-2026/)
- Jahresrückblick-Formate („2026 in 30 Sekunden“) haben nur bis ~31.12. Wirkung – diese Woche priorisieren.

## Offene Punkte für Bre (über Agent 4)

1. Statistik-Workflow für die 5 Shorts-Kanäle fehlt – ohne ihn keine echte Analyse, kein Pensum-Vergleich.
2. S2 (Google-Cloud-Projekt) anlegen, sonst bleiben gehaltscheck, gymfakten, kochen offline.
3. quizgang hatte am 08.12. 5 Uploads – Upload-Limit prüfen.
