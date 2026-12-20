# Analyse KW 52 (21.–27.12.2026)

Erstellt von Agent 1 am So 20.12.2026, ca. 09:30. Grundlage: `shorts/statistik/auswertung.md` und `uebersicht.md`
(Stand 20.12.2026 05:14 UTC, nicht nachgerechnet), Regelbücher, Trend-Recherche vom 20.12. (Quellen unten).

## Auf einen Blick

| Kanal | Abos (Zuwachs 7 Tage) | Aufrufe gesamt | Median (> 72 h) | Bestes Muster | Entscheidung |
|---|---|---|---|---|---|
| Du hast RECHT (jura) | 1 (+0) | 11.448 | **925** | ist_das_legal 1.013, Frage-Titel | Pensum würde auf 3 steigen, geht aber nicht (S1 voll, siehe unten) |
| FITWISE (gymfakten) | 3 (+3) | 3.242 | 151 | Morgenslot 243 vs. Abend 16 | 30-Tage-Challenge startet |
| Lohn LOGIK (gehaltscheck) | 1 (+1) | 1.349 | 117 | konkrete Schwellen (Rente 647, Spitzensteuer 427) | Hauptreihe "Was verdient …?" startet |
| Professor Clever (quizgang) | 1 (+1) | 5.055 | 83 | Aussage-Titel 616 vs. Frage 78 | nur noch Aussage-/Challenge-Titel |
| Kochen für LAU (kochen) | – | – | – | nicht verbunden | Aufträge laufen vor, Daten fehlen |

**Wichtigste Erkenntnis:** Aufrufe kommen, Abos nicht. 21.000 Aufrufe haben zusammen 6 Abos gebracht (rund 0,3 pro 1.000).
Kommentare liegen bei 0–0,5 pro 1.000. Der Hebel für 10.000 Abos ist deshalb nicht mehr Reichweite, sondern Bindung:
Serien mit Folgennummer, Gründe zum Abonnieren ("damit du Tag 8 nicht verpasst") und Kommentar-Anlässe. Dazu kommt:
Der automatische erste Kommentar läuft auf keinem Kanal (Berechtigung fehlt, `warnungen.md`). **Bre muss die vier Kanäle
neu verbinden**, damit die Kommentar-Fragen erscheinen (Agent 4 nimmt das in die Sonntags-Nachricht).

## A/B-Tests der Vorwoche (KW 51)

- **Kein echter A/B-Test lief.** In keinem KW-51-Auftrag steht ein `test`-Feld, die Auswertung zeigt deshalb keine Test-Tabelle.
  Ursache: Regie KW 51 wurde vor der Test-Pflicht geschrieben, die Loop-Pflicht kam erst am 14./16.12. dazu.
- **Gruppe "Loop-Art"** (Auswertung): jura antwort_ueberrascht 1.039 (n = 1) gegen zweite_regel 542 (n = 1); gymfakten
  aufloesung_morgens 11 (n = 1, aber Abendslot). Alle n = 1 → nur Hinweis, keine Regel. Die übrigen Loop-Videos sind < 48 h alt.
- **Ersatzweise belastbare Vergleiche aus der Auswertung (n ≥ 3):** quizgang Aussage- vs. Frage-Titel (616 vs. 78, n = 5/16),
  quizgang 18 Uhr vs. 12 Uhr (174 vs. 72), jura Mittag vs. Abend (≈ 1.000 vs. 518–690), gymfakten 07:00 vs. 19:00 (243 vs. 16),
  jura Frage-Titel (1.003, n = 13). Diese sind als Regeln bzw. Hypothesen in die Regelbücher übernommen.
- **KW 52:** Jeder Kanal fährt genau einen Test, alle zum Loop-Ende (Pflicht aus 2_regie.md, Punkt 7):
  jura, gymfakten, gehaltscheck, kochen `loop_teaser_vs_nahtlos` (A = Teaser aufs nächste Video, B = letzter Satz führt nahtlos in
  den Hook, ohne Teaser-Karte); quizgang `ende_teaser_vs_kommentar` (A = Teaser, B = Punktzahl-Challenge in die Kommentare).
  Varianten im Schachbrett verteilt (Tag + Slot), damit Slot und Wochentag den Test nicht verzerren.
  Nächste Tests in dieser Reihenfolge: Länge kurz vs. normal (KW 1), Slot (KW 2: jura 12:30/16:00, gehaltscheck 11:30 vs. 17:30).

## Regelbücher aktualisiert

- quizgang: + Aussage-Titel (Regel), + Fan-/Ereignis-Themen schlagen Schulthemen (Regel), + Abendslot (Regel), Länge 35–45 s bestätigt.
- jura: ist_das_legal und Frage-Titel bestätigt; + Miete/Arbeit/Nachbarn/Saison statt Verkehr (Regel), + kurz halten (Regel). Mittag-Slot als Hypothese.
- gymfakten: + Morgenslot (Regel), + Nutzwert schlägt Trend mit Zahlen belegt. Alte Mythos-Hypothesen raus.
- gehaltscheck: + konkrete Schwellen statt allgemeiner Mindestlohn-Videos (Regel), + junge Zielgruppe (Regel).
- kochen: nur Bau-Regel, sonst Hypothesen (keine Daten).
Alle Regelbücher ≤ 15 Regeln. Widerlegt und gestrichen: nichts Bewiesenes; veraltete Hypothesen (3D-Spielzeug-Test, Mythos-oder-Fakt-Reste) entfernt.

## Upload-Pensum (Entscheidung: keine Änderung)

- Bester Kanal nach Median (> 72 h): **jura 925**, 6× so hoch wie der nächste (gymfakten 151). Nach Leitlinie bekäme jura `max_pro_tag: 3`.
- S1 (quizgang 2, jura 2, gymfakten 2) ist voll. Für jura 3 müsste ein Kanal nach S2. Das geht technisch **nicht ohne Bre**:
  Der Upload nutzt pro Projekt eigene OAuth-Zugangsdaten (`YT_SHORTS_*` für S1, `YT_SHORTS2_*` für S2, `shorts/hochladen.py`),
  das gespeicherte `YT_REFRESH_<KANAL>` gehört zum S1-Client. Ein Wechsel in `einstellungen.json` würde die Uploads des
  verschobenen Kanals abbrechen lassen.
- Der beste Kanal mit Platz wäre gehaltscheck (S2, Median 117). Der liegt unter dem Median der anderen (151) und würde nach der
  Rückfall-Regel sofort wieder auf 2 fallen. Mehr schwache Videos bringen keine Abos. Daher keine Erhöhung.
- **Für mehr jura-Videos** (Empfehlung an Bre, über Agent 4): entweder gymfakten einmal mit dem S2-Client neu verbinden
  (dann gymfakten → S2, jura → 3/Tag) oder ein drittes Google-Cloud-Projekt S3 anlegen (kostenlos). Danach setzt Agent 1 jura auf 3.

## Monetarisierung und Wachstum

YPP-Schwellen: volles Partnerprogramm 1.000 Abos + 10 Mio. Shorts-Aufrufe in 90 Tagen (oder 4.000 h Wiedergabezeit bei langen
Videos); Einstieg (Fan-Funding) 500 Abos + 3 Mio. Shorts-Aufrufe in 90 Tagen oder 3.000 h.

| Kanal | Abos | Zuwachs/Woche | Hochrechnung 1.000 Abos | Shorts-Aufrufe bisher | Hochrechnung 10.000 Abos |
|---|---|---|---|---|---|
| jura | 1 | 0 | nicht absehbar | 11.448 (in gut 10 Tagen) | nicht absehbar |
| gymfakten | 3 | 3 | ≈ 6 Jahre bei gleichem Tempo | 3.242 | nicht absehbar |
| gehaltscheck | 1 | 1 | nicht absehbar | 1.349 | nicht absehbar |
| quizgang | 1 | 1 | nicht absehbar | 5.055 | nicht absehbar |

Hochrechnungen sind bei 0–3 Abos pro Woche sinnlos. Ehrlich: Mit dem jetzigen Abo-Verhältnis (netzwerkweit 0,3 pro 1.000) bräuchte ein Kanal
über 3 Mio. Aufrufe für 1.000 Abos, jura (1 Abo auf 11.448) noch viel mehr. CPM: jura (Recht), gehaltscheck (Finanzen/Karriere) haben die höchsten Werbe-CPMs der fünf
Nischen; Quiz den niedrigsten. Affiliate passt am ehesten bei kochen (Küchengeräte) und gymfakten (Matte, Bänder) – erst ab 1.000 Abos sinnvoll.

**3 Maßnahmen pro Kanal für Abos (an die Regie):**
- Alle: Serien mit Folgennummer und einem Grund zum Abonnieren im letzten Satz ("Abonnier, damit du Tag acht nicht verpasst").
  Kommentar-Anlass in jedem Video (Punktzahl, Tipp, Erfahrung). Lange Videos als Abo-Magnet (Samstag).
- jura: Anker-Format 4×, Miete/Arbeit/Nachbarn/Silvester; neue Reihe "Neu ab 2027" (Teil 2 und 3); Mitspielen mit Punkten im langen Video.
- gymfakten: 30-Tage-Challenge (tägliche Folge = Abo-Grund), Morgen-Videos mit Mitmach-Nutzen, Gym-Basics falsch/richtig.
- gehaltscheck: Hauptreihe "Was verdient eigentlich …?" mit Berufsvergleich und Tipp-Aufforderung; Schwellen-Videos ("Ab diesem Gehalt …").
- quizgang: Fan-Quiz zu laufenden Ereignissen (Avengers, Darts, Harry Potter Teil 2), Aussage-Titel, Punktzahl-Challenge.

## Lange Videos

Erste Folgen am Sa 26.12. 17:00 (jura, gymfakten, gehaltscheck, kochen). Themen aus den Top-Shorts, Stellschrauben und Basis
in `shorts/agenten/lernen_lang.md`. Noch keine Zahlen ("Lange Videos" fehlt in `uebersicht.md`).
**Risiko:** Ein 16:9-Renderer ist laut `3_bau.md` geplant, aber noch nicht gebaut. Agent 3 muss ihn bis Do 24.12. fertig haben.

## Clipgang

Clipgang_DE (GTA 6) liegt bei 0–50 Aufrufen pro Clip (posts/statistik.md, 17.–19.12.). Nichts Übertragbares mit Beleg.
Umgekehrt für Clipgang interessant: Aussage-Titel mit Versprechen ("Nur echte Fans …") und Morgen-/Mittagsslots schlagen bei uns
Frage-Titel und späte Abende. GTA VI steht auf Platz 5 der YouTube-Trends 2026 in Deutschland (YouTube-Blog, 02.12.2026).

---

## Professor Clever (quizgang)

**Zahlen der Woche:** 25 Videos live, Median 83 (> 72 h), Likes 8,5/1k, Kommentare 0,2/1k. Top 3: Harry Potter "Nur echte Fans
wissen Frage 5" 1.013 · Darts-WM "Nur echte Fans schaffen 5 von 5" 678 · Wissenschaft "Das schafft fast keiner" 616.
Flop 3: Weltall 19 · Sport 10 · Essen 4 (alle zeitlos, alle mit Frage-Titel). Neu stark: Serien-Emojis 688 (42 h), "Warum ist der Himmel blau?" 409.
**Was funktioniert:** Fan-Themen + Aussage-Titel mit Versprechen, Abendslot, 40–55 s. Emoji-Spielart.
**Was nicht:** Frage-Titel ("Weißt du …?"), zeitlose Schulthemen, Rückblick-Quiz (Google 48), > 55 s.
**Top-Trends (mit Quelle):**
1. Avengers: Doomsday, Kinostart DE 16.12. (2 Tage vor USA), Russo-Brüder, Downey Jr. als Doom – serienjunkies.de, 17.12.2026 https://www.serienjunkies.de/buzz/kino-doctor-doom-greift-paul-128602.html
2. Dune: Teil 3, Kinostart 17.12. ("Dunesday") – ebd.; moviepilot https://www.moviepilot.de/news/dunesday-4-wochen-countdown-1165571
3. Darts-WM: Price (#3), Clayton (#5), Wade (#8) raus, Weihnachtspause 24.–26.12., Finale 03.01. – darts-wm.org, 18.12.2026 https://darts-wm.org/nachrichten/darts-wm-ergebnisse/ ; SPOX 19.12.2026
4. YouTube-Jahresrückblick 2026: Trends WM, Michael Jackson, KATSEYE, Squishy, GTA VI; Creator Nr. 1 Arda Saatçi – blog.youtube, 02.12.2026 https://blog.youtube/intl/de-de/creator-and-artist-stories/youtube-recap-deutschland-2026/
5. 75. Vierschanzentournee ab 28.12., erstmals mit Frauen – heidelberg24, 16.12.2026 https://www.heidelberg24.de/sport/vierschanzentournee-2026-27-alle-termine-und-ergebnisse-zr-94641535.html
6. Handball-Heim-WM 13.–31.01.2027, Vorrunde München, Finale Köln – Stuttgarter Zeitung, 06.10.2026 https://www.stuttgarter-zeitung.de/sport/sport-mix/deutscher-spielplan-handball-wm-2027-wann-ist-das-erste-deutschland-spiel-gegner-und-termine-79539722.html
7. Weihnachtsessen-Preise: Butter 0,99 €, Kartoffeln +23 %, Gänsebrust 8,99 € – klamm.de, 18.12.2026; ms-aktuell.de, 24.11.2026
8. Neu ab 2027: Mindestlohn 14,60 €, Kindergeld 267 €, Minijob 633 € – Verbraucherzentrale, Stand 04.12.2026
9. Wintersonnenwende Mo 21.12. (längste Nacht) – Kalender
10. Weihnachten 24.–26.12., Silvester/Neujahr – Kalender
**10 Themenvorschläge (nach erwarteter Wirkung):**
1. Avengers: Doomsday, Fan-Quiz, Aussage-Titel (Kinostart, Fandom = Top-Muster)
2. Harry Potter Teil 2 (Gewinner-Reihe 1.013)
3. Darts-WM Teil 3: Favoriten-Killer (Reihe läuft, Turnier läuft)
4. Emoji-Rätsel: Weihnachtslieder (Emoji-Spielart 688)
5. YouTube 2026 (Rückblick mit Aussage-Titel als Gegenprobe)
6. Weihnachtsessen-Preise, Schätzfragen (News + Alltag)
7. Silvester weltweit, Wahr oder falsch (Anlass)
8. Tournee & Heim-WM (Sport-Ereignis steht bevor)
9. Geld ab Januar, Schätzfragen (betrifft alle)
10. Wintersonnenwende / Tiere im Winter / Kopfrechnen-Falle (Lückenfüller mit Twist)

## Du hast RECHT (jura)

**Zahlen der Woche:** 19 live, Median 925, Likes 7,9/1k (ist_das_legal). Top 3: Vermieter-Schlüssel 1.041 · Paket Nachbar 1.039 ·
unbestelltes Paket 1.037; neu Böller vor Silvester 1.106 (41 h). Flop 3: Burger am Steuer 29 · Gehweg-Parken 14 · Schnee-Sturz 1 (auffällig, prüfen).
**Was funktioniert:** ist_das_legal (1.013, n = 9), Frage-Titel, Miete/Pakete/Nachbarn/Saison, unter 40 s, Mittag.
was_wuerdest_du_tun hat die meisten Kommentare (1,9/1k).
**Was nicht:** Verkehr, Abendslots 19 Uhr (518), Aussage-Titel (734, n = 2).
**Top-Trends:**
1. BGH 25.11.2026, VIII ZR 248/25: Balkonkraftwerk, Optik kein Grund für Nein – Mietervereinigung Berlin, 26.11.2026 https://www.mietervereinigung-berlin.de/news/bgh-balkonkraftwerk-urteil-mieter-2026.html
2. Neue Gesetze 2027 (Kindergeld 267 €, Riester-Stopp, Frühstart-Rente, Bargeld-Obergrenze ab 10.07.2027) – Verbraucherzentrale, 04.12.2026 https://www.verbraucherzentrale.de/wissen/vertraege-reklamation/kundenrechte/neue-gesetze-2027-was-aendert-sich-fuer-verbraucherinnen-127791
3. BGH V ZR 108/25 (06.11.2026): Wohnungseigentümer, Mietausfall durch gemeinsame Wasserleitung – verbraucherschutzforum.berlin, 03.12.2026
4. LG Bad Kreuznach 27.11.2026 (nicht rechtskräftig): Bank muss 25.000 € nach Online-Banking-Betrug erstatten (§ 675u BGB) – ebd.
5. Silvester: Böllerverbotszonen, Schutzorte § 23 1. SprengV – Anlass 31.12.
6. Heiligabend/Silvester kein Feiertag – Anlass
7. Rückgabe nach Weihnachten (Widerruf ab Erhalt) – Anlass
**10 Themenvorschläge:**
1. Balkonkraftwerk: Darf der Vermieter Nein sagen? (BGH neu, Miete)
2. Musst du an Heiligabend arbeiten? (Anlass, Arbeit, Abstimmung)
3. Paket weg: Händler sagt Pech gehabt? (Pakete laufen)
4. Böller neben Fachwerkhaus/Krankenhaus (Silvester-Anschluss an Top-Video)
5. Schlüssel verloren: ganze Schließanlage zahlen? (Miete, BGH)
6. Geschenk nach Trennung zurück? Ausnahme Verlobung (Loop 2 eingebaut)
7. Ohne Kassenbon keine Reklamation? (Mythos, nach Weihnachten)
8. Online-Rückgabe nach Weihnachten (Frist-Loop)
9. Neu ab 2027 Teil 2/3: Kindergeld, Riester, Rente
10. 3 Dinge, die dein Chef im Urlaub nicht darf (neues Format drei_dinge)

## FITWISE (gymfakten)

**Zahlen der Woche:** 13 live, Median 151, Abos 3. Top: 7.000 Schritte 878 · Frühstück in 2 Min. 604 · Crunches 489.
Flop: Krafttraining +50 % 14 · Frühstück Teil 2 11 (abends) · Weihnachtspause 9.
**Was funktioniert:** 07:30-Slot (243 vs. 16), Nutzwert mit konkreter Zahl, Mach mit (151).
**Was nicht:** 19:30-Slot, Trend-Fakten ohne Handlung, Alltags-Hack ohne Zahl.
**Top-Trends:**
1. BJSM Dez. 2026 (Hong et al.): kurze intensive Alltagsbewegung (Treppe, zum Bus) mit weniger Demenz verbunden, 7 Einheiten −26 %, 18 −48 % (Beobachtung) – Fitbook, 09.12.2026 https://www.fitbook.de/gesundheit/bewegung-senkt-demenz-risiko
2. ACSM Position Stand 2026: Jedes Krafttraining besser als keins, 2×/Woche, Eigengewicht reicht – Ärzteblatt, 16.03.2026; Runner's World 15.08.2026
3. Abwechslungsreiche Bewegung −19 % Sterberisiko (Harvard, BMJ Medicine) – aponet, 30.04.2026
4. Neujahrsvorsätze ab 01.01. → Challenge-Start jetzt
5. Feiertage: Festessen, Sitzen, Bewegungsmangel
**10 Themenvorschläge:**
1. 30-Tage-Challenge Tag 1–7 (Serie = Abo-Grund, Neujahr)
2. Frühstück Teil 4: Rührei aus der Tasse (Versprechen aus Teil 3 einlösen)
3. Treppen-Trick 15 s (neue Studie, Alltag)
4. Kniebeuge falsch/richtig (Gym-Basics)
5. Nach dem Festessen gehen (Anlass, Mach mit)
6. Nacken vom Handy lösen (Büro, Mach mit)
7. Liegestütz falsch/richtig
8. 10 Minuten ohne Geräte (langes Video)
9. Hüfte lösen nach dem Sitzen (KW 1)
10. Einschlafen nach Silvester (KW 1)

## Lohn LOGIK (gehaltscheck)

**Zahlen der Woche:** 12 live, Median 117. Top: Rente "Ab diesem Gehalt" 647 (13 h) · Spitzensteuersatz 427 · Weihnachtszuschlag 329.
Flop: Mindestlohn netto 9 · Grundfreibetrag 9 · Mindestlohn seit 2015 1 · Chef-Kosten 1.
**Was funktioniert:** Schwellen ("Ab diesem Gehalt …"), Anlass (Weihnachten), Minijob/Azubi.
**Was nicht:** Mindestlohn-Wiederholungen, abstrakte Steuer-Erklärungen.
**Top-Trends:**
1. Gehaltsgrenzen 2027 (BBG 6.375/8.850 €, Versicherungspflichtgrenze 84.150 €) – Verbraucherzentrale, 04.12.2026
2. Minijob 633 €, Ausnahme 2 Monate bis 1.266 € – web.de, 20.10.2026 https://web.de/magazine/ratgeber/job-gehalt/aendert-2027-minijob-42855940
3. Azubi 4. Lehrjahr mind. 1.070 € (Beginn 2027) – news.de, 11.12.2026
4. Berufsgehälter Pilot 129.500 €, Fluglotse 108.000 € (Durchschnitt) – karrierebibel.de, 30.11.2026 https://karrierebibel.de/bestbezahlte-berufe/
5. Entgeltatlas-Mediane für 100 Berufe – Merkur/leinetal24 (Stand 06/2024)
6. Resturlaub zum Jahresende (BAG 9 AZR 423/16)
**10 Themenvorschläge:**
1. Pilot oder Fluglotse? (Vergleich, Hauptreihe)
2. Gehaltsgrenzen 2027 Top 5 (Schwellen-Muster)
3. Resturlaub verfällt am 31.12.? (Anlass, Geldwert)
4. Bank oder Programmierer? (Überraschung)
5. Azubi-Lohn-Leiter 1.–4. Jahr (junge Zielgruppe)
6. Minijob-Ausnahme (Minijob lief)
7. Ab diesem Gehalt privat versichern (Schwelle)
8. Lehrer Grundschule vs. Gymnasium
9. Lohnt sich der Master?
10. Erzieher: Was verdient man wirklich?

## Kochen für LAU (kochen)

**Zahlen:** keine (nicht verbunden, kein Upload-Protokoll). Aufträge laufen vor, damit beim Start Material da ist.
**Top-Trends:**
1. Butter 250 g 0,99 € bei Aldi/Lidl seit 25.11. – ms-aktuell.de, 24.11.2026 https://ms-aktuell.de/welt/butterpreis-aldi-lidl-24-11-2026/
2. Aldi senkt Nudeln (0,59 €), Lasagneplatten (0,99 €), Olivenöl – ms-aktuell.de, 07.12.2026 https://ms-aktuell.de/welt/aldi-lidl-preissenkung-07-12-2026/
3. Kartoffeln +23 % (1,16 €/kg), Würstchen-Set 5,18 € (−0,50 €) – klamm.de, 18.12.2026
4. Reste nach Weihnachten, Silvester (Raclette, Linsen)
**10 Themenvorschläge:** Pasta mit Butter 46 ct · Kartoffelsalat selbst vs. fertig · Lasagne für 6 · Kartoffelpuffer · Milchreis ·
Ofen-Rote-Bete · Arme Ritter · Tomatensuppe 15 Min. · Bratkartoffeln aus Resten · Lebkuchen-Tiramisu (dazu Pizzatoast, Linsensuppe, Raclette).

## Quellen (Trend-Recherche 20.12.2026)
- https://www.serienjunkies.de/buzz/kino-doctor-doom-greift-paul-128602.html
- https://darts-wm.org/nachrichten/darts-wm-ergebnisse/ · https://www.spox.com/darts/news/darts-wm-2027-kompletter-spielplan-und-turnierbaum-alle-paarungen-ergebnisse-sowie-termine-bei-der-weltmeisterschaft-im-ueberblick/bltaf6cbe0d1225cd44
- https://blog.youtube/intl/de-de/creator-and-artist-stories/youtube-recap-deutschland-2026/
- https://www.heidelberg24.de/sport/vierschanzentournee-2026-27-alle-termine-und-ergebnisse-zr-94641535.html
- https://www.stuttgarter-zeitung.de/sport/sport-mix/deutscher-spielplan-handball-wm-2027-wann-ist-das-erste-deutschland-spiel-gegner-und-termine-79539722.html
- https://www.verbraucherzentrale.de/wissen/vertraege-reklamation/kundenrechte/neue-gesetze-2027-was-aendert-sich-fuer-verbraucherinnen-127791
- https://www.news.de/politik/860234851/neue-gesetze-ab-1-januar-2027-mit-gesetzesaenderungen-aktuell-das-aendert-sich-bei-mindestlohn-kindergeld-minijobs-deutschlandticket/1/
- https://web.de/magazine/ratgeber/job-gehalt/aendert-2027-minijob-42855940
- https://karrierebibel.de/bestbezahlte-berufe/ · https://www.leinetal24.de/leben/karriere/gehalt-nach-beruf-beliebte-jobs-vergleich-zr-9908515.html
- https://www.klamm.de/news/weihnachtstisch-wird-teurer-kartoffeln-und-energie-treiben-preise-eigenmarken-retten-sparer-64N20261218041005.html
- https://ms-aktuell.de/welt/aldi-lidl-preissenkung-07-12-2026/ · https://ms-aktuell.de/welt/butterpreis-aldi-lidl-24-11-2026/
- https://www.mietervereinigung-berlin.de/news/bgh-balkonkraftwerk-urteil-mieter-2026.html
- https://verbraucherschutzforum.berlin/2026-12-03/wichtige-gerichtsurteile-fuer-verbraucher-und-anleger-vom-30-november-bis-3-dezember-2026-451702/
- https://www.fitbook.de/gesundheit/bewegung-senkt-demenz-risiko · https://www.aerzteblatt.de/news/jedes-krafttraining-ist-besser-als-gar-keins-c527215f-27a3-4c48-a2a9-d212eddc8482
- https://www.aponet.de/artikel/bewegung-haelt-jung-abwechslungsreiches-training-verlaengert-leben-33127
- Nicht erreichbar: de.wikipedia.org (PDC WM 2027) – Darts-Fakten deshalb aus darts-wm.org/SPOX.
