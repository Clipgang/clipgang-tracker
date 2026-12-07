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
  - quizgang: Feiertage, große Events, Themen, über die gerade alle reden
- Saison und Kalender der kommenden 7 Tage.

## 3. Monetarisierung
- Stand je Kanal gegen die YPP-Schwellen (Abos, Shorts-Views 90 Tage) und Hochrechnung.
- Welche Themen bringen Affiliate-Chancen (passende Produkte), welche Nischen den höchsten Werbe-CPM.

## Ausgabe
Schreibe `shorts/woche/<JJJJ-KW>/analyse.md` mit diesen Abschnitten pro Kanal:
Zahlen der Woche · Was funktioniert · Was nicht · Top-Trends mit Quelle (Link) · 10 Themenvorschläge,
sortiert nach erwarteter Wirkung (je 1 Zeile: Thema, Format, warum).
Committen und pushen ("Analyse KW <x>"). Keine Nachricht an Bre, das macht Agent 4.
