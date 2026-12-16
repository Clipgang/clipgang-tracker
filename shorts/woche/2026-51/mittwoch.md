# Mittwochs-Check KW 51 (Mi 16.12.2026, 10:13)

Grundlage: `shorts/statistik/<kanal>.json` (Stand 16.12. 07:22 UTC) und `auswertung.md`. Videos dieser Woche sind
erst 13–49 h alt, Werte also nur Tendenzen. Geändert wurden nur Videos ab Donnerstag, die noch nicht in
`shorts/hochgeladen/<kanal>.json` stehen. Uploads pro Tag unverändert (Ersatz im selben Slot).

## Zahlen und Entscheidung je Kanal

| Kanal | Median (Kanal) | Auffällig diese Woche | Entscheidung |
|---|---|---|---|
| Professor Clever | 73 | **Darts-WM 525** (38 h, 5 Likes, 1 Kommentar). Google-Rückblick 43, Jugendwort 85 (20 h), Weihnachtsfilme 38 (14 h) | Gewinner → Folge-Video, 1 Video ersetzt |
| Du hast RECHT | ~1.000 | Streusalz 1.003 (43 h). Weihnachtsfeier 482, Neu ab Januar 511, **Schnee-Sturz 0 nach 13 h** | Kein klares Signal (neue Formate je n = 1), nichts geändert |
| FITWISE | 12 | **Frühstück in 2 Min. 602** (49 h), Rücken mitmachen 232 (25 h); alte Konzept-Videos 12 und 7 | Gewinner → 2 Folge-Videos, 2 Mythos-oder-Fakt-Reste ersetzt |
| Lohn LOGIK | – (alle < 48 h) | Minijob 142, Azubi 104 vs. Mindestlohn netto 8, seit 2015 1 | Zu wenig Daten, nur Hypothese |
| Kochen für LAU | – | noch nicht verbunden | nichts |

Kein Format erfüllt die Flop-Regel (n ≥ 3 und weit unter Median).

## Änderungen (3 Videos, freigabe.json aktualisiert, alte Einträge unter "entfernt")

1. **quizgang Sa 19.12. 18:30:** `2026-51_12_wm_2026_rueckblick` → `2026-51_12b_darts_wm_teil2`
   ("Darts-WM Teil 2: Stufe 5 schafft fast keiner 🎯"). Grund: Darts klarer Gewinner (7× Median), Rückblick-Spielart
   diese Woche schwach (Google 43). Themenwelt Sport bleibt bei 2 pro Woche. Loops: Chip "Stufe 5 schafft fast keiner",
   Re-Hook "Jetzt wird es schwer" vor Stufe 4, Auflösung Taylor 16 Titel, Ende "Morgen: Was ist älter, Adventskranz oder
   Coca-Cola?" (= echtes nächstes Video, So 12:30). Titel als Aussage (Hypothese im Regelbuch).
2. **gymfakten Do 17.12. 19:30:** `2026-51_08_leichte_gewichte` (Mythos oder Fakt) → `2026-51_r07_fruehstueck_teil2_overnight`
   ("Frühstück Teil 2: abends 2 Min., morgens fertig"). Abend-Slot passt: heute Abend vorbereiten. Teaser auf Teil 3.
3. **gymfakten Sa 19.12. 07:30:** `2026-51_11_protein_30g` (Mythos oder Fakt) → `2026-51_r08_fruehstueck_teil3_herzhaft`
   ("Herzhaft frühstücken in 2 Minuten: Teil 3"). Ende öffnet Loop: bestes Frühstück aus den Kommentaren wird Teil 4.
   **Für die Regie am Sonntag (Pflicht): Teil 4 aus den Kommentaren in KW 52 einplanen**, sonst bleibt das Versprechen offen.

Alle drei Aufträge haben reihe, titel_muster, hook_art, loops, erster_kommentar; FITWISE zusätzlich bilder, statistik,
loops.chip und teaser (≥ 2 Bausteine). Sprechtexte mit `sprechtext_pruefen` geprüft (0 Probleme), lokal ohne Stimme
probegerendert (läuft durch). Neue Dateinamen, daher kein Eintrag in `gerendert/` zu entfernen; "Shorts rendern"
baut sie nach dem Push.

## Faktenprüfung (Quellen auch in den Beschreibungen)
- Darts-WM 2026/27: 11.12.2026–03.01.2027, Alexandra Palace, 128 Spieler, 1 Mio. £ Siegprämie, 5 Mio. £ gesamt;
  2024/25 noch 96 Spieler und 500.000 £; Titelverteidiger Littler (Weltmeister 2025 und 2026):
  worldinsport.com (02.12.2026), flashscore.co.uk (Preisgeld 2026/27).
- Littler mit 17 jüngster Weltmeister (03.01.2025), Rekord Phil Taylor 16 WM-Titel: ITV, 04.01.2025.
- Double Out (letzter Pfeil im Doppel): PDC-Regeln, Standardregel.
- DGE 2024: möglichst Vollkorn, Milch/Milchprodukte täglich, ~400 g Gemüse und ~250 g Obst, täglich kleine Handvoll
  Nüsse (~25 g): DAK "10 Regeln der DGE" (aktualisiert 01.10.2026), aponet (12.03.2024).

## Für den Bau
- FITWISE-Endszene: Die gelbe Teaser-Karte liegt über der Ende-Frage (im Probe-Render war "Süß oder herzhaft?" bzw.
  "Was isst du morgens?" verdeckt, nur "Schreib's in die Kommentare" sichtbar). Frage unter die Karte schieben.
  Bis dahin sind die Ende-Fragen kurz gehalten und werden gesprochen.

## Auffällig, bitte am Sonntag prüfen
- jura `2026-51_04_schnee_sturz`: öffentlich, aber 0 Aufrufe nach 13 h (Vergleich: alle anderen > 300). Beim nächsten
  Statistik-Lauf ansehen; wenn weiter 0: Video in YouTube Studio auf Einschränkungen prüfen.
- gymfakten: Die restlichen Alt-Konzept-Videos (09 Schritte, 10 Kreatin, 13 Dehnen, 14 Neujahrsvorsatz) bleiben; heute
  maximal sinnvolle Änderungen gemacht. Am Sonntag nach Zahlen entscheiden.
