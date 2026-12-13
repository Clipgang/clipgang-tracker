# Qualität KW 51 (14.–20.12.2026)

Erstellt von Agent 4 am So 13.12.2026, ca. 16:30. Geprüft: alle 70 Aufträge und 68 gerenderte Videos (quizgang 01 und
jura 01 waren schon hochgeladen und lagen nicht mehr im Lager).

## Ergebnis

| Kanal | freigegeben | korrigiert (neu gerendert) | nur Beschreibung | gestrichen |
|---|---|---|---|---|
| quizgang | 14/14 | 11 (02–06, 09–14) | – | – (01 schon hochgeladen, Mini-Korrektur nicht mehr nötig) |
| jura | 13/14 | 4 (08, 11, 12, 13) | 03, 05 | **01** (schon hochgeladen, falscher Hook, siehe unten) |
| gehaltscheck | 14/14 | 7 (05, 07, 08, 09, 11, 12, 14) | – | – |
| gymfakten | 14/14 | 8 (01, 06–10, 12, 14) | 02, 04 | – |
| kochen | 14/14 | 12 (01, 02, 04–09, 11–14) | – | – |

Neu gerendert wird über `shorts/gerendert/<kanal>.neu.txt` (42 Aufträge), der Push startet „Shorts rendern“.
Freigabe-Liste: `freigabe.json` (69 Videos).

## Prüfung im Einzelnen

**Fakten** (je Kanal gegen Primärquellen geprüft, Quellen jetzt in den Beschreibungen):
- jura 01: Hook „Die Frage, die Deutschland dieses Jahr am häufigsten gegoogelt hat“ ist falsch – es ist Platz 1 der
  *Darf-Fragen*. München verbietet Salz ausnahmslos („Blitzeis“-Ausnahme gilt nicht überall). Auftrag korrigiert,
  das Video ist aber schon als `M4TbtV5gtK4` hochgeladen (geht Mo 14.12. 13:00 online) → Bre muss entscheiden.
- jura 08: Wechsel-Akku gilt nicht für Smartphones (Sonderregeln), Bargeldgrenze 10.000 € nur bei Händlern. jura 12:
  764 € nur bei Ausbildungsbeginn 2027, 21,58 € nur in der Pflegebranche. jura 11: Bohren in Fassade nur mit Erlaubnis
  (nicht „tabu“). jura 13: unbelegte 20 € und „Waldgesetz“ entschärft.
- gehaltscheck 08/09: Grundfreibetrag 12.564 € und Spitzensteuersatz ab 70.601 € sind **noch nicht beschlossen**
  (Einkommensteuerreform 2027, Bundesrat 18.12.) → jetzt „geplant“. 07: 3.741 €/+1.210 €, „Dachdecker-Geselle“.
  11: Chef-Kosten 3.066 € (Beitragssätze 2027). Netto-Werte 01/11 nur per Nachrechnung plausibel (±1 %).
- gymfakten: 07 Abnehmspritze vorsichtiger formuliert („Teilstudie, 140 Personen“, „können helfen“, Arzt-Hinweis);
  01 „halb Deutschland“ gestrichen, Montag = nur Runna-Daten; 10 „eines der am besten erforschten“; 14 Selbsteinschätzung;
  09 Beobachtungsstudien; 12 „genau so viel empfiehlt die WHO“ gestrichen.
- quizgang: 06 Beast Games – Sieger bekam 10 Mio. $ (verdoppelt), Frage jetzt „angekündigtes Preisgeld“; 09 GZSZ ist
  nicht die am längsten laufende Serie (Tatort) → Frage umformuliert; 10 offizieller Kälterekord −37,8 °C (Funtensee
  inoffiziell); 11 Florida nicht mehr „Blitz-Hauptstadt“ (2025 an Oklahoma), Einwohnerzahlen aktualisiert; 13 Hai-Fakt
  präzisiert; 05 Atacama „trockenste außerhalb der Polargebiete“; 04 Aschenbrödel-Frage präzisiert.
- kochen: Preise gegen Aldi/Lidl geprüft, 11 Videos angepasst. Kernaussagen geändert: 05 Chili jetzt 5,19 € (≈1,04 €/Box,
  nicht mehr „unter 1 €“), 06 Plätzchen 1,47 € statt 2,27 € (Butter billiger), 01 Grünkohl ≈1,10 €/Portion,
  04 Pfannkuchen 44 Cent, 12 Pastinakensuppe 82 Cent, 14 Rosenkohl-Pasta 78 Cent, 09 Kotelett 1,81 €.
  08 Rotkohl: Glas jetzt 4 Portionen (680 g) → weiter Unentschieden. 13 Menü 9,56 € (Klöße unsicher, bei 1,69 € wären es
  10,36 €). Kartoffeln mit 1,00 €/kg evtl. zu hoch (5 kg für 2,99 € bei Aldi), nicht geändert. `preise_geprueft` bleibt false.
- Gleiche Fehler stammen aus analyse.md/regie.md (Darf-Frage, 764 €, Pflege-Mindestlohn) – Agent 1/2 bitte künftig präziser.

**Bild** (6 Standbilder pro Video angesehen):
- jura, gymfakten, gehaltscheck: sauber, lesbar, nichts abgeschnitten, Safe Zone ok.
- quizgang: Kopfschild zeigt überall „WISSEN TO GO“ statt Professor Clever (`BANNER_TEXT` in `kanaele/quizgang.py`) –
  Branding-Entscheidung für Bre, nicht geändert. 06: Antwort „5 Millionen Dollar“ brach zweizeilig über den Zusatz →
  jetzt „5 Millionen“ + Zusatz „US-Dollar …“. In 03, 04, 06, 09, 12 hat die Bildsuche kein Foto gefunden (leere
  `nachweise.txt`, Text-Zettel statt Foto); 09 hat Emojis. Regel „mind. 1 Bild“ dort nur eingeschränkt erfüllt.
- kochen: falsche Fotos – 04 „Ausbacken“ zeigt Reibekuchen, 05 „Anbraten“ Pasta und „Abfüllen“ Kichererbsen-Bowls,
  07 „Kochen“ Grünkohlsuppe → Suchbegriffe geändert. Viele Szenen ohne Foto (dunkler Hintergrund), Ursache: **kein
  PEXELS_KEY** im Repo (Verbindungsprüfung 10.12.), nur Wikimedia.

**Ton**: Lautheit aller 68 Videos −14,0 bis −14,7 LUFS (Ziel −16 bis −13) ✔. Whisper-Verständlichkeit konnte in diesem
Lauf **nicht** gemessen werden (Modell-Download von Hugging Face gesperrt). Letzter Stimmtest 07.12.: 97 % gym/jura,
84 % kochen (knapp unter 85 %).

**Sprechtext**: nach allen Korrekturen keine Ziffern, kein §, keine Abkürzungen in `sprechen`/`fakt` (automatisch geprüft;
Abkürzungen „WM“, „Ü-dreißig“ in quizgang ausgeschrieben).

**Regeln**: alle Titel ≤ 70 Zeichen, jura-Beschreibungen mit „keine Rechtsberatung“, Formate nie 2× am selben Tag.
quizgang 14: Frage „größtes Tier → Blauwal“ war wortgleich in Quiz 016 (09.12.) → ersetzt durch „Wie lang wird ein
Buckelwal?“ (Balken Blauwal/Buckelwal/Bus bleibt). 13 nutzt wie 024 wieder ein Pyramiden-Foto (geduldet).

## Upload-Kontrolle

- Läufe „Shorts rendern“/„Shorts hochladen“ seit 12.12.: alle erfolgreich, 1 Upload-Lauf 13.12. 10:49 UTC abgebrochen
  (von nachfolgendem Lauf ersetzt, gleiche concurrency-Gruppe) – kein Handlungsbedarf.
- Hochgeladen für KW 51: quizgang 01 (`dFTU3r-4DhQ`), jura 01 (`M4TbtV5gtK4`), beide Mo 14.12.
- Nächste 48 h: alle Slots haben ein gerendertes Video. Mo-Slots von quizgang 02 / jura 02 laufen ggf. noch mit dem alten
  Render hoch (Änderung bei quizgang 02 nur „WM“ → „Weltmeisterschaft“ im Sprechtext, unkritisch).
- gehaltscheck, gymfakten, kochen: **keine YouTube-Zugänge** (Secrets/Projekt S2 fehlen) → laden nichts hoch, obwohl freigegeben.

## Für Bre

1. jura 01 (Streusalz, Mo 13:00) ist mit falscher Hook-Behauptung schon hochgeladen. In YouTube Studio löschen oder
   auf privat stellen (Video `M4TbtV5gtK4`); die korrigierte Fassung ist im Auftrag.
2. Projekt S2 + Zugänge für Lohn LOGIK, FITWISE, Kochen für LAU anlegen, sonst gehen 42 Videos nicht online.
3. PEXELS_KEY als Secret hinterlegen (Kochen-Bilder).
4. quizgang-Kopfschild „Wissen to go“ → „Professor Clever“? (eine Zeile in `kanaele/quizgang.py`)
