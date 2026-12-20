# Qualität KW 52 (21.–27.12.2026)

Erstellt von Agent 4 am So 20.12.2026, ca. 16:45. Geprüft: alle 70 Aufträge (66 Shorts + 4 lange Videos) und alle 70
gerenderten Videos aus dem Lager (je 6 Standbilder: 0,1 s, 2 s, 25 %, 50 %, 75 %, Ende; lange Videos ebenso).
`mcp__claude-code-remote__add_repo` gab es in dieser Sitzung nicht; Repo war geklont, Push direkt.

## Ergebnis

| Kanal | freigegeben | neu gerendert (`neu.txt`) | nur Titel/Beschreibung | gestrichen |
|---|---|---|---|---|
| quizgang | 14/14 | 14 (alle: Länge + Fakten) | – | – |
| jura | 14/14 | 10 (01–03, 06, 07, 09, 11–13, L1) | 04, 05, 08, 10 | – |
| gymfakten | 14/14 | 11 (01, 03–11, L1) | 02, 12, 13 | – |
| gehaltscheck | 14/14 | 14 (alle: Zahlen + Untertitel-Fix) | – | – |
| kochen | 14/14 | 10 (01–03, 05–08, 10, 12, L1) | 04, 09, 11, 13 | – (Kanal nicht verbunden, lädt nichts hoch) |

59 Neu-Renders über `shorts/gerendert/<kanal>.neu.txt`, der Push startet „Shorts rendern“. Bis zum Neu-Render bleibt das alte
Video im Lager; erste Slots Mo 21.12. ab 07:30. Freigabe-Liste: `freigabe.json` (70 Videos).

## Fakten (gegen Quellen geprüft, URLs jetzt in den Beschreibungen)

- **quizgang:** 11 Kindergeld 267 € ist **nicht beschlossen** (Gesetz verzögert, im Januar vorerst 259 €) → Frage ersetzt;
  Deutschlandticket 66,80 € beschlossen. 03 „Dune einen Tag nach Doomsday“ gilt nur in Deutschland (16./17.12.) → präzisiert.
  08 Sydney 25 °C statt 26. 10 „erster gedruckter Adventskalender“ strittig → „gilt als Vater des Adventskalenders“.
  12 Bischofshofen 6.1. nur Männer. 07 Kartoffelernte „wohl“ ein Viertel kleiner (Schätzung). 02 Darts (Price 2:3 gegen
  R. Smith, Greaves 3:0 gegen Wade, Pause 24.–26.12., Finale Best of 13) bestätigt. 01, 05 ok.
- **jura:** 06 Kindergeld 267 € nicht beschlossen → umgeschrieben (Antrag-frei ab 2027 und Frühstart-Rente sind beschlossen).
  13 Rente +4,1 % jetzt überall „Prognose“; Riester-Reform beschlossen. L1 Fall 4 (Marathon) falsch zugeordnet → korrigiert
  (ArbG Stuttgart 9 Ca 475/06), unauffindbares LAG-Aktenzeichen ersetzt. 11 SprengV nennt „besonders brandempfindliche
  Gebäude“, nicht Fachwerk wörtlich; Bußgeld bis 50.000 €. 12 Baum an die Straße nur, wenn die Stadt abholt (München nicht).
  09 Urteil „Oft Mythos“ (14 Tage ab Erhalt, Kulanz Amazon bis 31.01.). 01, 02, 03, 07 Absolutaussagen entschärft.
  BAG 9 AZR 405/99 und BGH VIII ZR 205/13 bestätigt. Alle Beschreibungen mit „keine Rechtsberatung“.
- **gehaltscheck:** Entgeltatlas-Werte (Stand 2024) lagen 7–70 % unter den aktuellen (Bezugsjahr 2025) → 03, 06, 09, 10, L1
  neu: Erzieher 4.314 €, Bank 5.980 €, Programmierer 4.612 €, Grundschule 5.190 €, weiterführende Schule 5.702 €.
  **L1: Platz 1 jetzt Bankkaufmann** (statt Gymnasiallehrer), 10 Top 5 neu sortiert (Platz 1 Pflegefachkraft).
  13 umgebaut: Einstieg Bachelor 3.858 € vs. Master 4.292 €. 05 Übertragung bis 31.3. nur aus „dringenden“ Gründen.
  Grenzen 2027 (6.375 / 8.850 / 84.150 / 633 / 14,60 €) bestätigt. Entgeltatlas selbst war nicht abrufbar (Zweitquellen).
- **gymfakten:** 09 „15 Sekunden“ steht nicht in der Studie (Hong et al., BJSM 12/2026: kurze intensive Einheiten,
  Beobachtung) → entfernt, Titel neu, „verbunden mit“. 07 Buffey 2022 testete Gehpausen beim Sitzen, nicht einen Spaziergang
  nach dem Essen → Studiensatz angepasst, Titel ohne „helfen sofort“. 08 „Knie über Zehen“ ist Mythos → Fehler jetzt
  „Knie knickt nach innen“. 01 Eier vollständig garen (BfR). 03/04/10 Heilversprechen und unbelegte Tricks entschärft.
- **kochen:** 03 Hackfleisch 4,99 € statt 2,99 € → 1,56 €/Portion. 10 Lebkuchen 1,89 €, Mascarpone 1,79 € → 76 Cent.
  **02 Kernaussage gekippt:** bei gleicher Wurstmenge spart selbst gemacht nur 13 Cent → Titel „nur 13 Cent Unterschied“.
  12 Linsen-Brauch als Brauch erklärt. L1-Summe 4,53 € stimmt, Logikfehler im Wochenplan behoben. `preise_geprueft` bleibt
  false (Kleinposten unbelegt).

## Länge (automatische QA)

Alle 14 Quiz-Videos waren 52–65 s (Ziel ≤ 50 s). Ursache: Mit festem `sprechen.antworten` greift die automatische Kürzung
in `kanaele/quizgang.py` nicht. Korrigiert: Stufe 1–4 nur noch die Antwort (Wissenssatz weg, Stufe 5 behält ihn),
Ende kürzer, einzelne lange Ansagen gekürzt. Schätzung nach Neu-Render 40–49 s. Alle anderen Shorts 26–56 s ✔.
Lange Videos: jura 4,6 · Lohn LOGIK 5,3 · Kochen 5,3 Min. unter Ziel 6 Min. (nur FITWISE 9,3) → an Regie, nächste Woche mehr Text.

## Bild

- **gehaltscheck:** ausgeschriebene Zahlen im Untertitel liefen links/rechts aus dem Bild („dreitausendeinhundert…“).
  Renderer-Fix `engine/dopamin.py`: Untertitel schrumpft jetzt bis 26 px statt 40 px (gilt für alle Kanäle mit Wort-Untertitel).
- **quizgang:** Hook-Text bei 0,1 s erst halb eingeblendet (Regel 10) → für den Bau. Kopfschild weiter „WISSEN TO GO“.
- **jura:** Untertitel überdecken teils Requisiten (03 Schild „FEIER 18 UHR“, 02 Stempel „ATTEST!“) – lesbar, nicht kritisch.
- **kochen:** viele Szenen ohne Foto (dunkel), 02 Soße mit unpassendem Foto, 05 verschwommenes Fremdbild → Bildsuche/PEXELS_KEY.
- jura, gymfakten, Lange Videos: sauber, Safe Zone ok, Timer/Checks lesbar.

## Ton, Sprechtext, Regeln

- Lautheit −14,0 bis −14,6 LUFS, FITWISE lang −16,6 (in QA-Toleranz). Whisper-Verständlichkeit nicht gemessen.
- `sprechtext_pruefen` über alle `sprechen`/`fakt`-Felder: 0 Probleme. Titel ≤ 70 Zeichen, ≤ 6 Hashtags, keiner vorn.
- Pflichtfelder (`reihe`, `titel_muster`, `hook_art`, `loops`) in allen 70 vorhanden, A/B-Test je Kanal 1×.
- Template-Check: quizgang 14× `5stufen` (5 Spielarten), gymfakten 13× `erklaert` (4 Reihen, 5 Kulissen) – Abläufe variieren,
  geduldet. Keine Diashow ohne Erzählung.

## Upload-Kontrolle

Läufe seit 13.12.: rendern 4× ok / 1× abgebrochen (ersetzt), hochladen 5× ok, Statistik 4× ok. KW 52 noch nichts hochgeladen
(wartete auf diese Freigabe). `warnungen.md`: keine. Kochen ohne Zugang.

## Für den Bau (Agent 3)

1. quizgang: Hook-Text ab Bild 1 voll lesbar (jetzt Einblend-Animation, bei 0,1 s abgeschnitten).
2. quizgang: automatische Fakt-Kürzung auch bei gesetztem `sprechen.antworten` (sonst immer > 50 s).
3. Wort-Untertitel: Zahlwörter als Ziffern anzeigen (Feld `untertitel` oder Rückwandlung), jura-Untertitel nicht über Requisiten.
4. kochen: Bildsuche (Foto passend zum Schritt), PEXELS_KEY prüfen.

## Für Bre

- Kanäle neu verbinden, damit der erste Kommentar läuft (fehlt auf allen 4).
- Mehr jura-Videos (3/Tag) nur mit S2-Neuverbindung von gymfakten oder drittem Google-Cloud-Projekt.
- Kochen für LAU verbinden. Kindergeld-Videos (quizgang 11, jura 06) stimmen nur, solange das Gesetz vor Ausstrahlung nicht doch beschlossen wird.
