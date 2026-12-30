# Regie KW 53 (28.12.2026–03.01.2027)

Erstellt von Agent 2 am So 27.12.2026 direkt nach der Analyse (gleicher Lauf). Grundlage: `analyse.md` KW 53, Regelbücher (Stand 27.12.),
`lernen_lang.md`, Mittwochs-Check KW 52. **77 Aufträge**: quizgang 14, jura 13 + 1 lang, gymfakten 13 + 1 lang, **gehaltscheck 20 + 1 lang**
(neues Pensum 3/Tag), kochen 13 + 1 lang (`shorts/auftraege/<kanal>/2026-53_<nr>_<kurztitel>.json`, lange Videos `2026-53_L1_*`).

## Auf einen Blick

- **Pensum:** gehaltscheck 3/Tag (08:30, 11:30, 17:30; Sa 2 + langes Video), alle anderen 2/Tag (Sa 1 + langes Video, quizgang 2).
  Uploads pro Tag: S1 = 6 (quizgang 2, jura 2, gymfakten 2; Sa 2 + 1+1 + 1+1), S2 = 5 (gehaltscheck 3, kochen 2; Sa 2+1 + 1+1). Grenze 6 eingehalten.
- **Slots (Berlin):** quizgang 12:30/18:30 · jura **12:30/18:30** (neu, Regel 5) · gymfakten **07:30/12:00** (neu, kein Abend mehr, Regel 4/7) ·
  gehaltscheck **08:30/11:30/17:30** · kochen 11:00/17:00 · lange Videos Sa 02.01. 17:00.
- **A/B-Test (alle Kanäle):** `laenge_kurz_vs_normal`. A = Länge wie bisher, B = kürzer bei gleichen Loops (`"kurz": true` im Auftrag).
  Umsetzung B: quizgang ohne Wissenssätze und mit kurzem Ende (5 Stufen bleiben, der Renderer braucht 5); jura 1 Punkt weniger, kurze Abstimmung,
  kurzes Ende (≈ 90 statt ≈ 125 Wörter); gymfakten 2 statt 3 Punkte, ohne Studiensatz; gehaltscheck 1 Szene weniger + Countdown 2,4 s; kochen 2 statt 3 Schritte.
  Verteilung im Schachbrett (Tag + Slot): quizgang 7/7, jura 6 A/7 B, gymfakten 6/7, gehaltscheck 11/9, kochen 6/7.
- **Pflichtfelder** in allen 73 Shorts: `reihe`, `titel_muster`, `hook_art`, `loops` (art, offen, rehook, zu, ende; Lohn/FITWISE/Kochen zusätzlich `chip`),
  `test`, `hook_varianten` (3, gewählt = Variante 1, Begründung in `hook_wahl`), `erster_kommentar`. Lange Videos ohne Test, mit `stellschraube`.
- **Enden nach den Testergebnissen KW 52:** quizgang Punktzahl-Challenge ("Wie viele hattest du? Schreib deine Zahl"), Teaser nur bei Darts ("Morgen ist Finale").
  jura nahtloser letzter Satz, Teaser nur in der nummerierten Reihe "Neu ab 2027" (Teil 1 → 2 → 3). gymfakten nahtlos, Teaser nur in der Challenge
  (Tag 8 → 14, Abo-Grund). gehaltscheck Teaser-Schild auf das echte nächste Video (Kette über die ganze Woche). kochen Teaser auf das nächste Gericht.
- **Sprechtexte:** alle 77 mit `sprechtext_probleme` aus `stapel.py` geprüft: 0 Probleme. Quiz: Hook ≤ 4 Wörter, Fragen ≤ 10 Wörter, `fakt` ≤ 10 Wörter ohne Ziffern.
  Titel ≤ 70 Zeichen, 2 Hashtags im Titel, keiner vorn. Texte gegen die Humanizer-Muster gelesen.
- **Probe-Render ohne Stimme** (lokal): quizgang 05 (neuer visual `entweder_oder`), jura 05 (neue Szene → Ersatz `boeller`), gehaltscheck 06 (`einheit: "%"`),
  gymfakten 06 (`falsch: ausfallschritt_falsch` → Renderer nimmt `idle`, siehe Bau) – alle ohne Fehler. Quiz 05 Variante A = 50,0 s (Grenze).
- **Trends:** quizgang 9/14 mit aktuellem Bezug (Feuerwerk, Tournee, Games/GTA 6, Berliner zu Silvester, 2027, Vorsätze, Darts, Drei Könige),
  jura 13/13 (Silvester, Neu ab 2027, Neujahr), gymfakten 13/13 Jahreswechsel-Bezug (Challenge, Vorsätze, Neujahr, Feiertage), gehaltscheck 12/20
  (Grenzen 2027, Mindestlohn, D-Ticket, Silvester-Zuschlag, BA-/BIBB-/Destatis-Zahlen), kochen 13/13 (Aktionspreise KW 53, Silvester, Reste). Pflicht ≥ 4 überall erfüllt.
- **Versprechen aus KW 52 eingelöst:** FITWISE Frühstück Teil 5 (Mo), Ausfallschritt – so nicht (Mi), Challenge Tag 8 (Mo); jura lang "8 Fälle rund um die Miete";
  Lohn LOGIK lang "10 Ausbildungsberufe"; Kochen lang "Meal Prep".

## Professor Clever (quizgang)

| # | Slot | Reihe | Format | Loop-Art | Test | Titel |
|---|---|---|---|---|---|---|
| 01 | 12-28 12:30 | Erdkunde | 5stufen | stufe5_falle | A | Hauptstädte: Stufe 5 ist eine fiese Falle 🌍 #erdkunde #quiz |
| 02 | 12-28 18:30 | Fan-Quiz | 5stufen | frage5_schwer | B | Harry Potter Teil 3: Stufe 5 schafft fast keiner ⚡ #harrypotter #quiz |
| 03 | 12-29 12:30 | Aktuell | 5stufen | frage5_schwer | B | Silvester-Feuerwerk: Stufe 5 weiß kaum einer 🎆 #silvester #quiz |
| 04 | 12-29 18:30 | Vierschanzentournee | 5stufen | frage5_schwer | A | Vierschanzentournee: Nur echte Fans schaffen 5 von 5 🎿 #ski #quiz |
| 05 | 12-30 12:30 | Was ist älter? | 5stufen | stufe5_falle | A | Was ist älter? Stufe 5 glaubt dir keiner 🦈 #geschichte #quiz |
| 06 | 12-30 18:30 | Emoji-Rätsel | 5stufen | frage5_schwer | B | Erkennst du alle 5 Games an den Emojis? 🎮 #gaming #quiz |
| 07 | 12-31 12:30 | Aktuell | 5stufen | stufe5_falle | B | Berliner oder Krapfen? Stufe 5 ist eine Falle 🍩 #silvester #quiz |
| 08 | 12-31 18:30 | Emoji-Rätsel | 5stufen | frage5_schwer | A | Erkennst du alle 5 Disney-Filme an den Emojis? 🐭 #disney #quiz |
| 09 | 01-01 12:30 | Aktuell | 5stufen | frage5_schwer | A | Frohes 2027! Stufe 5 weiß fast keiner 🎉 #neujahr #quiz |
| 10 | 01-01 18:30 | Logo-Quiz | 5stufen | stufe5_falle | B | Logo-Quiz: Stufe 5 hast du nie gesehen 👀 #logos #quiz |
| 11 | 01-02 12:30 | Aktuell | 5stufen | frage5_schwer | B | Gute Vorsätze: Stufe 5 glaubt dir keiner 🎯 #vorsätze #quiz |
| 12b | 01-02 18:30 | Was ist älter? | 5stufen | stufe5_falle | A | Was ist älter? Teil 2: Stufe 5 glaubt dir keiner 📠 #wissen #quiz (Mittwochs-Check: ersetzt Darts Teil 5) |
| 13 | 01-03 12:30 | Feiertage | 5stufen | frage5_schwer | A | Heilige Drei Könige: Stufe 5 kennt kaum einer 👑 #feiertag #quiz |
| 14 | 01-03 18:30 | Fan-Quiz | 5stufen | frage5_schwer | B | GTA 6: Nur echte Fans schaffen 5 von 5 🌴 #gta6 #quiz |

Abwechslung: 11 Themenwelten (Erdkunde, Film ×2, Wissenschaft, Sport ×2, Geschichte, Games ×2, Essen, Zahlen, Marken, Alltag, Feiertage), nie zwei gleiche
Welten hintereinander; 4 Spielarten (klassisch, emoji ×2, entweder_oder, schaetzen) und 3 Abläufe (5 Fragen, Emoji-Zettel, Entweder-oder-Karten).
Stärkste Themen abends (Regel 5): Harry Potter, Tournee, Emoji, Darts, GTA 6. Neuer visual-Typ: `entweder_oder` ("Was ist älter?", 930 Aufrufe als Format).
Loop-Arten gemischt: frage5_schwer 9×, stufe5_falle 5× (Vergleich, Hypothese). Kein Thema der letzten 4 Wochen wiederholt (Harry Potter und Darts als laufende Reihen).
**Darts Teil 5 (Sa 18:30)** nur, wenn Teil 4 beim Mittwochs-Check ≥ 300 Aufrufe hat; sonst durch ein Silvester-Rückblick- oder Emoji-Quiz ersetzen.

## Du hast RECHT (jura)

| # | Slot | Reihe | Format | Loop-Art | Test | Titel |
|---|---|---|---|---|---|---|
| 01 | 12-28 12:30 | Kaufen | mythos_wahrheit | antwort_ueberrascht | A | Gutschein bekommen: Muss der Laden auszahlen? 🎁 #recht #gutschein |
| 02 | 12-28 18:30 | Silvester | ist_das_legal | strafe_hoeher | B | Feuerwerk aus Polen mitbringen: Ist das legal? 🧨 #recht #silvester |
| 03 | 12-29 12:30 | Silvester | drei_dinge | punkt3_ueberrascht | B | 3 Dinge, die an Silvester verboten sind 🧨 #recht #silvester |
| 04 | 12-29 18:30 | Neu ab 2027 | neu_ab_2027 | punkt3_ueberrascht | A | Neu ab Januar Teil 1: 3 Regeln für dein Geld 📅 #recht #2027 |
| 05 | 12-30 12:30 | Silvester | ist_das_legal | eine_sache_verboten | A | Raketen vom Balkon zünden: Ist das legal? 🎆 #recht #silvester |
| 06 | 12-30 18:30 | Nachbarn | was_wuerdest_du_tun | antwort_ueberrascht | B | Nachbar feiert Silvester bis 4 Uhr: Musst du das hinnehmen? 🥳 #recht |
| 07 | 12-31 12:30 | Silvester | mythos_wahrheit | antwort_ueberrascht | B | Rakete trifft dein Auto: Bleibst du auf dem Schaden sitzen? 🚗 #recht |
| 08 | 12-31 18:30 | Neu ab 2027 | neu_ab_2027 | punkt3_ueberrascht | A | Spritpreisdeckel ab Januar: Das ändert sich beim Tanken ⛽ #recht #2027 |
| 09 | 01-01 12:30 | Nachbarn | was_wuerdest_du_tun | antwort_ueberrascht | A | Raketenreste vor deiner Tür: Wer muss aufräumen? 🧹 #recht #neujahr |
| 10 | 01-01 18:30 | Arbeit | mythos_wahrheit | antwort_ueberrascht | B | Attest erst ab Tag 3? Stimmt nicht! 🤒 #arbeitsrecht #recht |
| 11 | 01-02 12:30 | Miete | ist_das_legal | eine_sache_verboten | B | Vermieter verbietet Katzen: Ist das legal? 🐈 #mietrecht #recht |
| 12b | 01-03 12:30 | Kaufen | drei_dinge | punkt3_ueberrascht | A | 3 Dinge, die dein Fitnessstudio nicht darf 💪 #recht #fitnessstudio (Mittwochs-Check) |
| 13 | 01-03 18:30 | Neu ab 2027 | neu_ab_2027 | punkt3_ueberrascht | B | Neu ab 2027 Teil 3: Diese Frist läuft im Januar ab 🪪 #recht #2027 |
| L1 | 01-02 17:00 | Ist das legal? Die große Folge | lang | fall8_ueberrascht | – | 8 Fälle rund um die Miete: Bei Fall 8 liegen fast alle falsch |

Abwechslung: 5 Abläufe (ist_das_legal 3×, mythos_wahrheit 3×, was_wuerdest_du_tun 3×, neu_ab_2027 3×, drei_dinge 1×), nie 2 gleiche Formate am Tag,
nie mehr als 2 gleiche Urteile hintereinander. 1 Verkehrs-/Tankfall (Spritpreisdeckel). Neue Kulissen (mit Ersatz): Grenze/Kofferraum, Balkon mit Raketen,
Silvesterparty, Auto mit Brandloch, Böllerreste vor der Haustür, Fitnessstudio, Katze in der Wohnung. Loop-Arten gebündelt auf die starken Gruppen
(antwort_ueberrascht 6×, punkt3_ueberrascht 4×, eine_sache_verboten 2×, strafe_hoeher 1×; ein_detail entfällt). Reihe "Neu ab 2027" Teil 1 (Di) → Teil 2 Sprit (Do) → Teil 3 (So).
Langes Video: "8 Fälle rund um die Miete" (1.033 Wörter, 10 Kapitel, ca. 7,5 Min.), verspricht als nächste Folge "8 Fälle rund um die Arbeit".

## FITWISE (gymfakten)

| # | Slot | Reihe | Format | Loop-Art | Test | Titel |
|---|---|---|---|---|---|---|
| 01 | 12-28 07:30 | Alltags-Hack | erklaert | zutat_reveal | A | Frühstück Teil 5: Porridge mit Apfel in 2 Minuten 🥣 #frühstück #gesund |
| 02 | 12-28 12:00 | 30-Tage-Challenge | erklaert | fehler_nr3 | B | Tag 8 von 30: Hampelmann Level 2 💪 #fitness #challenge |
| 03 | 12-29 07:30 | 30-Tage-Challenge | erklaert | fehler_nr3 | B | Tag 9 von 30: Ausfallschritt Level 2 💪 #fitness #challenge |
| 04 | 12-29 12:00 | Alltags-Hack | erklaert | fehler_nr3 | A | 66 Tage: So lange braucht eine neue Gewohnheit 🎯 #vorsätze #fitness |
| 05 | 12-30 07:30 | 30-Tage-Challenge | erklaert | fehler_nr3 | A | Tag 10 von 30: Liegestütz Level 2 💪 #fitness #challenge |
| 06 | 12-30 12:00 | Gym-Basics richtig | erklaert | fehler_nr1 | B | Ausfallschritt: Diesen Fehler machen fast alle 🦵 #gym #technik |
| 07 | 12-31 07:30 | 30-Tage-Challenge | erklaert | fehler_nr3 | B | Tag 11 von 30: Kniebeuge Level 3 💪 #fitness #challenge |
| 08 | 12-31 12:00 | Gym-Basics richtig | erklaert | fehler_nr1 | A | Plank: Dieser Fehler macht die Übung wertlos ⏱️ #gym #technik |
| 09 | 01-01 07:30 | 30-Tage-Challenge | erklaert | fehler_nr3 | A | Tag 12 von 30: Plank Level 3 💪 #fitness #challenge |
| 10 | 01-01 12:00 | Mach mit | erklaert | uebung3_wirkt | B | Neujahr: 2 Minuten mitmachen und du bist wach 🌅 #neujahr #fitness |
| 11 | 01-02 07:30 | 30-Tage-Challenge | erklaert | fehler_nr3 | B | Tag 13 von 30: Kombi: Kniebeuge + Hampelmann 💪 #fitness #challenge |
| 12 | 01-03 07:30 | 30-Tage-Challenge | erklaert | fehler_nr3 | A | Tag 14 von 30: Der Test: 1 Minute Kniebeugen 💪 #fitness #challenge |
| 13 | 01-03 12:00 | Mach mit | erklaert | uebung3_wirkt | B | Hüfte steif vom Sitzen? 2 Minuten mitmachen 🧘 #hüfte #mobility |
| L1 | 01-02 17:00 | Mach mit: Die ganze Einheit | lang | plan_am_ende | – | Neustart nach den Feiertagen: 10 Minuten für Einsteiger zum Mitmachen |

Abwechslung: 4 Reihen (30-Tage-Challenge 7×, Alltags-Hack 2×, Gym-Basics 2×, Mach mit 2× – Bres Mindestens-zweimal-Regel), 5 Kulissen (park, studio, gym,
schlafzimmer, kueche), Abläufe: Übung mit Wiederholungen, Übung mit Timer, falsch → richtig, Statistik-Karte, Foto-Punkte. **Challenge jetzt morgens 07:30**
(Ausnahme Mo 12:00, weil das versprochene Frühstück den Morgen braucht). Steigerung Woche 2: Level 2/3, erste Kombi (Tag 13), Test-Tag 14 (1 Minute
Kniebeugen, Vergleich mit Tag 1). Jedes Video endet mit konkreter Handlung, Gesundheits-Hinweis in jeder Beschreibung, keine medizinischen Themen.
Langes Video: "Neustart nach den Feiertagen: 10 Minuten für Einsteiger" (941 Wörter + 5:45 Min. Timer, 11 Kapitel, Stuhl/Wand-Varianten, 4-Wochen-Plan).

## Lohn LOGIK (gehaltscheck)

| # | Slot | Reihe | Format | Loop-Art | Test | Titel |
|---|---|---|---|---|---|---|
| 01 | 12-28 08:30 | Lohn-News | news | zahl_raten | A | Mindestlohn 2027: So viel mehr im Monat 💶 #mindestlohn #gehalt |
| 02 | 12-28 11:30 | Schätz mal! | schaetz_mal | zahl_raten | B | Schätz mal: Was verdient die Mitte in Deutschland? 📊 #gehalt #median |
| 03 | 12-28 17:30 | Was verdient eigentlich …? | beruf_raten | zahl_raten | A | Friseur: So viel verdient man wirklich 💶 #gehalt #beruf |
| 04 | 12-29 08:30 | Was verdient eigentlich …? | beruf_raten | zahl_raten | B | Berufskraftfahrer: So viel verdient man wirklich 💶 #gehalt #beruf |
| 05 | 12-29 11:30 | Top 5 | ranking | platz1 | A | Azubi-Gehalt: Hier verdienst du am meisten 🧰 #ausbildung #gehalt |
| 06 | 12-29 17:30 | Job-Hack | rechnung | wert_eines_tages | B | Silvester und Neujahr arbeiten: Das ist steuerfrei 🎆 #gehalt #steuern |
| 07 | 12-30 08:30 | Was verdient eigentlich …? | beruf_raten | zahl_raten | A | Maurer: So viel verdient man wirklich 💶 #gehalt #beruf |
| 08 | 12-30 11:30 | Schätz mal! | schaetz_mal | zahl_raten | B | Deutschlandticket 66,80 €: So lange arbeitest du dafür 🚆 #gehalt |
| 09 | 12-30 17:30 | Top 5 | ranking | platz1 | A | Gehalt nach Bundesland: Platz 1 verdient 1.271 € mehr 🗺️ #gehalt |
| 10 | 12-31 08:30 | Was verdient eigentlich …? | beruf_raten | zahl_raten | B | Altenpflegefachkraft: So viel verdient man wirklich 💶 #gehalt #beruf |
| 11 | 12-31 11:30 | Lohn-News | news | zahl_raten | A | Ab diesem Gehalt steigt dein Kassenbeitrag nicht mehr 🏥 #gehalt #2027 |
| 12 | 12-31 17:30 | Schätz mal! | schaetz_mal | zahl_raten | B | Schätz mal: Was verdient man unter 25? 🎓 #gehalt #berufseinstieg |
| 13 | 01-01 08:30 | Was verdient eigentlich …? | beruf_raten | zahl_raten | A | Elektroinstallateur: So viel verdient man wirklich 💶 #gehalt #beruf |
| 14 | 01-01 11:30 | Schätz mal! | schaetz_mal | zahl_raten | B | Schätz mal: Was verdienen Azubis im Schnitt? 🧰 #ausbildung #gehalt |
| 15 | 01-01 17:30 | Job-Hack | rechnung | ausnahme | A | Midijob: Weniger Abgaben bis 2.000 € im Monat 💡 #minijob #gehalt |
| 16 | 01-02 08:30 | Was verdient eigentlich …? | beruf_raten | zahl_raten | B | Werkzeugmechaniker: So viel verdient man wirklich 💶 #gehalt #beruf |
| 17 | 01-02 11:30 | Top 5 | ranking | platz1 | A | Meister schlägt Bachelor: Welcher Abschluss bringt mehr? 🎓 #gehalt |
| 18 | 01-03 08:30 | Job-Hack | rechnung | wert_eines_tages | A | Homeoffice-Pauschale: Bis zu 1.260 € absetzen 🏠 #steuern #gehalt |
| 19 | 01-03 11:30 | Schätz mal! | schaetz_mal | zahl_raten | B | Schätz mal: Was bringt der Master mehr als der Bachelor? 🎓 #studium |
| 20 | 01-03 17:30 | Was verdient eigentlich …? | beruf_raten | zahl_raten | A | Mechatroniker: So viel verdient man wirklich 💶 #gehalt #beruf |
| L1 | 01-02 17:00 | 10 Berufe im Gehalts-Check | lang | platz1 | – | 10 Ausbildungsberufe im Gehalts-Check: in der Ausbildung und danach |

Reihen: Was verdient eigentlich …? 7 (Folge 6–12, jetzt mit Zahl zum Raten "über oder unter …?" statt Duell, weil vergleich nur 139), Schätz mal! 5, Top 5 3,
Job-Hack 3, Lohn-News 2. Nie zwei gleiche Formate am Tag. Jede Zahl mit Quelle und Art (Median Entgeltatlas/BA vs. Durchschnitt Destatis/BIBB – im Sprechtext so benannt).
Umgebungen stadt, land, industrie. Teaser-Kette: jedes Video kündigt das echte nächste an; das letzte (So 17:30) verspricht **"Morgen: Was verdient eigentlich ein Polizist?"** → in KW 1 einplanen.
Langes Video: "10 Ausbildungsberufe im Gehalts-Check: in der Ausbildung und danach" (953 Wörter, 15 Kapitel, ca. 7 Min.).

## Kochen für LAU (kochen)

| # | Slot | Reihe | Format | Loop-Art | Test | Titel |
|---|---|---|---|---|---|---|
| 01 | 12-28 11:00 | Unter 1 Euro | unter2 | preis_raten | A | Zwiebelsuppe für 47 Cent pro Portion 🍽️ #kochen #günstig |
| 02 | 12-28 17:00 | In 15 Minuten | unter2 | preis_raten | B | Champignon-Rahm-Nudeln für 77 Cent pro Portion 🍽️ #kochen #günstig |
| 03 | 12-29 11:00 | Saison | unter2 | preis_raten | B | Möhren-Ingwer-Suppe für 45 Cent pro Portion 🍽️ #kochen #günstig |
| 04 | 12-29 17:00 | Unter 1 Euro | unter2 | preis_raten | A | Kartoffel-Zucchini-Pfanne für 74 Cent pro Portion 🍽️ #kochen #günstig |
| 05 | 12-30 11:00 | Unter 1 Euro | unter2 | preis_raten | A | Haferflocken-Pfannkuchen für 69 Cent pro Portion 🍽️ #kochen #günstig |
| 06 | 12-30 17:00 | Silvester | unter2 | preis_raten | B | Nudelsalat für die Party für 65 Cent pro Portion 🍽️ #kochen #günstig |
| 07 | 12-31 11:00 | Silvester | unter2 | preis_raten | B | Partybrötchen für 41 Cent pro Hälfte 🍽️ #kochen #günstig |
| 08 | 12-31 17:00 | Silvester | unter2 | preis_raten | A | Kartoffelspalten mit Kräuterquark: 1,03 € pro Portion 🍽️ #kochen |
| 09 | 01-01 11:00 | Reste retten | unter2 | preis_raten | A | Bauernfrühstück aus Resten: 72 Cent pro Portion 🍽️ #kochen |
| 10 | 01-01 17:00 | Für die ganze Familie | unter2 | preis_raten | B | Kartoffelsuppe für 51 Cent pro Portion 🍽️ #kochen #günstig |
| 11 | 01-02 11:00 | Reste retten | unter2 | preis_raten | B | Gebratener Reis mit Gemüse: 43 Cent pro Portion 🍽️ #kochen |
| 12 | 01-03 11:00 | Unter 1 Euro | unter2 | preis_raten | A | Linsen-Bolognese für 61 Cent pro Portion 🍽️ #kochen #günstig |
| 13 | 01-03 17:00 | Für die ganze Familie | unter2 | preis_raten | B | Kaiserschmarrn für 51 Cent pro Portion 🍽️ #kochen #günstig |
| L1 | 01-02 17:00 | Wochenplan | lang | gesamtpreis | – | Meal Prep: 5 Mittagessen für 7,51 € in 1 Stunde |

Reihen: Unter 1 Euro 4, Silvester 3, Reste retten 2, Saison 1, In 15 Minuten 1, Für die ganze Familie 2. Aktionspreise KW 53 (kaufDA) für Zwiebeln, Möhren, Zucchini,
Champignons, Baby-Kartoffeln, Haferflocken, Milch, Kräuterquark, Bacon, Schnittbrötchen, Kochschinken; Rest Richtpreise (`preise_geprueft: false`).
Kanal weiter nicht verbunden: Aufträge liegen bereit. Langes Video: "Meal Prep: 5 Mittagessen für 7,51 €" (852 Wörter, 11 Kapitel, ca. 6,5 Min.).

## Lange Videos (Sa 02.01.2027 17:00)

| Kanal | Datei | Thema | Wörter / Kapitel | Stellschraube (lernen_lang.md) |
|---|---|---|---|---|
| jura | 2026-53_L1_8_faelle_miete | 8 Fälle rund um die Miete | 1.033 / 10 | Länge (KW 52: 4,6 Min.) |
| gymfakten | 2026-53_L1_neustart_10_min | Neustart: 10 Min. für Einsteiger | 941 + Timer / 11 | Format Einsteiger-Plan |
| gehaltscheck | 2026-53_L1_10_ausbildungsberufe | 10 Ausbildungsberufe: Ausbildung und danach | 953 / 15 | Länge (KW 52: 5,3 Min.) |
| kochen | 2026-53_L1_meal_prep_5_mittagessen | Meal Prep: 5 Mittagessen für 7,51 € | 852 / 11 | Länge + Format Meal Prep |

Jedes Kapitel öffnet den Loop fürs nächste, Re-Hook zur Halbzeit, Auflösung (Platz 1, Fall 8, Wochenpreis, 4-Wochen-Plan) im letzten Drittel. Zeitmarken setzt der Upload.

## Für den Bau (Agent 3) – nach Priorität

1. **gymfakten Animation `ausfallschritt_falsch`** (Auftrag 06, Mi 30.12. 12:00): Ausfallschritt, vorderes Knie knickt deutlich nach innen, rotes Shirt wie
   `liegestuetz_falsch`. Ohne die Animation zeigt der Renderer für die Falsch-Phase `idle` (geprüft), das wäre inhaltlich falsch. Bitte bis Di 29.12. bauen,
   sonst Auftrag 06 vor dem Upload auf `falsch: "kniebeuge_falsch"` umstellen und `fehler` lassen (Knie nach innen ist derselbe Fehler).
2. **jura neue `szene_typ`** (alle mit `szene_ersatz`, Render geht auch ohne): `balkon_rakete` (05; Mehrfamilienhaus, Figur auf Balkon zündet Rakete, Nachbar im Fenster
   darüber; Ersatz boeller), `grenze_feuerwerk` (02; Auto mit offenem Kofferraum voller Böllerkisten, Grenzschild; Ersatz paket_unbestellt), `silvesterparty` (06;
   Wand zwischen zwei Wohnungen, links Party mit Lichtern und Musiknoten, rechts Figur im Bett mit Kissen über dem Kopf; Ersatz weihnachtsfeier), `auto_rakete`
   (07; geparktes Auto, Raketenstab auf dem Dach, Rauchwölkchen, Brandloch; Ersatz boeller), `boellerreste` (09; Gehweg voller Pappe und Raketenstäbe, Figur mit Besen;
   Ersatz salz_streuen), `fitnessstudio` (12; Empfangstresen mit Vertrag, Figur mit Sporttasche, Kalender "Januar"; Ersatz gutschein), `katze_wohnung` (11;
   Wohnzimmer, Katze auf dem Sofa, Vermieter in der Tür mit Zettel "Keine Haustiere"; Ersatz zweitschluessel). Priorität: balkon_rakete, silvesterparty, boellerreste (laufen vor Neujahr).
3. **Feld `kurz: true`** (A/B-Test Länge): nur Markierung; die Kürzung steckt schon in den Texten. Bitte prüfen, dass Quiz-B (ohne Wissenssätze) wirklich ≤ 38 s rendert.
4. **quizgang `entweder_oder`** ist im Renderer vorhanden (Probe-Render ok). Bitte die Karten bei langen Wörtern ("Eiffelturm", "Pyramide") prüfen.
5. **Lohn LOGIK `einheit`/`nachkomma` in `zahl`**: genutzt für "%", "Std." und Cent-Beträge (14,60 €, 5.812,50 €). Probe-Render mit "%" ok.
6. Offen aus KW 52: Kommentartexte in `shorts/statistik/<kanal>.json` (für "Aus euren Kommentaren"-Folgen).

## Für Agent 4 (Qualität) – bitte prüfen

1. **jura 06 (Silvesterparty):** "Nachtruhe gilt auch an Silvester, rund um Mitternacht ist Lärm hinzunehmen" – Landesrecht uneinheitlich, Formulierung bewusst vorsichtig.
   **jura 09 (Böllerreste):** Reinigungspflicht des Verursachers/Anlieger je nach Straßenreinigungssatzung – keine Einzelnorm zitiert. **jura 08:** Spritpreisdeckel-Start
   06.01. (Berliner Zeitung 16.12.); die Quellen widersprechen sich bei der 12-Uhr-Regel, daher im Video nicht erwähnt. **jura 13:** Stromsteuer "soll sinken"
   (Vorbehalt Bundesgesetzblatt), Führerschein-Frist 19.01.2027 für Ausstellungsjahre 2002–2004 gegen FeV Anlage 8e prüfen.
2. **gehaltscheck:** Entgeltatlas-Werte wie in KW 52 von Agent 4 bestätigt (Bezugsjahr 2025). Neu: Destatis-Durchschnitte (Friseur 2.470 €, Maurer 3.910 €,
   Werkzeugmechaniker 4.179 €, Abschlüsse) und BIBB 2025 – im Video als "Durchschnitt" benannt. **06:** § 3b EStG 125 % für 31.12. ab 14 Uhr und 1.1. prüfen.
   **18:** Arbeitnehmer-Pauschbetrag 1.230 € (Steuerjahr 2026) und Homeoffice-Pauschale 1.260 € prüfen. **11:** BBG KV 2026 = 5.812,50 €.
3. **quizgang:** 01 Einwohnerzahlen Australien (ABS, gerundet), 05 Mammuts/Pyramide und Haie/Bäume (Größenordnungen), 07 Atlas zur deutschen Alltagssprache-Link,
   09 Chinesisches Neujahr 06.02.2027 = Jahr der Ziege, 10 Logos nur beschrieben (keine Markenbilder), 12 Darts: Teil 4-Zahlen beim Mittwochs-Check, 14 GTA-Daten.
4. **gymfakten:** 01 DGE 30 g Ballaststoffe; 04 Lally 2010 (Median 66, Spanne 18–254); 06/08 Technik-Hinweise ohne Studie (als Trainingslehre benannt).
5. **kochen:** Richtpreise (Kochsahne 0,59 €/200 ml, Feta 0,75 €/100 g, Eier ca. 0,25 €/Stück, rote Linsen 0,99 €/250 g, Reis 0,10 €/100 g, Mehl, Apfelmus) gegenprüfen.
   Aktionspreise stammen aus kaufDA-Artikeln, nicht aus den Original-Prospekten.
6. **Lange Videos:** Kochen 852 Wörter (≈ 6,5 Min.) liegt am unteren Rand; falls < 6 Min. gerendert, im Mittwochs-Check melden.

## Für Bre (über Agent 4, Sonntags-Nachricht)

- **Lohn LOGIK lädt ab Montag 3 Videos pro Tag hoch** (bester Kanal mit freiem Platz, Median 246,5 über dem der anderen).
- jura bleibt bester Kanal (Median 589). Für 3/Tag dort: drittes Google-Cloud-Projekt oder FITWISE mit dem S2-Zugang neu verbinden.
- Erster Kommentar läuft weiter auf keinem Kanal (Berechtigung fehlt): Kanäle neu verbinden. Kochen für LAU weiter nicht verbunden.

## Versprechen für KW 1/2027 (Regie nächste Woche)

- Lohn LOGIK: "Was verdient eigentlich ein Polizist?" (Teaser So 03.01. 17:30) und langes Video "10 Berufe mit Studium im Check".
- FITWISE: Challenge Tag 15 (Mo 04.01.), langes Video "10 Minuten für den Rücken".
- jura: langes Video "8 Fälle rund um die Arbeit".
- Kochen: langes Video "Wochenplan für Familien"; Teaser So 17:00 "Morgen: Wochenstart für unter 1 €".
- Professor Clever: keine festen Versprechen (Darts endet mit dem Finale 03.01.).
