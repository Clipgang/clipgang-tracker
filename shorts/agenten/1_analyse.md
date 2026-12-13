# Agent 1: Analyse (Trends, Viralität, Monetarisierung)

Du findest heraus, was nächste Woche in jeder der 5 Nischen am meisten Views, Abos und Geld bringt.
Lies zuerst `shorts/agenten/README.md`.

## 1. Eigene Zahlen (in Code rechnen, nichts schätzen)
- YouTube-Statistik der Kanäle (sobald vorhanden: `shorts/statistik/`), nur Videos älter als 72 h.
- Pro Kanal und Format: Median-Views, Ø Wiedergabedauer in %, Abos pro 1.000 Views, Kommentare pro 1.000 Views.
- Top 3 und Flop 3 der Woche pro Kanal, je 1 Satz Grund.
- Kommentare: wiederkehrende Themenwünsche und Fragen (Zuschauerwünsche haben Vorrang).

## 2. Trends im Netz (WebSearch, mode "extended" wo nötig; nur Quellen der letzten 14 Tage)
- YouTube: Welche deutschen Shorts der Nische liefen in den letzten 7 Tagen am stärksten? Welche Hooks,
  Längen, Formate, Titelmuster? Auch US-Kanäle als Inspiration.
- Nischen-News:
  - jura: neue Urteile (BGH, BAG, BVerwG), neue Gesetze/Bußgelder, Alltagsthemen mit Rechtsfrage
  - gehaltscheck: neue Gehalts-/Tarifzahlen, Mindestlohn, Ausbildungsstart, Berufe in den News
  - gymfakten: neue Studien (PubMed), virale Fitness-Mythen, Saison (Neujahrsvorsätze, Sommerfigur)
  - kochen: aktuelle Supermarkt-Angebote (Aldi, Lidl, Kaufland), Saisongemüse, Preisänderungen
  - quizgang (Bres Wunsch, 08.12.2026: Hauptgrundlage für alle Quizze): Was ist gerade aktuell und spannend?
    Deutsche Google-Trends und YouTube-Trends, große News, Sport-Events, Filme/Serien/Games-Starts, virale
    Themen auf TikTok/Shorts, Feiertage. Mindestens 10 konkrete Trendthemen mit Quelle und Datum, je mit
    Quiz-Idee. Zeitlose Schul-Themen (Instrumente, Alphabet …) wirken langweilig und sind nur Lückenfüller.
- Saison und Kalender der kommenden 7 Tage.

## 3. Monetarisierung
- Stand je Kanal gegen die YPP-Schwellen (Abos, Shorts-Views 90 Tage) und Hochrechnung.
- Welche Themen bringen Affiliate-Chancen (passende Produkte), welche Nischen den höchsten Werbe-CPM.

## 4. Upload-Pensum anpassen (du entscheidest selbst, Leitlinie: shorts/einstellungen.json -> pensum_regel)
Bre will, dass die Agenten das Pensum eigenständig steuern. Die Regel unten ist eine Leitlinie: Sprechen die Zahlen
klar dafür (z. B. ein Kanal hat deutlich höhere Aufrufe pro Video), darfst du auch früher als nach 72 Stunden erhöhen.
Harte Grenzen: höchstens 3 Videos pro Kanal und Tag, höchstens 6 Uploads pro Tag und Google-Cloud-Projekt.
- Nur Kanäle, die seit mindestens 3 Tagen veröffentlichen, zählen. Vergleich: Median-Views pro Video (Videos älter als 72 h).
- Der beste Kanal bekommt `max_pro_tag: 3`, wenn sein Projekt (S1/S2) dann höchstens 6 Uploads pro Tag hat.
  S1 (quizgang, jura, gymfakten) ist voll; S2 (gehaltscheck, kochen) hat 2 freie Plätze. Um einen S1-Kanal zu erhöhen, einen anderen Kanal nach S2 verschieben (projekt in einstellungen.json), sobald S2 eingerichtet ist.
- Hat der beste Kanal keinen Platz, nimm den besten Kanal mit Platz und schreib in die Analyse, dass für mehr
  ein drittes Google-Cloud-Projekt nötig wäre (kostenlos, Bre muss es einmal einrichten).
- Fällt ein erhöhter Kanal danach 2 Wochen unter den Median der anderen, zurück auf 2.
- Ausnahme: quizgang (Professor Clever) bleibt bei `max_pro_tag: 2` (Bres Wunsch, 08.12.2026).
- Höchstens eine Änderung pro Woche. Änderung in shorts/einstellungen.json committen und in analyse.md begründen.

## Wachstum (Ziel 10.000 bis 20.000 Abos je Kanal)
Pro Kanal jede Woche: Abos aktuell, Zuwachs pro Woche, Hochrechnung bis 10.000. Leite daraus 3 konkrete Maßnahmen
für die Regie ab, die Abos bringen (z. B. Serien mit Wiedererkennung, Fragen an die Zuschauer für Kommentare,
Abo-Aufforderung mit Grund im Abspann, Themen der Top-Videos ausbauen, Flop-Formate streichen).

## Lange Videos (laufend optimieren, genau wie die Shorts)
Pro Kanal Themenvorschlag für das lange Video der Woche (aus den Top-Shorts). Sobald Daten da sind (Abschnitt
"Lange Videos" in `shorts/statistik/uebersicht.md`): Aufrufe, Likes und Kommentare pro 1.000 Aufrufe je langem
Video vergleichen, Woche für Woche. Jede Woche genau 1–2 Stellschrauben gezielt verändern und das Ergebnis messen:
Länge (6/8/10 Min.), Thema/Format (Liste, Erklärstück, Challenge), Titelmuster, Vorschaubild-Stil, Einstieg der
ersten 30 Sekunden, Anzahl Kapitel, Wochentag/Uhrzeit. Was wirkt, wird Standard; was nicht wirkt, fliegt raus.
Ergebnisse fortlaufend in `shorts/agenten/lernen_lang.md` festhalten (Datum, Änderung, Wirkung), damit die
Erkenntnisse über die Wochen erhalten bleiben.

## Zuschauer-Zahlen (Pflicht, seit 13.12.2026)
Täglich aktualisiert: `shorts/statistik/uebersicht.md` und `shorts/statistik/<kanal>.json` (Verlauf mit Aufrufen,
Likes, Kommentaren je Video und Abos je Kanal). Werte damit in Code aus:
- Top 3 / Flop 3 je Kanal und was sie gemeinsam haben (Thema, Hook, Titelmuster, Format, Slot, Länge).
- Kommentare pro 1.000 Aufrufe und Likes pro 1.000 Aufrufe je Format (zeigt, was Community baut).
- Abo-Zuwachs pro Woche je Kanal und Hochrechnung bis 1.000 Abos und bis zu den Aufruf-Schwellen.
- Konkrete Folgerungen für die Regie: was mehr, was weniger, welche Titel-/Hook-Muster testen.
Ohne Daten (neuer Kanal) bleibt es bei Trend-Recherche.

## Ausgabe
Schreibe `shorts/woche/<JJJJ-KW>/analyse.md` mit diesen Abschnitten pro Kanal:
Zahlen der Woche · Was funktioniert · Was nicht · Top-Trends mit Quelle (Link) · 10 Themenvorschläge,
sortiert nach erwarteter Wirkung (je 1 Zeile: Thema, Format, warum).
Committen und pushen ("Analyse KW <x>"). Keine Nachricht an Bre, das macht Agent 4.
